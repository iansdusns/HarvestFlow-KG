# 🌱 HarvestFlow KG

### AI-Powered Demand Forecasting & Smart Procurement for Cafes in Kyrgyzstan

HarvestFlow KG is a smart procurement platform designed to help cafes and restaurants in Kyrgyzstan manage inventory, forecast ingredient demand, and make better purchasing decisions while connecting local businesses with farmers and suppliers.

## &#x20;The Problem

Small cafes and restaurants often struggle with:

- Unpredictable ingredient demand.
- Food waste caused by over-purchasing.
- Stock shortages caused by poor planning.
- Difficulty finding and coordinating with local suppliers.

At the same time, local farmers and suppliers need better access to business customers.

## &#x20;Our Solution

HarvestFlow KG connects cafes with local suppliers through an intelligent procurement workflow.

The platform helps businesses:

- Track current ingredient inventory.
- Forecast demand for the next 7 days.
- Calculate recommended purchase quantities.
- Browse local suppliers.
- Create and manage purchase orders.
- Update inventory when orders are received.

## &#x20;AI & Machine Learning

HarvestFlow uses a Python-based forecasting module.

- **Random Forest Regression:** designed for products with sufficient historical usage data.
- **Average-based fallback:** provides transparent predictions when historical data is limited.
- **Demand forecasting:** estimates ingredient requirements for the next 7 days.
- **Procurement recommendations:** compares predicted demand with current stock.

The current demonstration uses a small dataset. More historical data will be needed to evaluate and improve forecasting accuracy.

## &#x20;Technology Stack

**Frontend**

- HTML5
- CSS3
- JavaScript

**Backend**

- Python
- FastAPI
- SQLAlchemy

**Database**

- MySQL

**Machine Learning**

- Scikit-learn
- Random Forest Regressor
- Pandas
- NumPy

## &#x20;Main Features

- Inventory management
- 7-day AI demand forecasting
- Smart purchase recommendations
- Supplier management
- Purchase order creation
- Order receiving and automatic stock updates
- Dashboard with inventory and procurement overview

## &#x20;Project Structure

```text
HarvestFlow/
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── ml_model.py
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── .gitignore
└── README.md
```

## &#x20;Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/iansdusns/HarvestFlow-KG.git
cd HarvestFlow-KG
```

### 2. Set up the backend

```bash
cd backend
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure the database

Create a MySQL database named `harvestflow`.

Copy `.env.example` to `.env` and configure your local database connection settings.

### 4. Start the backend

```bash
uvicorn main:app --host 127.0.0.1 --port 8001
```

API documentation:

[http://127.0.0.1:8001/docs](http://127.0.0.1:8001/docs)

### 5. Start the frontend

Open a second terminal:

```bash
cd frontend
python -m http.server 5500
```

Open:

[http://127.0.0.1:5500](http://127.0.0.1:5500)

## &#x20;Vision

Our vision is to build a smarter and more connected food supply chain in Kyrgyzstan by helping cafes make data-driven purchasing decisions and creating better opportunities for local farmers and suppliers.

## &#x20;Project Status

**MVP — Minimum Viable Product**

Developed as a hackathon project for HACK BISHKEK: Building a Better City.

---

**Built with 💚 for a smarter food supply chain in Kyrgyzstan.**
