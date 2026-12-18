"""Maintain the daily per-company stock lending balance database."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd
from financials.tools.dc_tools import fetch_code

START_DATE = "2020-01-01"
OUTPUT = Path(__file__).resolve().parent / "data" / "lendings_db.feather"


def _read_db() -> pd.DataFrame | None:
    try:
        frame = pd.read_feather(OUTPUT)
        if frame.empty:
            return None
        if "Date" in frame.columns:
            frame = frame.set_index("Date")
        frame.index = pd.to_datetime(frame.index, errors="coerce").normalize()
        frame = frame.loc[~frame.index.isna()].sort_index()
        frame.columns = frame.columns.map(str)
        return frame.apply(pd.to_numeric, errors="coerce") if not frame.empty else None
    except (OSError, ValueError, TypeError):
        return None


def _fetch_day(date: pd.Timestamp) -> pd.Series:
    from build.tools.market_tools import fetch_stock_lending_snapshot

    frame = fetch_stock_lending_snapshot(date.strftime("%Y%m%d"))
    if frame.empty or not {"종목코드", "잔고주수"}.issubset(frame.columns):
        return pd.Series(dtype="float64")
    codes = frame["종목코드"].astype(str).str.strip().str.replace(r"\.0$", "", regex=True)
    values = pd.to_numeric(frame["잔고주수"].astype(str).str.replace(",", "", regex=False), errors="coerce")
    valid = codes.ne("") & codes.ne("nan")
    return pd.Series(values[valid].to_numpy(), index=codes[valid].to_numpy()).groupby(level=0).last()


def gen_lendings_db() -> pd.DataFrame:
    existing = _read_db()
    start = pd.Timestamp(START_DATE) if existing is None else existing.index[-1]
    calendar = fetch_code("005930", start.strftime("%Y-%m-%d"))
    if calendar is None or calendar.empty:
        raise RuntimeError("Could not obtain the 005930 trading calendar")
    days = pd.DatetimeIndex(calendar.index).normalize().unique().sort_values()
    days = days[(days >= start) & (days <= pd.Timestamp(datetime.now().date()))]
    if existing is not None:
        days = days[days >= existing.index[-1]]  # Refresh the last saved day, then catch up.

    new_rows = {}
    for date in days:
        print(f"Fetching stock lending balances for {date:%Y-%m-%d}", flush=True)
        new_rows[date] = _fetch_day(date)
    fresh = pd.DataFrame.from_dict(new_rows, orient="index") if new_rows else pd.DataFrame()
    fresh.index = pd.DatetimeIndex(fresh.index, name="Date")
    result = pd.concat([existing, fresh]) if existing is not None else fresh
    if result.empty:
        raise RuntimeError("No stock lending data fetched; refusing to save an empty database")
    result = result[~result.index.duplicated(keep="last")].sort_index()
    result = result.apply(pd.to_numeric, errors="coerce")
    result = result.dropna(how="all")  # Retain per-company nulls; discard only non-market days.
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    result.rename_axis("Date").reset_index().to_feather(OUTPUT)
    return result


if __name__ == "__main__":
    database = gen_lendings_db()
    print(f"Saved {len(database):,} dates and {len(database.columns):,} companies to {OUTPUT}")
