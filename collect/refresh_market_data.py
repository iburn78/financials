"""Force the shared market caches to download fresh data during daily updates."""
from build.tools.market_tools import get_kospi_fear_greed, get_market_flows_data, get_rates_data


if __name__ == "__main__":
    get_kospi_fear_greed(force=True)
    get_rates_data(force=True)
    get_market_flows_data(force=True)
    print("Forced refresh completed for KOSPI Fear & Greed, rates/FX, and market flows.")
