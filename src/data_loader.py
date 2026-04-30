 # ============================================================
# FILE: src/data_loader.py
# PURPOSE: Load the dataset from the data folder
# This file is responsible for ONE job only — loading data
# This is called "Separation of Concerns" in software engineering
# ============================================================

import pandas as pd
import os


def load_raw_data(filename='amazon.csv'):
    """
    Load the raw Amazon Sales dataset from the data folder.
    
    What this function does:
    - Finds the data folder automatically (no matter where you run from)
    - Reads the CSV file into a pandas DataFrame
    - Returns the DataFrame for further processing
    
    Parameters:
        filename (str): Name of the CSV file (default: 'amazon.csv')
    
    Returns:
        df (DataFrame): Raw loaded data
    """

    # Get the root folder of the project automatically
    # __file__ = path of this current file (data_loader.py)
    # os.path.dirname goes one folder up
    # We go up twice: from src/ → project root
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    # Build the full path to the data file
    # Example: C:/Users/Dell/Desktop/amazon-sales-analysis/data/amazon.csv
    data_path = os.path.join(project_root, 'data', filename)

    # Check if file actually exists before trying to load it
    if not os.path.exists(data_path):
        print(f"❌ ERROR: File not found at: {data_path}")
        print(f"   Please make sure '{filename}' is inside the 'data' folder")
        return None

    print(f"📂 Loading file from: {data_path}")

    # Load the CSV file into a DataFrame
    df = pd.read_csv(
        data_path,
        encoding='unicode_escape',  # Handles special characters like ₹
        low_memory=False            # Prevents mixed type warnings
    )

    print(f"✅ Raw data loaded successfully!")
    print(f"   Rows    : {df.shape[0]:,}")
    print(f"   Columns : {df.shape[1]}")

    return df


def load_cleaned_data(filename='amazon_cleaned.csv'):
    """
    Load the already-cleaned dataset.
    Use this in EDA and visualization scripts.
    
    Parameters:
        filename (str): Name of the cleaned CSV file
    
    Returns:
        df (DataFrame): Cleaned data ready for analysis
    """

    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_path = os.path.join(project_root, 'data', filename)

    # Check if cleaned file exists
    if not os.path.exists(data_path):
        print(f"❌ ERROR: Cleaned file not found at: {data_path}")
        print(f"   Please run data_cleaner.py first to generate cleaned data.")
        return None

    print(f"📂 Loading cleaned data from: {data_path}")

    df = pd.read_csv(data_path, low_memory=False)

    # Re-convert Date column to datetime (CSV saves it as text)
    if 'Date' in df.columns:
        df['Date'] = pd.to_datetime(df['Date'], errors='coerce')

    print(f"✅ Cleaned data loaded successfully!")
    print(f"   Rows    : {df.shape[0]:,}")
    print(f"   Columns : {df.shape[1]}")

    return df


def get_basic_info(df):
    """
    Print basic information about any DataFrame.
    Useful for quick inspection at any stage.
    
    Parameters:
        df (DataFrame): Any pandas DataFrame
    """

    if df is None:
        print("❌ No data to show. DataFrame is None.")
        return

    print("\n" + "="*55)
    print("       📋 DATASET BASIC INFORMATION")
    print("="*55)
    print(f"  Rows         : {df.shape[0]:,}")
    print(f"  Columns      : {df.shape[1]}")
    print(f"  Total Cells  : {df.size:,}")
    print(f"  Missing Vals : {df.isnull().sum().sum():,}")
    print(f"  Duplicates   : {df.duplicated().sum():,}")
    print(f"\n  Column Names & Data Types:")
    print(f"  {'─'*40}")
    for col in df.columns:
        dtype = str(df[col].dtype)
        missing = df[col].isnull().sum()
        print(f"  {col:<30} {dtype:<12} missing={missing}")
    print("="*55)


# ============================================================
# TEST THIS FILE DIRECTLY
# When you run: python src/data_loader.py
# It will execute the code below to test the functions
# ============================================================

if __name__ == "__main__":
    print("🧪 Testing data_loader.py...")
    print()

    # Test loading raw data
    raw_df = load_raw_data('amazon.csv')

    if raw_df is not None:
        get_basic_info(raw_df)
