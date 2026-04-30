 # ============================================================
# FILE: src/business_insights.py
# PURPOSE: Generate business insights from the analysis
# This is the MOST important file for a resume project
# Business insights = what the data MEANS for the company
# ============================================================

import pandas as pd
import os, sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.data_loader import load_cleaned_data


def generate_insights(df):
    """
    Analyze data and print real business insights.
    These are the kind of insights you would present to a manager.
    """

    print("\n" + "="*60)
    print("      💡 BUSINESS INSIGHTS REPORT — AMAZON SALES")
    print("="*60)

    # ── INSIGHT 1: Overall Business Health ─────────────────
    print("\n📌 INSIGHT 1: OVERALL BUSINESS HEALTH")
    print("─"*50)

    total_rev    = df['Amount'].sum()
    total_orders = df['Order ID'].nunique()
    avg_val      = total_rev / total_orders

    print(f"  ✅ Business generated ₹{total_rev:,.0f} in total revenue")
    print(f"  ✅ Processed {total_orders:,} unique orders")
    print(f"  ✅ Average order value: ₹{avg_val:,.2f}")

    if avg_val > 500:
        print("  💡 RECOMMENDATION: High AOV indicates premium customer base.")
        print("     Focus on upselling and loyalty programs.")
    else:
        print("  💡 RECOMMENDATION: AOV is low. Bundle products to increase it.")

    # ── INSIGHT 2: Best & Worst Months ─────────────────────
    print("\n📌 INSIGHT 2: SEASONAL TRENDS")
    print("─"*50)

    monthly = df.groupby(['Month', 'Month_Name'])['Amount'].sum().reset_index()
    monthly.columns = ['Month_Num', 'Month_Name', 'Revenue']
    monthly = monthly.sort_values('Month_Num')

    best  = monthly.loc[monthly['Revenue'].idxmax()]
    worst = monthly.loc[monthly['Revenue'].idxmin()]

    print(f"  🏆 Best Month  : {best['Month_Name']}  → ₹{best['Revenue']:,.0f}")
    print(f"  📉 Worst Month : {worst['Month_Name']} → ₹{worst['Revenue']:,.0f}")
    print(f"  💡 RECOMMENDATION: Run promotions in {worst['Month_Name']} to")
    print(f"     boost slow-season sales by 15-20%.")

    # ── INSIGHT 3: Top Category Opportunity ────────────────
    if 'Category' in df.columns:
        print("\n📌 INSIGHT 3: PRODUCT CATEGORY PERFORMANCE")
        print("─"*50)

        cat = df.groupby('Category')['Amount'].sum().sort_values(ascending=False)
        top_cat    = cat.index[0]
        top_rev    = cat.iloc[0]
        bottom_cat = cat.index[-1]
        bottom_rev = cat.iloc[-1]

        print(f"  🏆 Top Category    : {top_cat} → ₹{top_rev:,.0f}")
        print(f"  📉 Bottom Category : {bottom_cat} → ₹{bottom_rev:,.0f}")
        print(f"  💡 RECOMMENDATION: Invest more ad spend on '{top_cat}'.")
        print(f"     Consider discontinuing or rebranding '{bottom_cat}'.")

    # ── INSIGHT 4: Geographic Opportunity ──────────────────
    if 'ship-state' in df.columns:
        print("\n📌 INSIGHT 4: GEOGRAPHIC MARKET ANALYSIS")
        print("─"*50)

        state = (df[df['ship-state'] != 'Unknown']
                 .groupby('ship-state')['Amount']
                 .sum()
                 .sort_values(ascending=False))

        top3    = state.head(3)
        bottom3 = state.tail(3)

        print("  🏆 TOP 3 STATES (Strongest Markets):")
        for s, rev in top3.items():
            share = rev / state.sum() * 100
            print(f"     {s:<20} ₹{rev:>12,.0f}  ({share:.1f}%)")

        print("\n  📉 BOTTOM 3 STATES (Weak Markets):")
        for s, rev in bottom3.items():
            share = rev / state.sum() * 100
            print(f"     {s:<20} ₹{rev:>12,.0f}  ({share:.1f}%)")

        top_state = state.index[0]
        print(f"\n  💡 RECOMMENDATION: Concentrate warehouse and delivery")
        print(f"     infrastructure in top states. Launch targeted campaigns")
        print(f"     in weak states to expand market reach.")

    # ── INSIGHT 5: Fulfillment Performance ─────────────────
    if 'Fulfilment' in df.columns:
        print("\n📌 INSIGHT 5: FULFILLMENT STRATEGY INSIGHT")
        print("─"*50)

        fulfil = df.groupby('Fulfilment')['Amount'].sum()

        for f_type, rev in fulfil.items():
            share = rev / fulfil.sum() * 100
            print(f"  {f_type:<20} ₹{rev:>12,.0f}  ({share:.1f}%)")

        top_fulfil = fulfil.idxmax()
        print(f"\n  💡 RECOMMENDATION: '{top_fulfil}' fulfillment dominates.")
        print(f"     Negotiate better rates with this channel for cost savings.")

    # ── INSIGHT 6: Order Cancellation Risk ─────────────────
    if 'Status' in df.columns:
        print("\n📌 INSIGHT 6: ORDER CANCELLATION RISK")
        print("─"*50)

        status = df['Status'].value_counts()
        total  = status.sum()

        cancelled = 0
        for s in status.index:
            if 'cancel' in s.lower():
                cancelled += status[s]

        cancel_rate = cancelled / total * 100

        print(f"  Total Orders     : {total:,}")
        print(f"  Cancelled Orders : {cancelled:,}")
        print(f"  Cancellation Rate: {cancel_rate:.2f}%")

        if cancel_rate > 10:
            print(f"  ⚠️  HIGH CANCELLATION RATE!")
            print(f"  💡 RECOMMENDATION: Investigate cancellation reasons.")
            print(f"     Implement SMS order confirmations and faster dispatch")
            print(f"     to reduce cancellations by 30%.")
        else:
            print(f"  ✅ Cancellation rate is within acceptable limits (<10%)")

    # ── INSIGHT 7: Best Day to Market ──────────────────────
    if 'Day_of_Week' in df.columns:
        print("\n📌 INSIGHT 7: BEST DAY FOR MARKETING CAMPAIGNS")
        print("─"*50)

        day_rev = df.groupby('Day_of_Week')['Amount'].sum().sort_values(ascending=False)

        best_day  = day_rev.index[0]
        worst_day = day_rev.index[-1]

        print(f"  🏆 Highest Revenue Day : {best_day}  → ₹{day_rev.iloc[0]:,.0f}")
        print(f"  📉 Lowest Revenue Day  : {worst_day} → ₹{day_rev.iloc[-1]:,.0f}")
        print(f"  💡 RECOMMENDATION: Schedule email/SMS marketing campaigns")
        print(f"     on {best_day}s for maximum conversions.")
        print(f"     Use {worst_day}s for flash sales to boost weak-day traffic.")

    # ── EXECUTIVE SUMMARY ──────────────────────────────────
    print("\n" + "="*60)
    print("      📊 EXECUTIVE SUMMARY")
    print("="*60)
    print(f"""
  This Amazon Sales analysis reveals key opportunities:

  1. 📈 Revenue peaks in specific months — plan inventory
     and marketing budgets accordingly.

  2. 🗺️  Top 3 states drive the majority of revenue —
     prioritize logistics and ads in these regions.

  3. 📦 Product category performance is unequal —
     double down on top categories, review weak ones.

  4. 🚚 Fulfillment strategy directly impacts revenue —
     optimize based on dominant channel.

  5. ⚠️  Monitor cancellation rates closely —
     every cancelled order is lost revenue.

  6. 📅 Marketing on peak days maximizes ROI —
     align campaigns with data-driven timing.
    """)
    print("="*60)


if __name__ == "__main__":
    df = load_cleaned_data()
    if df is not None:
        generate_insights(df)
