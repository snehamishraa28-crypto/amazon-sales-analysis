 # ============================================================
# FILE: src/data_cleaner.py
# PURPOSE: Clean the raw dataset step by step
# This file takes raw messy data and returns clean data
# ============================================================

import pandas as pd
import numpy as np
import os
import sys

# Add project root to path so we can import from src/
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data_loader import load_raw_data


def drop_useless_columns(df):
    """
    Remove columns that are mostly empty or not useful.
    
    Rule: If a column is more than 70% empty → drop it.
    Also drop columns we know are not needed.
    """

    print("\n🔹 STEP 1: Dropping useless columns...")

    cols_before = df.shape[1]
    cols_to_drop = []

    # Auto-detect columns with more than 70% missing values
    for col in df.columns:
        missing_pct = df[col].isnull().sum() / len(df) * 100
        if missing_pct > 70:
            cols_to_drop.append(col)
            print(f"   ❌ '{col}' — {missing_pct:.1f}% empty → dropping")

    # Manually add known useless columns
    manual_drop = ['index', 'Unnamed: 22', 'New', 'PendingS']
    for col in manual_drop:
        if col in df.columns and col not in cols_to_drop:
            cols_to_drop.append(col)
            print(f"   ❌ '{col}' — not needed → dropping")

    # Drop them all at once
    df = df.drop(columns=cols_to_drop, errors='ignore')

    print(f"   ✅ Dropped {len(cols_to_drop)} columns")
    print(f"   📋 Columns: {cols_before} → {df.shape[1]}")

    return df


def clean_column_names(df):
    """
    Remove extra spaces from column names.
    Consistent naming prevents KeyError bugs later.
    """

    print("\n🔹 STEP 2: Cleaning column names...")

    # Strip whitespace from all column names
    df.columns = df.columns.str.strip()

    print(f"   ✅ All column names cleaned (spaces removed)")

    return df


def handle_missing_values(df):
    """
    Fill or drop missing values using smart strategies:
    - Numbers  → fill with 0
    - Text     → fill with 'Unknown'
    - Order ID → drop rows (can't track without ID)
    """

    print("\n🔹 STEP 3: Handling missing values...")

    # Fill numeric columns with 0
    numeric_cols = ['Amount', 'Qty']
    for col in numeric_cols:
        if col in df.columns:
            missing = df[col].isnull().sum()
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
            print(f"   ✅ '{col}' — filled {missing:,} missing values with 0")

    # Fill text/location columns with 'Unknown'
    text_cols = ['ship-city', 'ship-state', 'ship-postal-code',
                 'ship-country', 'Courier Status', 'currency']
    for col in text_cols:
        if col in df.columns:
            missing = df[col].isnull().sum()
            df[col] = df[col].fillna('Unknown')
            if missing > 0:
                print(f"   ✅ '{col}' — filled {missing:,} missing with 'Unknown'")

    # Drop rows where Order ID is missing
    if 'Order ID' in df.columns:
        before = len(df)
        df = df.dropna(subset=['Order ID'])
        dropped = before - len(df)
        if dropped > 0:
            print(f"   ✅ 'Order ID' — dropped {dropped:,} rows (no Order ID)")

    print(f"   📊 Rows remaining: {len(df):,}")

    return df


def fix_data_types(df):
    """
    Convert columns to their correct data types:
    - Date → datetime
    - Amount, Qty → numeric
    """

    print("\n🔹 STEP 4: Fixing data types...")

    # Convert Date column to datetime
    if 'Date' in df.columns:
        df['Date'] = pd.to_datetime(
            df['Date'],
            dayfirst=True,    # Format is DD-MM-YYYY
            errors='coerce'   # Invalid dates become NaT
        )

        # Drop rows where date couldn't be converted
        bad_dates = df['Date'].isnull().sum()
        if bad_dates > 0:
            df = df.dropna(subset=['Date'])
            print(f"   ⚠️  Dropped {bad_dates} rows with invalid dates")

        print(f"   ✅ 'Date' → datetime")
        print(f"      Range: {df['Date'].min().date()} → {df['Date'].max().date()}")

    # Ensure Amount is float
    if 'Amount' in df.columns:
        df['Amount'] = pd.to_numeric(df['Amount'], errors='coerce').fillna(0)
        print(f"   ✅ 'Amount' → float (numeric)")

    # Ensure Qty is integer
    if 'Qty' in df.columns:
        df['Qty'] = pd.to_numeric(df['Qty'], errors='coerce').fillna(0).astype(int)
        print(f"   ✅ 'Qty' → integer")

    return df


def create_new_features(df):
    """
    Create new columns from existing data.
    This is called Feature Engineering.
    New columns help us answer business questions.
    """

    print("\n🔹 STEP 5: Creating new features (Feature Engineering)...")

    if 'Date' in df.columns:

        # Extract time parts from Date
        df['Month']         = df['Date'].dt.month
        df['Month_Name']    = df['Date'].dt.strftime('%B')
        df['Year']          = df['Date'].dt.year
        df['Day_of_Week']   = df['Date'].dt.strftime('%A')
        df['Quarter']       = df['Date'].dt.quarter
        df['Quarter_Label'] = 'Q' + df['Quarter'].astype(str)
        df['Week_Number']   = df['Date'].dt.isocalendar().week.astype(int)

        print("   ✅ Date features created:")
        print("      Month, Month_Name, Year, Day_of_Week,")
        print("      Quarter, Quarter_Label, Week_Number")

    # Create Revenue Category (business segmentation)
    if 'Amount' in df.columns:
        df['Revenue_Category'] = pd.cut(
            df['Amount'],
            bins=[0, 500, 1000, 5000, float('inf')],
            labels=['Low (0-500)', 'Medium (500-1K)',
                    'High (1K-5K)', 'Premium (5K+)'],
            include_lowest=True
        )
        print("\n   ✅ 'Revenue_Category' created:")
        print("      Low / Medium / High / Premium")

    return df


def remove_duplicates(df):
    """
    Remove duplicate rows from the dataset.
    Duplicates can inflate revenue numbers and skew analysis.
    """

    print("\n🔹 STEP 6: Removing duplicate rows...")

    before = len(df)
    df = df.drop_duplicates()
    after = len(df)
    removed = before - after

    if removed > 0:
        print(f"   ✅ Removed {removed:,} duplicate rows")
    else:
        print(f"   ✅ No duplicates found — data is clean!")

    print(f"   📊 Final row count: {after:,}")

    return df


def save_cleaned_data(df, filename='amazon_cleaned.csv'):
    """
    Save the cleaned DataFrame to the data folder.
    """

    print(f"\n🔹 STEP 7: Saving cleaned data...")

    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    save_path = os.path.join(project_root, 'data', filename)

    # index=False means don't save row numbers as a column
    df.to_csv(save_path, index=False)

    print(f"   ✅ Saved to: {save_path}")
    print(f"   📊 Rows    : {df.shape[0]:,}")
    print(f"   📋 Columns : {df.shape[1]}")


def clean_pipeline():
    """
    Master function that runs ALL cleaning steps in order.
    Call this one function to clean the entire dataset.
    This is called a 'Pipeline' in Data Engineering.
    """

    print("="*55)
    print("    🚿 STARTING DATA CLEANING PIPELINE")
    print("="*55)

    # Step 0: Load raw data
    df = load_raw_data('amazon.csv')

    if df is None:
        print("❌ Cannot proceed — data file not found.")
        return None

    print(f"\n📊 Raw data: {df.shape[0]:,} rows × {df.shape[1]} columns")

    # Run all cleaning steps in order
    df = drop_useless_columns(df)
    df = clean_column_names(df)
    df = handle_missing_values(df)
    df = fix_data_types(df)
    df = create_new_features(df)
    df = remove_duplicates(df)

    # Save the result
    save_cleaned_data(df)

    # Final summary
    print("\n" + "="*55)
    print("    ✅ DATA CLEANING PIPELINE COMPLETE!")
    print("="*55)
    print(f"  Final Shape  : {df.shape[0]:,} rows × {df.shape[1]} columns")

    if 'Amount' in df.columns:
        print(f"  Total Revenue: ₹{df['Amount'].sum():,.2f}")

    if 'Order ID' in df.columns:
        print(f"  Total Orders : {df['Order ID'].nunique():,}")

    if 'Date' in df.columns:
        print(f"  Date Range   : {df['Date'].min().date()} → {df['Date'].max().date()}")

    print("="*55)

    return df


# ============================================================
# RUN THIS FILE DIRECTLY TO CLEAN DATA:
# python src/data_cleaner.py
# ============================================================

if __name__ == "__main__":
    clean_pipeline()
