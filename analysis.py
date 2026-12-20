from pathlib import Path
import pandas as pd
from data_utils import load_sales_data

ROOT_DIR = Path(__file__).resolve().parent

OUTPUT_DIR = ROOT_DIR / "outputs"

def main():
    OUTPUT_DIR.mkdir(exist_ok=True)
df, report = load_sales_data()



print("\n========== DATA QUALITY REPORT ==========")

for key, value in report.items():
    print(f"{key}: {value}")

print("\n========== DATASET OVERVIEW ==========")

print(f"Rows: {len(df):,}")

print(f"Columns: {len(df.columns):,}")

print(f"Date range: {df['order_date'].min().date()} "

f"to {df['order_date'].max().date()}")

print("\n========== KEY METRICS ==========")

print(f"Total sales: ${df['sales'].sum():,.2f}")

print(f"Total profit: ${df['profit'].sum():,.2f}")

print(f"Total quantity: {df['quantity'].sum():,.0f}")

if df["order_id"].notna().any():
    total_orders = df["order_id"].nunique()
    print(f"Unique orders: {total_orders:,}")

else:
    print("Unique orders: unavailable; ""the dataset has no order IDs.")

if df["customer_id"].notna().any():
    print(f"Unique customers: {df['customer_id'].nunique():,}")

else:
    print("Unique customers: unavailable.")

# Monthly sales and profit.

monthly = (

df.groupby("month", as_index=False)
.agg(
sales=("sales", "sum"),
profit=("profit", "sum"),
quantity=("quantity", "sum")).sort_values("month"))
# Performance by product category.
category_summary = (
df.groupby("category", as_index=False).agg(
sles=("sales", "sum"),
profit=("profit", "sum"),
quantity=("quantity", "sum")).sort_values("sales", ascending=False))

# Performance by region.
region_summary = (
df.groupby("region", as_index=False).agg(sales=("sales", "sum"),
                                         profit=("profit", "sum"),
                                         quantity=("quantity", "sum")).sort_values("sales", ascending=False))
# Product subcategory performance.
product_summary = (df.groupby("sub_category", as_index=False).agg(sales=("sales", "sum"),
                                                                  profit=("profit", "sum"),
                                                                  quantity=("quantity", "sum")).sort_values("sales", ascending=False))


summaries = {"monthly_sales.csv": monthly,
             "category_summary.csv": category_summary,
             "region_summary.csv": region_summary,
             "subcategory_summary.csv": product_summary}

for filename, summary in summaries.items():
    summary.to_csv(OUTPUT_DIR / filename, index=False)

print("\n========== TOP CATEGORIES BY SALES ==========")
print(category_summary.head(5).to_string(index=False))


print("\n========== TOP REGIONS BY SALES ==========")
print(region_summary.head(5).to_string(index=False))

print("\n========== TOP SUBCATEGORIES BY SALES ==========")
print(product_summary.head(5).to_string(index=False))

print(f"\nSummary files saved to: {OUTPUT_DIR}")

if __name__ == "__main__":
    main()