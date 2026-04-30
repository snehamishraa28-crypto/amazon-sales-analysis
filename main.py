 # ============================================================
# FILE: main.py
# PURPOSE: Run the ENTIRE project with one command
# This is the entry point of the project
# Run it with: python main.py
# ============================================================

import sys
import os

# Add project root to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.data_cleaner      import clean_pipeline
from src.eda_analysis      import run_full_eda
from src.visualizations    import generate_all_charts
from src.business_insights import generate_insights


def main():

    print("\n" + "🟦"*28)
    print("   🚀 AMAZON SALES ANALYSIS — FULL PIPELINE")
    print("🟦"*28)

    # STAGE 1: Clean the data
    print("\n\n⚙️  STAGE 1: DATA CLEANING")
    print("─"*50)
    df = clean_pipeline()

    if df is None:
        print("❌ Pipeline stopped — data cleaning failed.")
        return

    # STAGE 2: Run EDA
    print("\n\n🔍 STAGE 2: EXPLORATORY DATA ANALYSIS")
    print("─"*50)
    run_full_eda()

    # STAGE 3: Generate all charts
    print("\n\n🎨 STAGE 3: VISUALIZATIONS")
    print("─"*50)
    generate_all_charts()

    # STAGE 4: Business insights
    print("\n\n💡 STAGE 4: BUSINESS INSIGHTS")
    print("─"*50)
    generate_insights(df)

    print("\n\n" + "✅"*28)
    print("   🎉 FULL PIPELINE COMPLETE!")
    print("   Charts saved in: outputs/charts/")
    print("   Cleaned data in: data/amazon_cleaned.csv")
    print("✅"*28 + "\n")


if __name__ == "__main__":
    main()