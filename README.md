
# Retail Sales Data Analysis Dashboard

An interactive retail sales analytics dashboard built with Python,
Pandas, Plotly, and Streamlit.

## Project Overview

This project explores retail transaction data to understand sales
performance, profitability, product categories, and regional trends.

Users can upload a CSV dataset, filter the records, view interactive
charts, inspect product performance, and download analysis results.

## Features

- Data loading and cleaning
- Data quality report
- Sales, profit, order/record, and quantity metrics
- Date, region, and category filters
- Monthly sales and profit trends
- Category and regional sales comparisons
- Discount and profit analysis
- Product subcategory performance table
- Downloadable CSV reports
- Quick business insights

## Technology Stack

- Python
- Pandas
- NumPy
- Plotly
- Streamlit
- Git and GitHub

## Project Structure

    retail-sales-analysis/
    ├── data/
    ├── app.py
    ├── analysis.py
    ├── data_utils.py
    ├── requirements.txt
    ├── README.md
    └── .gitignore

## Getting Started

### 1. Clone the repository

    git clone YOUR_GITHUB_REPOSITORY_URL
    cd retail-sales-analysis

### 2. Create a virtual environment

    python -m venv .venv

Activate it on Windows:

    .venv\Scripts\activate

### 3. Install dependencies

    python -m pip install -r requirements.txt

### 4. Add your dataset

Place your CSV at:

    data/superstore.csv

Alternatively, start the dashboard and upload a CSV using
the sidebar.

### 5. Run the dashboard

    streamlit run app.py

### 6. Run the analysis script

    python analysis.py

The analysis script saves summary CSV files to the outputs directory.

## Dataset

The project expects a retail sales CSV with at least an order date
and sales amount. Profit, category, region, discount, customer ID,
and other fields improve the analysis.

Add your dataset source, attribution, and license information here.

## Limitations

- Results depend on the quality and coverage of the dataset.
- Missing profit data cannot support reliable profitability conclusions.
- Order counts require a genuine order identifier.
- Observed relationships do not automatically establish causation.

## Future Improvements

- SQL-based analysis
- Customer segmentation
- Sales forecasting
- Automated data-quality tests
- Cloud deployment
- Additional business KPIs

## Author

Add your name and GitHub profile here.
