 # ============================================================
# FILE: src/eda_analysis.py
# PURPOSE: Perform Exploratory Data Analysis (EDA)
# EDA = Understanding your data by calculating statistics
# and finding patterns BEFORE making charts
# ============================================================

import pandas as pd
import numpy as np
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.data_loader import load_cleaned_data


def sales_overview(df):
    """
    Print high-level summary of sales performance.
    This is what a business manager sees on day 1.
    """

    print("\n" + "="*55)
    print("         💰 SALES OVERVIEW SUMMARY")
    print("="*55)

    total_revenue    = df['Amount'].sum()
    total_orders     = df['Order ID'].nunique()
    avg_order_value  = total_revenue / total_orders if total_orders > 0 else 0
    total_units_sold = df['Qty'].sum() if 'Qty' in df.columns else 0

    print(f"  💰 Total Revenue     : ₹{total_revenue:,.2f}")
    print(f"  🛒 Total Orders      : {total_orders:,}")
    print(f"  📦 Total Units Sold  : {total_units_sold:,}")
    print(f"  🎯 Avg Order Value   : ₹{avg_order_value:,.2f}")

    if 'Date' in df.columns:
        print(f"  📅 Date Range        : "
              f"{df['Date'].min().date()} → {df['Date'].max().date()}")

    print("="*55)

    return {
        'total_revenue'   : total_revenue,
        'total_orders'    : total_orders,
        'avg_order_value' : avg_order_value,
        'total_units_sold': total_units_sold
    }


def monthly_sales_trend(df):
    """
    Calculate total sales by month.
    Answers: Which month has highest/lowest sales?
    """

    print("\n📅 MONTHLY SALES TREND:")
    print(f"{'─'*45}")

    monthly = df.groupby(['Year', 'Month', 'Month_Name'])['Amount'].sum().reset_index()
    monthly = monthly.sort_values(['Year', 'Month'])
    monthly.columns = ['Year', 'Month_Num', 'Month_Name', 'Total_Revenue']

    # Format revenue as currency
    monthly['Revenue_Display'] = monthly['Total_Revenue'].apply(
        lambda x: f"₹{x:,.0f}"
    )

    print(monthly[['Year', 'Month_Name', 'Revenue_Display']].to_string(index=False))

    best_month = monthly.loc[monthly['Total_Revenue'].idxmax()]
    print(f"\n  🏆 Best Month  : {best_month['Month_Name']} {best_month['Year']}"
          f" — ₹{best_month['Total_Revenue']:,.0f}")

    return monthly


def category_analysis(df):
    """
    Analyze sales by product category.
    Answers: Which product category earns the most?
    """

    if 'Category' not in df.columns:
        print("⚠️  'Category' column not found in dataset")
        return None

    print("\n📦 SALES BY PRODUCT CATEGORY:")
    print(f"{'─'*55}")

    category_sales = df.groupby('Category').agg(
        Total_Revenue =('Amount', 'sum'),
        Total_Orders  =('Order ID', 'count'),
        Avg_Order_Val =('Amount', 'mean'),
        Total_Units   =('Qty', 'sum')
    ).reset_index()

    category_sales = category_sales.sort_values('Total_Revenue', ascending=False)

    # Add revenue share percentage
    category_sales['Revenue_Share_%'] = (
        category_sales['Total_Revenue'] /
        category_sales['Total_Revenue'].sum() * 100
    ).round(2)

    print(category_sales.to_string(index=False))

    top = category_sales.iloc[0]
    print(f"\n  🏆 Top Category: {top['Category']}"
          f" — ₹{top['Total_Revenue']:,.0f}"
          f" ({top['Revenue_Share_%']}% of total revenue)")

    return category_sales


def state_analysis(df):
    """
    Analyze sales by shipping state.
    Answers: Which states are the biggest markets?
    """

    col = 'ship-state'
    if col not in df.columns:
        print(f"⚠️  '{col}' column not found")
        return None

    print("\n🗺️  SALES BY STATE (Top 10):")
    print(f"{'─'*45}")

    state_sales = df.groupby(col).agg(
        Total_Revenue=('Amount', 'sum'),
        Total_Orders =('Order ID', 'count')
    ).reset_index()

    state_sales.columns = ['State', 'Total_Revenue', 'Total_Orders']
    state_sales = state_sales.sort_values('Total_Revenue', ascending=False)

    # Remove 'Unknown' state
    state_sales = state_sales[state_sales['State'] != 'Unknown']

    top10 = state_sales.head(10)
    print(top10.to_string(index=False))

    top_state = state_sales.iloc[0]
    print(f"\n  🏆 Top State: {top_state['State']}"
          f" — ₹{top_state['Total_Revenue']:,.0f}")

    return state_sales


def order_status_analysis(df):
    """
    Analyze order fulfillment status.
    Answers: How many orders were delivered vs cancelled vs returned?
    """

    col = 'Status'
    if col not in df.columns:
        print(f"⚠️  '{col}' column not found")
        return None

    print("\n📬 ORDER STATUS BREAKDOWN:")
    print(f"{'─'*45}")

    status_counts = df[col].value_counts().reset_index()
    status_counts.columns = ['Status', 'Order_Count']
    status_counts['Percentage'] = (
        status_counts['Order_Count'] / status_counts['Order_Count'].sum() * 100
    ).round(2)

    print(status_counts.to_string(index=False))

    return status_counts


def fulfillment_analysis(df):
    """
    Analyze sales by fulfillment type (Amazon vs Merchant).
    Answers: Which fulfillment method performs better?
    """

    col = 'Fulfilment'
    if col not in df.columns:
        print(f"⚠️  '{col}' column not found")
        return None

    print("\n🚚 FULFILLMENT TYPE ANALYSIS:")
    print(f"{'─'*45}")

    fulfil = df.groupby(col).agg(
        Total_Revenue=('Amount', 'sum'),
        Total_Orders =('Order ID', 'count'),
        Avg_Amount   =('Amount', 'mean')
    ).reset_index()

    fulfil['Revenue_Share_%'] = (
        fulfil['Total_Revenue'] / fulfil['Total_Revenue'].sum() * 100
    ).round(2)

    print(fulfil.to_string(index=False))

    return fulfil


def size_analysis(df):
    """
    Analyze which product sizes sell most.
    Answers: Should we stock more M or L or XL?
    """

    col = 'Size'
    if col not in df.columns:
        print(f"⚠️  '{col}' column not found")
        return None

    print("\n👕 SALES BY PRODUCT SIZE:")
    print(f"{'─'*45}")

    size_sales = df.groupby(col).agg(
        Total_Revenue=('Amount', 'sum'),
        Total_Orders =('Order ID', 'count'),
        Total_Units  =('Qty', 'sum')
    ).reset_index()

    size_sales = size_sales.sort_values('Total_Orders', ascending=False)

    print(size_sales.to_string(index=False))

    top_size = size_sales.iloc[0]
    print(f"\n  🏆 Most Popular Size: {top_size[col]}"
          f" — {top_size['Total_Orders']:,} orders")

    return size_sales


def run_full_eda():
    """
    Run all EDA functions in one go.
    """

    print("="*55)
    print("    🔍 STARTING FULL EDA ANALYSIS")
    print("="*55)

    # Load cleaned data
    df = load_cleaned_data()

    if df is None:
        print("❌ Cannot run EDA. Please clean data first.")
        return

    # Run all analysis functions
    overview      = sales_overview(df)
    monthly       = monthly_sales_trend(df)
    category      = category_analysis(df)
    state         = state_analysis(df)
    status        = order_status_analysis(df)
    fulfillment   = fulfillment_analysis(df)
    size          = size_analysis(df)

    print("\n" + "="*55)
    print("    ✅ EDA ANALYSIS COMPLETE!")
    print("="*55)

    return {
        'df'         : df,
        'overview'   : overview,
        'monthly'    : monthly,
        'category'   : category,
        'state'      : state,
        'status'     : status,
        'fulfillment': fulfillment,
        'size'       : size
    }


# Run directly with: python src/eda_analysis.py
if __name__ == "__main__":
    run_full_eda()
