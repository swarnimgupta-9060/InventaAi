"""
Load and prepare the VendorIQ sales dataset.

Expected file: data/ecommerce_sales_data.csv
Required columns: Order Date, Product Name (or Product), Category,
Region, Quantity, Sales, Profit.
"""
from pathlib import Path
from typing import Union
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "ecommerce_sales_data.csv"

COLUMN_ALIASES = {
    "Order Date": ("order date",),
    "Product": ("product", "product name"),
    "Category": ("category",),
    "Region": ("region",),
    "Quantity": ("quantity",),
    "Sales": ("sales",),
    "Profit": ("profit",),
}


def load_data(filepath: Union[str, Path] = DATA_PATH) -> pd.DataFrame:
    """Load, validate and prepare the sales dataset."""
    csv_path = Path(filepath).expanduser()
    if not csv_path.is_file():
        raise FileNotFoundError(
            "VendorIQ dataset was not found.\n"
            f"Expected location: {csv_path}\n\n"
            "Place the CSV in the project's 'data' folder and name it "
            "'ecommerce_sales_data.csv'. See README.md."
        )

    df = pd.read_csv(csv_path)
    normalized = {str(col).strip().casefold(): col for col in df.columns}
    rename_map = {}
    missing = []

    for canonical, aliases in COLUMN_ALIASES.items():
        source = next((normalized[a] for a in aliases if a in normalized), None)
        if source is None:
            missing.append(canonical)
        else:
            rename_map[source] = canonical

    if missing:
        raise ValueError(
            "Dataset is missing required columns: " + ", ".join(missing)
            + ". Expected: Order Date, Product Name (or Product), Category, "
              "Region, Quantity, Sales, Profit."
        )

    df = df.rename(columns=rename_map)[list(COLUMN_ALIASES)].copy()
    df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")
    for col in ("Quantity", "Sales", "Profit"):
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=list(COLUMN_ALIASES))
    df = df.rename(columns={
        "Order Date": "order_date",
        "Product": "product",
        "Category": "category",
        "Region": "region",
        "Quantity": "quantity",
        "Sales": "sales",
        "Profit": "profit",
    })

    df["year"] = df["order_date"].dt.year
    df["month"] = df["order_date"].dt.month
    df["month_name"] = df["order_date"].dt.strftime("%b %Y")
    df["day_of_week"] = df["order_date"].dt.day_name()
    df["quarter"] = df["order_date"].dt.quarter
    df["basket_id"] = df["order_date"].dt.strftime("%Y-%m-%d")

    if df.empty:
        raise ValueError("The dataset contains no usable rows after cleaning.")
    return df.reset_index(drop=True)


def get_all_products(df: pd.DataFrame) -> list:
    """Return sorted list of unique product names."""
    return sorted(df["product"].astype(str).unique().tolist())


def get_kpi_metrics(df: pd.DataFrame) -> dict:
    """Compute the headline dashboard KPIs."""
    total_sales = df["sales"].sum()
    total_profit = df["profit"].sum()
    margin = total_profit / total_sales * 100 if total_sales else 0.0
    return {
        "total_revenue": total_sales,
        "total_profit": total_profit,
        "total_records": len(df),
        "unique_products": df["product"].nunique(),
        "unique_baskets": df["basket_id"].nunique(),
        "profit_margin": margin,
        "top_product": df.groupby("product")["sales"].sum().idxmax(),
        "top_region": df.groupby("region")["sales"].sum().idxmax(),
        "top_category": df.groupby("category")["sales"].sum().idxmax(),
    }


if __name__ == "__main__":
    data = load_data()
    print("Shape:", data.shape)
    print("Columns:", data.columns.tolist())
    print("\nKPIs:")
    for key, value in get_kpi_metrics(data).items():
        print(f"  {key}: {value}")
