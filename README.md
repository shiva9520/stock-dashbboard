# 📈 Stock Data Intelligence Dashboard

A full-stack financial analytics platform built to demonstrate real-world stock data engineering, REST API development, and modern dashboard design.

This project was created as part of an internship assignment to showcase backend development, data analysis, and frontend UI skills.

---

## 🚀 Features

* 📊 **Automated Data Collection**
  Fetches historical stock data using `yfinance` for Indian and US equities.

* 📈 **Financial Metrics Engine**
  Calculates:

  * Daily Return
  * 7-Day Moving Average
  * 52-Week High / Low
  * Volatility Score

* ⚡ **High-Performance Backend API**
  Built with **FastAPI** and powered by **SQLite**.

* 🎨 **Modern Interactive Dashboard**
  Built using **React + Vite**, featuring:

  * Glassmorphism UI
  * Responsive layout
  * Recharts visualizations
  * Smooth animations

---

## 🛠 Tech Stack

### Backend

* Python
* FastAPI
* Pandas
* yfinance
* SQLite

### Frontend

* React (Vite)
* Recharts
* Lucide React
* Custom CSS

---

## 📦 Installation

### 1️⃣ Install Dependencies

```bash
py -m pip install -r requirements.txt
```

> Use `python` or `python3` if `py` is unavailable.

---

### 2️⃣ Start Backend Server

```bash
python -m uvicorn app:app --reload
```

or

```bash
uvicorn app:app --reload
```

> If `stocks.db` does not exist, the project will automatically run the data pipeline during first launch. This may take 5–10 seconds.

---

### 3️⃣ Open Dashboard

Visit:

```text
http://localhost:8000/
```

---

## 📘 API Documentation

Swagger UI available at:

```text
http://localhost:8000/docs
```

---

## 🧠 Evaluation Criteria Covered

✅ Python & Data Handling
✅ REST API Design
✅ Real Financial Metrics
✅ Clean Dashboard UI
✅ Creative Custom Metric (Volatility Score)
✅ Documentation & Usability

---

## 🧪 Frontend Development Mode

```bash
cd frontend
npm install
npm run dev
```

## 👨‍💻 Author

Shiva Kashyap

---
