from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import sqlite3
import pandas as pd
import os

app = FastAPI(title="Stock Data Intelligence API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_NAME = "stocks.db"

def get_db_connection():
    if not os.path.exists(DB_NAME):
        raise HTTPException(status_code=500, detail="Database not found. Please run data_pipeline.py first.")
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

@app.get("/api/companies")
def get_companies():
    """Returns a list of all available companies"""
    conn = get_db_connection()
    df = pd.read_sql_query("SELECT * FROM companies", conn)
    conn.close()
    return df.to_dict(orient="records")

@app.get("/api/data/{symbol}")
def get_data(symbol: str, days: int = Query(30, description="Number of days to fetch")):
    """Returns the last {days} days of stock data for a given symbol"""
    conn = get_db_connection()
    query = """
        SELECT * FROM stock_data 
        WHERE Symbol = ? 
        ORDER BY Date DESC 
        LIMIT ?
    """
    df = pd.read_sql_query(query, conn, params=(symbol, days))
    conn.close()
    
    if df.empty:
        raise HTTPException(status_code=404, detail="Symbol not found")
        
    # Reverse to return chronological order
    df = df.iloc[::-1]
    
    # Fill NaN values with None (null in JSON)
    df = df.where(pd.notnull(df), None)
    
    return df.to_dict(orient="records")

@app.get("/api/summary/{symbol}")
def get_summary(symbol: str):
    """Returns the 52-week high, low, average close, and latest volatility score"""
    conn = get_db_connection()
    # Get last 252 trading days (~1 year)
    query = """
        SELECT * FROM stock_data 
        WHERE Symbol = ? 
        ORDER BY Date DESC 
        LIMIT 252
    """
    df = pd.read_sql_query(query, conn, params=(symbol,))
    conn.close()
    
    if df.empty:
        raise HTTPException(status_code=404, detail="Symbol not found")
        
    summary = {
        "symbol": symbol,
        "52_week_high": float(df['Close'].max()),
        "52_week_low": float(df['Close'].min()),
        "average_close": float(df['Close'].mean()),
        "current_price": float(df.iloc[0]['Close']),
        "latest_volatility_score": float(df.iloc[0]['Volatility_Score']) if not pd.isna(df.iloc[0]['Volatility_Score']) else None,
        "latest_daily_return": float(df.iloc[0]['Daily_Return']) if not pd.isna(df.iloc[0]['Daily_Return']) else None,
    }
    return summary

@app.get("/api/compare")
def compare_stocks(symbol1: str, symbol2: str, days: int = Query(30)):
    """Compare two stocks' performance over the last {days} days"""
    conn = get_db_connection()
    query = """
        SELECT Date, Close, Symbol FROM stock_data 
        WHERE Symbol IN (?, ?) 
        ORDER BY Date DESC 
        LIMIT ?
    """
    # Fetching limits for BOTH symbols interleaved? The limit will be applied to the total results, which is wrong.
    # Better to fetch them individually.
    query1 = "SELECT Date, Close FROM stock_data WHERE Symbol = ? ORDER BY Date DESC LIMIT ?"
    df1 = pd.read_sql_query(query1, conn, params=(symbol1, days))
    df2 = pd.read_sql_query(query1, conn, params=(symbol2, days))
    conn.close()
    
    if df1.empty or df2.empty:
        raise HTTPException(status_code=404, detail="One or both symbols not found")
        
    df1 = df1.iloc[::-1].reset_index(drop=True)
    df2 = df2.iloc[::-1].reset_index(drop=True)
    
    # Calculate percentage change from the start of the period
    if not df1.empty:
        df1['Percent_Change'] = (df1['Close'] - df1['Close'].iloc[0]) / df1['Close'].iloc[0] * 100
    if not df2.empty:
        df2['Percent_Change'] = (df2['Close'] - df2['Close'].iloc[0]) / df2['Close'].iloc[0] * 100
        
    return {
        "symbol1": {
            "symbol": symbol1,
            "data": df1.where(pd.notnull(df1), None).to_dict(orient="records")
        },
        "symbol2": {
            "symbol": symbol2,
            "data": df2.where(pd.notnull(df2), None).to_dict(orient="records")
        }
    }

# Serve the React frontend in production
frontend_path = os.path.join(os.path.dirname(__file__), "frontend", "dist")

if os.path.exists(frontend_path):
    app.mount("/assets", StaticFiles(directory=os.path.join(frontend_path, "assets")), name="assets")
    
    @app.get("/{full_path:path}")
    def serve_frontend(full_path: str):
        # Serve index.html for all non-API routes (for React Router if used, though we might not need it)
        if full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="API route not found")
        
        file_path = os.path.join(frontend_path, full_path)
        if os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(frontend_path, "index.html"))

if __name__ == "__main__":
    import uvicorn
    # Make sure we run data pipeline if db doesnt exist
    if not os.path.exists(DB_NAME):
        from data_pipeline import fetch_and_process_data
        fetch_and_process_data()
        
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
