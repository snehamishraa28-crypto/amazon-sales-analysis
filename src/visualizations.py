 # ============================================================
# FILE: src/visualizations.py
# PURPOSE: Create all charts and save them to outputs/charts/
# Every function creates ONE chart and saves it as a PNG file
# ============================================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import os
import sys
import warnings

warnings.filterwarnings('ignore')

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.data_loader import load_cleaned_data

# ─── GLOBAL CHART STYLE ────────────────────────────────────
sns.set_theme(style='whitegrid', palette='muted')
plt.rcParams.update({
    'figure.figsize' : (14, 6),
    'font.size'      : 12,
    'axes.titlesize' : 15,
    'axes.titleweight': 'bold',
})

# Where all charts will be saved
def get_output_path():
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_dir   = os.path.join(project_root, 'outputs', 'charts')
    os.makedirs(output_dir, exist_ok=True)  # Create folder if it doesn't exist
    return output_dir


def save_chart(filename):
    """Save current chart to outputs/charts/ folder."""
    path = os.path.join(get_output_path(), filename)
    plt.savefig(path, dpi=150, bbox_inches='tight')
    print(f"   💾 Saved: outputs/charts/{filename}")
    plt.show()
    plt.close()


# ─────────────────────────────────────────────────────────────
# CHART 1: Monthly Revenue Trend (Line Chart)
# ─────────────────────────────────────────────────────────────
def chart_monthly_revenue(df):
    """Line chart showing revenue trend month by month."""

    print("\n📊 Creating Chart 1: Monthly Revenue Trend...")

    monthly = df.groupby(['Year', 'Month', 'Month_Name'])['Amount'].sum().reset_index()
    monthly = monthly.sort_values(['Year', 'Month'])
    monthly['Period'] = monthly['Month_Name'] + ' ' + monthly['Year'].astype(str)

    fig, ax = plt.subplots(figsize=(14, 6))

    ax.plot(monthly['Period'], monthly['Amount'],
            marker='o', linewidth=2.5, color='#2196F3',
            markersize=8, markerfacecolor='white', markeredgewidth=2)

    ax.fill_between(range(len(monthly)), monthly['Amount'],
                    alpha=0.1, color='#2196F3')

    ax.set_title('📈 Monthly Revenue Trend — Amazon Sales', pad=15)
    ax.set_xlabel('Month')
    ax.set_ylabel('Revenue (₹)')
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(
        lambda x, _: f'₹{x/1e5:.1f}L'
    ))
    plt.xticks(range(len(monthly)), monthly['Period'], rotation=45, ha='right')
    plt.tight_layout()
    save_chart('01_monthly_revenue_trend.png')


# ─────────────────────────────────────────────────────────────
# CHART 2: Top 10 States by Revenue (Horizontal Bar)
# ─────────────────────────────────────────────────────────────
def chart_top_states(df):
    """Horizontal bar chart of top 10 states by revenue."""

    print("\n📊 Creating Chart 2: Top 10 States by Revenue...")

    if 'ship-state' not in df.columns:
        print("   ⚠️  'ship-state' column not found — skipping")
        return

    state_rev = (df[df['ship-state'] != 'Unknown']
                 .groupby('ship-state')['Amount']
                 .sum()
                 .sort_values(ascending=True)
                 .tail(10))

    fig, ax = plt.subplots(figsize=(12, 7))
    colors = sns.color_palette('Blues_d', len(state_rev))

    bars = ax.barh(state_rev.index, state_rev.values, color=colors)

    # Add value labels on bars
    for bar in bars:
        width = bar.get_width()
        ax.text(width * 1.01, bar.get_y() + bar.get_height() / 2,
                f'₹{width/1e5:.1f}L',
                va='center', fontsize=10)

    ax.set_title('🗺️  Top 10 States by Revenue', pad=15)
    ax.set_xlabel('Total Revenue (₹)')
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(
        lambda x, _: f'₹{x/1e5:.0f}L'
    ))
    plt.tight_layout()
    save_chart('02_top10_states_revenue.png')


# ─────────────────────────────────────────────────────────────
# CHART 3: Sales by Category (Bar Chart)
# ─────────────────────────────────────────────────────────────
def chart_category_sales(df):
    """Bar chart of revenue by product category."""

    print("\n📊 Creating Chart 3: Sales by Category...")

    if 'Category' not in df.columns:
        print("   ⚠️  'Category' column not found — skipping")
        return

    cat_rev = (df.groupby('Category')['Amount']
               .sum()
               .sort_values(ascending=False))

    fig, ax = plt.subplots(figsize=(13, 6))
    colors  = sns.color_palette('Set2', len(cat_rev))

    bars = ax.bar(cat_rev.index, cat_rev.values, color=colors, edgecolor='white')

    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, height * 1.01,
                f'₹{height/1e5:.1f}L',
                ha='center', va='bottom', fontsize=10, fontweight='bold')

    ax.set_title('📦 Revenue by Product Category', pad=15)
    ax.set_xlabel('Category')
    ax.set_ylabel('Total Revenue (₹)')
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(
        lambda x, _: f'₹{x/1e5:.0f}L'
    ))
    plt.xticks(rotation=30, ha='right')
    plt.tight_layout()
    save_chart('03_category_sales.png')


# ─────────────────────────────────────────────────────────────
# CHART 4: Order Status Distribution (Pie Chart)
# ─────────────────────────────────────────────────────────────
def chart_order_status(df):
    """Pie chart showing distribution of order statuses."""

    print("\n📊 Creating Chart 4: Order Status Distribution...")

    if 'Status' not in df.columns:
        print("   ⚠️  'Status' column not found — skipping")
        return

    status_counts = df['Status'].value_counts()

    fig, ax = plt.subplots(figsize=(9, 7))
    colors  = sns.color_palette('pastel', len(status_counts))

    wedges, texts, autotexts = ax.pie(
        status_counts.values,
        labels=status_counts.index,
        autopct='%1.1f%%',
        colors=colors,
        startangle=140,
        pctdistance=0.82
    )

    for text in autotexts:
        text.set_fontsize(10)
        text.set_fontweight('bold')

    ax.set_title('📬 Order Status Distribution', pad=20, fontsize=15,
                 fontweight='bold')
    plt.tight_layout()
    save_chart('04_order_status_pie.png')


# ─────────────────────────────────────────────────────────────
# CHART 5: Size-wise Sales (Bar Chart)
# ─────────────────────────────────────────────────────────────
def chart_size_sales(df):
    """Bar chart showing which product sizes sell the most."""

    print("\n📊 Creating Chart 5: Sales by Product Size...")

    if 'Size' not in df.columns:
        print("   ⚠️  'Size' column not found — skipping")
        return

    size_order = ['XS', 'S', 'M', 'L', 'XL', 'XXL', '3XL', '4XL', '5XL', '6XL']
    size_counts = df['Size'].value_counts()
    size_counts = size_counts.reindex(
        [s for s in size_order if s in size_counts.index]
    )

    fig, ax = plt.subplots(figsize=(12, 6))
    colors = sns.color_palette('coolwarm', len(size_counts))

    bars = ax.bar(size_counts.index, size_counts.values,
                  color=colors, edgecolor='white', linewidth=0.8)

    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, height + 50,
                f'{height:,}', ha='center', fontsize=10)

    ax.set_title('👕 Orders by Product Size', pad=15)
    ax.set_xlabel('Size')
    ax.set_ylabel('Number of Orders')
    plt.tight_layout()
    save_chart('05_size_sales.png')


# ─────────────────────────────────────────────────────────────
# CHART 6: Fulfillment Type Comparison (Bar)
# ─────────────────────────────────────────────────────────────
def chart_fulfillment(df):
    """Compare Amazon vs Merchant fulfillment revenue."""

    print("\n📊 Creating Chart 6: Fulfillment Type Comparison...")

    if 'Fulfilment' not in df.columns:
        print("   ⚠️  'Fulfilment' column not found — skipping")
        return

    fulfil = df.groupby('Fulfilment')['Amount'].sum().sort_values(ascending=False)

    fig, ax = plt.subplots(figsize=(8, 6))
    colors  = ['#4CAF50', '#2196F3']

    bars = ax.bar(fulfil.index, fulfil.values, color=colors,
                  width=0.5, edgecolor='white')

    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, height * 1.01,
                f'₹{height/1e5:.1f}L\n({height/fulfil.sum()*100:.1f}%)',
                ha='center', fontsize=11, fontweight='bold')

    ax.set_title('🚚 Revenue by Fulfillment Type', pad=15)
    ax.set_xlabel('Fulfillment Type')
    ax.set_ylabel('Total Revenue (₹)')
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(
        lambda x, _: f'₹{x/1e5:.0f}L'
    ))
    plt.tight_layout()
    save_chart('06_fulfillment_comparison.png')


# ─────────────────────────────────────────────────────────────
# CHART 7: Revenue by Day of Week (Bar)
# ─────────────────────────────────────────────────────────────
def chart_day_of_week(df):
    """Which day of the week has most orders?"""

    print("\n📊 Creating Chart 7: Revenue by Day of Week...")

    if 'Day_of_Week' not in df.columns:
        print("   ⚠️  'Day_of_Week' column not found — skipping")
        return

    day_order = ['Monday', 'Tuesday', 'Wednesday',
                 'Thursday', 'Friday', 'Saturday', 'Sunday']

    day_rev = df.groupby('Day_of_Week')['Amount'].sum()
    day_rev = day_rev.reindex([d for d in day_order if d in day_rev.index])

    fig, ax = plt.subplots(figsize=(12, 6))
    colors = sns.color_palette('YlOrRd', len(day_rev))

    bars = ax.bar(day_rev.index, day_rev.values, color=colors, edgecolor='white')

    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, height + 1000,
                f'₹{height/1e5:.1f}L', ha='center', fontsize=9)

    ax.set_title('📅 Revenue by Day of Week', pad=15)
    ax.set_xlabel('Day')
    ax.set_ylabel('Total Revenue (₹)')
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(
        lambda x, _: f'₹{x/1e5:.0f}L'
    ))
    plt.tight_layout()
    save_chart('07_revenue_by_day.png')


# ─────────────────────────────────────────────────────────────
# CHART 8: Revenue Distribution — Histogram
# ─────────────────────────────────────────────────────────────
def chart_revenue_distribution(df):
    """Histogram showing how order amounts are distributed."""

    print("\n📊 Creating Chart 8: Revenue Distribution...")

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    # Left: Full distribution
    axes[0].hist(df['Amount'], bins=50, color='#2196F3',
                 edgecolor='white', alpha=0.8)
    axes[0].set_title('Order Amount Distribution (Full Range)')
    axes[0].set_xlabel('Amount (₹)')
    axes[0].set_ylabel('Number of Orders')

    # Right: Zoomed in (remove top 1% outliers for better view)
    q99 = df['Amount'].quantile(0.99)
    filtered = df[df['Amount'] <= q99]
    axes[1].hist(filtered['Amount'], bins=50, color='#4CAF50',
                 edgecolor='white', alpha=0.8)
    axes[1].set_title(f'Order Amount Distribution (Up to ₹{q99:,.0f})')
    axes[1].set_xlabel('Amount (₹)')
    axes[1].set_ylabel('Number of Orders')

    plt.suptitle('💰 Revenue Distribution Analysis', fontsize=15,
                 fontweight='bold', y=1.02)
    plt.tight_layout()
    save_chart('08_revenue_distribution.png')


# ─────────────────────────────────────────────────────────────
# CHART 9: Quarterly Revenue Comparison
# ─────────────────────────────────────────────────────────────
def chart_quarterly_revenue(df):
    """Compare revenue across quarters."""

    print("\n📊 Creating Chart 9: Quarterly Revenue...")

    if 'Quarter_Label' not in df.columns:
        print("   ⚠️  'Quarter_Label' column not found — skipping")
        return

    q_rev = df.groupby('Quarter_Label')['Amount'].sum().sort_index()

    fig, ax = plt.subplots(figsize=(9, 6))
    colors  = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4']

    bars = ax.bar(q_rev.index, q_rev.values,
                  color=colors[:len(q_rev)], edgecolor='white', width=0.5)

    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, height * 1.01,
                f'₹{height/1e5:.1f}L', ha='center', fontsize=12,
                fontweight='bold')

    ax.set_title('📊 Quarterly Revenue Comparison', pad=15)
    ax.set_xlabel('Quarter')
    ax.set_ylabel('Total Revenue (₹)')
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(
        lambda x, _: f'₹{x/1e5:.0f}L'
    ))
    plt.tight_layout()
    save_chart('09_quarterly_revenue.png')


# ─────────────────────────────────────────────────────────────
# CHART 10: Revenue Heatmap — Month vs Day of Week
# ─────────────────────────────────────────────────────────────
def chart_heatmap(df):
    """Heatmap: which month+day combination earns most?"""

    print("\n📊 Creating Chart 10: Revenue Heatmap...")

    if 'Month_Name' not in df.columns or 'Day_of_Week' not in df.columns:
        print("   ⚠️  Required columns not found — skipping")
        return

    day_order   = ['Monday', 'Tuesday', 'Wednesday',
                   'Thursday', 'Friday', 'Saturday', 'Sunday']
    month_order = ['January', 'February', 'March', 'April',
                   'May', 'June', 'July', 'August',
                   'September', 'October', 'November', 'December']

    pivot = df.pivot_table(
        values='Amount',
        index='Month_Name',
        columns='Day_of_Week',
        aggfunc='sum'
    )

    # Reorder rows and columns
    pivot = pivot.reindex(
        [m for m in month_order if m in pivot.index]
    )
    pivot = pivot.reindex(
        columns=[d for d in day_order if d in pivot.columns]
    )

    fig, ax = plt.subplots(figsize=(14, 8))
    sns.heatmap(pivot / 1e5,       # Divide by 1 lakh for cleaner numbers
                annot=True,
                fmt='.1f',
                cmap='YlOrRd',
                linewidths=0.5,
                ax=ax,
                cbar_kws={'label': 'Revenue (₹ Lakhs)'})

    ax.set_title('🔥 Revenue Heatmap — Month vs Day of Week (₹ Lakhs)',
                 pad=15, fontsize=14, fontweight='bold')
    ax.set_xlabel('Day of Week')
    ax.set_ylabel('Month')
    plt.tight_layout()
    save_chart('10_revenue_heatmap.png')


# ─────────────────────────────────────────────────────────────
# MASTER FUNCTION: Run ALL charts at once
# ─────────────────────────────────────────────────────────────
def generate_all_charts():
    """Generate and save all 10 charts."""

    print("="*55)
    print("    🎨 GENERATING ALL VISUALIZATIONS")
    print("="*55)

    df = load_cleaned_data()
    if df is None:
        print("❌ Cannot generate charts. Load cleaned data first.")
        return

    chart_monthly_revenue(df)
    chart_top_states(df)
    chart_category_sales(df)
    chart_order_status(df)
    chart_size_sales(df)
    chart_fulfillment(df)
    chart_day_of_week(df)
    chart_revenue_distribution(df)
    chart_quarterly_revenue(df)
    chart_heatmap(df)

    print("\n" + "="*55)
    print("  ✅ ALL 10 CHARTS SAVED to outputs/charts/")
    print("="*55)


if __name__ == "__main__":
    generate_all_charts()