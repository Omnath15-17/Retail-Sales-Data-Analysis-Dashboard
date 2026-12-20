
from pathlib import Path
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent
DATA_DIR = ROOT_DIR / "data"
DEFAULT_DATA_PATH = DATA_DIR / "superstore.csv"
COLUMN_ALIASES = {
    "order_id": ["order id", "order_id", "orderid"],
    "order_date": ["order date", "order_date", "date", "sales date"],
    "sales": ["sales", "revenue", "total sales"],
    "profit": ["profit", "net profit"],
    "quantity": ["quantity", "qty", "units sold"],
    "discount": ["discount", "discount rate"],
    "category": ["category", "product category"],
    "sub_category": ["sub-category", "sub category", "subcategory"],
    "region": ["region", "sales region"],
    "customer_id": ["customer id", "customer_id", "customerid"],
    "product_name": ["product name", "product_name", "product"]}

def normalize_column_name(column):
    "Standardize column names for matching."
    return " ".join(str(column).strip().lower().split())


def load_sales_data(source=None):
    """
    Load and clean a retail sales CSV.
    Parameters
    ----------
    source : str, Path, or file-like object, optional
        CSV path or uploaded file. Defaults to data/superstore.csv.

    Returns
    -------
    df : pandas.DataFrame
        Cleaned dataset with standardized column names.
    report : dict
        Basic information about the cleaning process.
    """
    if source is None:
        source = DEFAULT_DATA_PATH

    if isinstance(source, (str, Path)):
        source = Path(source)
        if not source.exists():
            raise FileNotFoundError(
                f"Dataset not found: {source}\n"
                "Place your CSV at data/superstore.csv "
                "or upload it through the dashboard.")

# HANDLING EXCEPTION:
    try:
        df = pd.read_csv(source)
    except UnicodeDecodeError:
        if hasattr(source, "seek"):
            source.seek(0)
        df = pd.read_csv(source, encoding="latin-1")

    if df.empty:
        raise ValueError("The CSV file contains no records.")

    original_rows = len(df)
    original_columns = list(df.columns)

    # Match different dataset column names.
    normalized_aliases = {
        key: {normalize_column_name(name) for name in names}
        for key, names in COLUMN_ALIASES.items()}

    rename_map = {}
    for column in df.columns:
        normalized = normalize_column_name(column)

        for standard_name, aliases in normalized_aliases.items():
            if normalized in aliases:
                rename_map[column] = standard_name
                break
    df = df.rename(columns=rename_map)

    if df.columns.duplicated().any():
        duplicates = df.columns[df.columns.duplicated()].tolist()
        raise ValueError(
            f"Multiple columns map to the same name: {duplicates}")

    # These two columns are essential for this project.
    required = ["order_date", "sales"]
    missing = [column for column in required if column not in df.columns]

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}. "
            f"Available columns: {list(df.columns)}")

    # Convert dates and numeric fields.
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    numeric_columns = ["sales", "profit", "quantity", "discount"]

    for column in numeric_columns:
        if column in df.columns:
            # Also handles values stored as currency strings.
            df[column] = pd.to_numeric(
                df[column].astype(str)
                .str.replace(",", "", regex=False)
                .str.replace("$", "", regex=False)
                .str.strip(),errors="coerce")

    # Record data quality issues before cleaning.
    invalid_date_rows = int(df["order_date"].isna().sum())
    invalid_sales_rows = int(df["sales"].isna().sum())
    duplicate_rows = int(df.duplicated().sum())

    # Remove exact duplicate records.
    df = df.drop_duplicates().copy()

    # Remove rows that cannot support date-based sales analysis.
    df = df.dropna(subset=["order_date", "sales"]).copy()

    # Optional dimensions: keep the dashboard usable when absent.
    optional_defaults = {
        "profit": 0,
        "quantity": 0,
        "discount": 0,
        "category": "Unknown",
        "sub_category": "Unknown",
        "region": "Unknown",
        "customer_id": pd.NA,
        "product_name": "Unknown",
        "order_id": pd.NA}

    for column, default in optional_defaults.items():
        if column not in df.columns:
            df[column] = default
    for column in [
        "category", "sub_category", "region", "product_name"]:
        df[column] = (
            df[column]
            .fillna("Unknown")
            .astype(str)
            .str.strip()
            .replace("", "Unknown"))

    df["order_year"] = df["order_date"].dt.year
    df["order_month"] = df["order_date"].dt.month
    df["month"] = df["order_date"].dt.to_period("M").astype(str)

    report = {
        "original_rows": original_rows,
        "cleaned_rows": len(df),
        "removed_duplicates": duplicate_rows,
        "invalid_date_rows": invalid_date_rows,
        "invalid_sales_rows": invalid_sales_rows,
        "original_columns": original_columns}

    if df.empty:
        raise ValueError(
            "No valid records remain after cleaning the dataset.")
    return df, report
