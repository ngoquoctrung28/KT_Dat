import pandas as pd
from dat_utils import DatScraper
import logging

logging.basicConfig(level=logging.INFO)

pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)

scraper = DatScraper()
success, msg = scraper.login()
if success:
    df, c_msg = scraper.get_detailed_sessions('313|92005-20220620103407270|1', timeout=60)
    if not df.empty:
        df.to_csv('output_df.csv', index=False, encoding='utf-8')
        print("======== DONE ========")
    else:
        print("Empty DataFrame:", c_msg)
else:
    print("Login failed", msg)
