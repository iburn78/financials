### Python notes
- module search path: 
    ```
    import sys
    sys.path
    sys.path.append() # adding at the runtime
    ```

- Executing a Module as a Script:  
    - Use if __name__ == "__main__": to check if a module is being run as the main program.  
    - Wrap your multiprocessing code in an if __name__ == "__main__": block in your main script to ensure that it's only executed in the main process.  
    - This approach ensures better process management with the operating system.  

- Packages:
    - A package is a set of modules.  
    - It provides a namespace.  
    - You can import a module from a package using from <package> import <module>  
    - If only the package is imported, the subordinated modules are not automatically imported.  
    - Previously, an __init__.py file had to be located in a package (this may still be required in Django migrations), but it is no longer necessary.  
        - If only the package is imported, then __init__.py is executed.  
        - In __init__.py, you may specify which module to import in a package, e.g., from . import module1.  

- Finding a Package:  
    **temporary method**
    - Even with relative imports, if the path is not registered in sys.path, then a package cannot be found.
    - Use the following example to add a directory to sys.path:
        ```
        import sys, os
        sys.path.append(os.path.dirname(os.getcwd()))  # adding the parent directory to the path; the parent directory contains 'tools' package

        from tools import some_module
        ```
    **more robust method**  
    REMEMBER WHEN USING NEW MACHINES
    - add 'projects' folder to PYTHONPATH
    - then use dirname subsequently 
        - from financials.tools import ... should work
    - Scheduled collection runs on Mac. `scripts/fr_collect.sh` activates the
      financials virtualenv and adds the parent `projects` directory to
      `PYTHONPATH`, so sibling `financials.*` imports work under cron. Cron
      does not depend on `.zshrc` or an interactive shell `PATH`.

- '-m' option in python
    - python -m enables to run a module (no need to put .py)  
        (1) add directories to sys.path for use in import resolution  
        (2) execute python code from the command line via modulename rather than filename  
    - you can execute python code that contains relative imports from the module location

- Package in the pypi
    - pip install <package>
    - this package is different from the package of moudles described above (more close to distribution)
    - there are certain rules to upload a package in pypi, then users can use the package through pip

- OAuth
    - lets a service to use a user's information available in 3rd parties without using the user's credentials for the 3rd parties
    - instead it uses access tokens

- TMUX
    - sudo apt-get install tmux; probably already installed in Ubuntu
    - enable virtualenv... then...
        ```
        tmux new -s <process_name>
        run code
        ctrl+b, d (detatch)

        tmux ls
        tmux attach -t <process_name>
        exit
        tmux kill-session -t <process_name>
        ```

- git 
    - git add . <- . means current directory and subordinated directories
    - git add -A <- adds all from base directory



### Note for operational setup ... 
- installations
    ```
    pip install finance-datareader
    pip install opendartreader 
    pip install pyarrow
    pip install scipy
    pip install mojito2
    pip install seaborn
    pip install plotly
    ```

- config file: be careful about the location and content

- install mojito module, but instead, always use koreainvest_module.py instead 

- in OpenDartReader
    ```
    dart_finstate.py - modify the following
    def finstate(...): 
        ...
        if 'message' in jo:
            if '초과' in jo['message']:
                print(jo)
                raise Exception('USAGE LIMIT REACHED...')
        # print(jo)  <- make this a comment 
        # print('전자공시의 재무데이터는 2015년 이후 데이터를 제공합니다') if bsns_year < 2015 else print() <- make this commented out
        ...
        * may make all 'print' commented out
    ```
    
- in OpenDartReader    
    ```
    dart_list.py - modify the following
    def list(api_key, corp_code='', start=None, end=None, kind='', kind_detail='', final=False):
        ...
        except ET.ParseError as e:
            jo = r.json()
            if jo['status'] != '000':
                pass
                # print(ValueError(r.text))   <- make this a comment 
        ...
    ```

- Add C:\Users\user\projects\financials\ or equivalent to environment variable for import to work.

- On Korean font setup for matplotlib: 
    * refer to https://unsolvedproblem.github.io/etc/2020/08/04/matplotlib_korean_recog.html
    * but, no need to install nanum / instead use malgun.ttf from windows/fonts
    * malgun may have copyright issue. use nanum...
    * copy it into venv/.../matplotlib... 
    * modify (maynot be needed, if the font is installed in the system...) json file to add 'Malgun Gothic'


- fdr: no longer used in major ways (still existing in codes) - replaced with other

- fdr: prices are adjusted prices... (refer to the online manual Q&A section)

- fdr: Modify listing.py and data.py to include date_req parameter
    * important: the same applies to KrxMarcapListingCache, which saves data in csv.
    * this allows you to get market data for a specific date; date format '20240101'  
    - [data.py]

        ```
        def StockListing(market, date_req = None):
            ...
            if market in [ 'KRX', 'KOSPI', 'KOSDAQ', 'KONEX', 'KRX-MARCAP' ]:
                return KrxMarcapListing(market).read(date_req)
            ...
        ```
    - [krx/listing.py]  
        ```
        class KrxMarcapListing:
            def read(self, date_req = None):
                ...
                if date_req == None: 
                    date_str = j['result']['output'][0]['max_work_dt']
                else: 
                    date_str = date_req
        ```
        
- Quick fix
    ```
    from PIL import Image 
    Image.ANTIALIAS=Image.LANCZOS
    ```

- pypi
    ```
    python -m build
    twine upload dist/*
    ```

- projects dir
    ```
    cd_ = os.path.dirname(os.path.abspath(__file__)) # .   
    pd_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) # .. 
    ppd_ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) # ../..

    td_ = ''
    os.path.join(pd_, td_)
    ```

- dart.py in OpenDartReader
    - from:
        ```
        def find_corp_code(self, corp):
            if not corp.isdigit():
                df = self.corp_codes[self.corp_codes['corp_name'] == corp]
            elif corp.isdigit() and len(corp) == 6:
                df = self.corp_codes[self.corp_codes['stock_code'] == corp]
            else:
                df = self.corp_codes[self.corp_codes['corp_code'] == corp]
            return None if df.empty else df.iloc[0]['corp_code']
        ```
    - to:
        ```
        def find_corp_code(self, corp):
            df = None
            corp_lower = corp.lower()

            # 1) check stock_code first if length == 6 (case-insensitive)
            if len(corp) == 6:
                df = self.corp_codes[self.corp_codes['stock_code'].str.lower() == corp_lower]

            # 2) if not found, check corp_code (exact match)
            if (df is None or df.empty) and corp in set(self.corp_codes['corp_code']):
                df = self.corp_codes[self.corp_codes['corp_code'] == corp]

            # 3) if still not found, check corp_name (case-insensitive)
            if df is None or df.empty:
                df = self.corp_codes[self.corp_codes['corp_name'].str.lower() == corp_lower]

            return None if df.empty else df.iloc[0]['corp_code']
        ```


- FinanceDataReader vs direct access: 
    - refer to: https://github.com/PotatoWhite/fin-invest/blob/main/NAVER_API_RESEARCH.md
