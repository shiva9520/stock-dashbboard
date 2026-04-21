import yfinance as yf
import pandas as pd
import sqlite3
from datetime import datetime, timedelta

# List of companies to track
COMPANIES = {
    "AAPL": "Apple Inc.",
    "MSFT": "Microsoft Corporation",
    "GOOGL": "Alphabet Inc.",
    "NVDA": "NVIDIA Corporation",
    "RELIANCE.NS": "Reliance Industries",
    "TCS.NS": "Tata Consultancy Services"
}

DB_NAME = "stocks.db"

def fetch_and_process_data():
    conn = sqlite3.connect(DB_NAME)
    
    # Store companies info
    companies_df = pd.DataFrame(list(COMPANIES.items()), columns=["Symbol", "Name"])
    companies_df.to_sql("companies", conn, if_exists="replace", index=False)
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365*2) # Get 2 years of data to properly calculate 52-week rolling
    
    all_data = []

    for symbol, name in COMPANIES.items():
        print(f"Fetching data for {symbol}...")
        try:
            ticker = yf.Ticker(symbol)
            # Use history instead of download to avoid multi-index issues
            df = ticker.history(start=start_date.strftime('%Y-%m-%d'), end=end_date.strftime('%Y-%m-%d'))
            
            if df.empty:
                print(f"No data found for {symbol}")
                continue
                
            df = df.reset_index()
            # Ensure Date is just date, no timezone
            df['Date'] = pd.to_datetime(df['Date']).dt.tz_localize(None).dt.date
            
            # Keep only necessary columns
            df = df[['Date', 'Open', 'High', 'Low', 'Close', 'Volume']].copy()
            
            # Sort by date just in case
            df = df.sort_values('Date').reset_index(drop=True)
            
            # Forward fill missing values
            df = df.ffill()
            
            # Calculated metrics
            df['Daily_Return'] = (df['Close'] - df['Open']) / df['Open']
            df['MA_7'] = df['Close'].rolling(window=7).mean()
            df['High_52_Week'] = df['Close'].rolling(window=252, min_periods=1).max()
            df['Low_52_Week'] = df['Close'].rolling(window=252, min_periods=1).min()
            
            # Custom metric: Volatility Score (30-day standard deviation of Daily Return)
            df['Volatility_Score'] = df['Daily_Return'].rolling(window=30, min_periods=1).std()
            
            df['Symbol'] = symbol
            
            all_data.append(df)
            print(f"Successfully processed {symbol}")
        except Exception as e:
            print(f"Error processing {symbol}: {e}")
            
    if all_data:
        final_df = pd.concat(all_data, ignore_index=True)
        # Drop rows with NaN if needed, but since we used min_periods=1 there won't be many, 
        # MA_7 will have some NaNs for first 6 days. Let's just keep them.
        
        # We only need the last 1 year of data in the DB to keep it clean, or keep all. Let's keep all.
        final_df.to_sql("stock_data", conn, if_exists="replace", index=False)
        print("Data successfully saved to database.")
    else:
        print("No data collected.")
        
    conn.close()

if __name__ == "__main__":
    fetch_and_process_data()
