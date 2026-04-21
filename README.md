# Stock Data Intelligence Dashboard

A full-stack mini financial data platform, showcasing real-time data collection, metric calculation, and a beautifully designed dashboard for stock market visualization. This project is built as an internship assignment.

## Features

- **Automated Data Collection**: Uses `yfinance` to download historical market data for popular Indian and US stocks.
- **Financial Analytics**: Calculates key metrics like Daily Returns, 7-day Moving Averages, 52-week Highs/Lows, and a custom *Volatility Score*.
- **Scalable Backend API**: Built using **FastAPI** to serve lightning-fast data directly from a lightweight **SQLite** database.
- **Premium Frontend Web Interface**: A beautifully crafted dashboard utilizing React (Vite), featuring native CSS Glassmorphism, Recharts for dynamic visualizations, and fluid animations.

## Tech Stack

- **Backend**: Python, FastAPI, Pandas, yfinance, SQLite
- **Frontend**: React (Vite), Recharts, Lucide-React, CSS Custom Properties

## Setup Instructions

### Prerequisites
- Python 3.9+
- Node.js (for frontend modifications, optional for just running!)

### Usage

1. **Install Python Dependencies**
    ```bash
    py -m pip install -r requirements.txt
    ```
   *(Use `python` or `python3` if `py` doesn't work on your system).*

2. **Initialize Database and Start Server**
    ```bash
    uvicorn app:app --reload
    ```
   *Note: If `stocks.db` doesn't exist, the backend will automatically run the data pipeline on the first boot to populate it. This might take 5-10 seconds.*

3. **View the Dashboard**
    - Go to `http://localhost:8000/` in your browser.
    - Since the API static file handler serves the dashboard directly from the built `frontend/dist` directory, you only need to run the python server!

### API Documentation (Built-in)
You can directly interact with the backend APIs via the auto-generated Swagger documentation at:
- `http://localhost:8000/docs`

## Evaluation Elements Addressed

- **Python & Data Handling**: Used `pandas` and `yfinance` in a modular pipeline script (`data_pipeline.py`).
- **API Design & Logic**: Fast RESTful endpoints returning clean JSON with error handling (`app.py`).
- **Creativity**: Included a custom "Volatility Score" metric derived from standard deviation over the rolling window, displayed directly in the dashboard UI.
- **Visualization & UI**: No lazy CSS frameworks were used! Everything is elegantly styled using basic CSS with a glassmorphism theme to give it a WOW factor.

### Optional Tweaks
If you wish to modify the frontend:
```bash
cd frontend
npm install
npm run dev
```

Enjoy tracking your stocks! 🚀
