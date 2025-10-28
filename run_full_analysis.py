"""
Complete Marketing Attribution Analysis Pipeline

This script runs the entire attribution analysis from data generation to insights.
Run this after setting up your environment to get end-to-end results.

Usage:
    python run_full_analysis.py
"""

import os
import sys
import pandas as pd
import sqlite3
from datetime import datetime

# Add src to path
sys.path.append('src')

print("=" * 80)
print("MARKETING ATTRIBUTION DASHBOARD - FULL ANALYSIS")
print("=" * 80)
print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

# ============================================================================
# STEP 1: Generate Sample Data
# ============================================================================
print("STEP 1: Generating Sample Data")
print("-" * 80)

from generate_sample_data import MarketingDataGenerator

generator = MarketingDataGenerator(
    start_date='2023-01-01',
    end_date='2024-12-31',
    num_customers=5000
)

data = generator.generate_all_data()

# Save to CSV
os.makedirs('data/raw', exist_ok=True)
for name, df in data.items():
    filepath = f"data/raw/{name}.csv"
    df.to_csv(filepath, index=False)
    print(f"✓ Saved {name}: {len(df):,} rows")

print(f"\n✓ Sample data generated successfully!\n")

# ============================================================================
# STEP 2: Create Database and Load Data
# ============================================================================
print("STEP 2: Creating Database and Loading Data")
print("-" * 80)

# Create database directory
os.makedirs('data', exist_ok=True)

# Create connection
conn = sqlite3.connect('data/marketing_attribution.db')

# Load data into database
data['customers'].to_sql('customers', conn, if_exists='replace', index=False)
data['orders'].to_sql('orders', conn, if_exists='replace', index=False)
data['touchpoints'].to_sql('customer_touchpoints', conn, if_exists='replace', index=False)
data['marketing_spend'].to_sql('marketing_spend', conn, if_exists='replace', index=False)

print("✓ Database created and data loaded successfully!\n")

# ============================================================================
# STEP 3: Run Attribution Models
# ============================================================================
print("STEP 3: Running Attribution Models")
print("-" * 80)

from attribution_models import AttributionModels, calculate_channel_metrics

# Initialize attribution models
attr_models = AttributionModels(
    touchpoints_df=data['touchpoints'],
    orders_df=data['orders']
)

# Generate all attributions
print("Calculating all attribution models...")
all_attributions = attr_models.generate_all_attributions()

# Save attribution results
os.makedirs('data/processed', exist_ok=True)
all_attributions.to_csv('data/processed/attribution_results.csv', index=False)
all_attributions.to_sql('attribution_results', conn, if_exists='replace', index=False)

print(f"✓ Attribution calculated: {len(all_attributions):,} records\n")

# ============================================================================
# STEP 4: Calculate Key Metrics
# ============================================================================
print("STEP 4: Calculating Key Metrics")
print("-" * 80)

# Calculate metrics for linear attribution
linear_metrics = calculate_channel_metrics(
    attribution_df=all_attributions,
    spend_df=data['marketing_spend'],
    attribution_model='linear'
)

# Save metrics
linear_metrics.to_csv('data/processed/channel_metrics_linear.csv', index=False)
print("✓ Linear attribution metrics calculated")

# Calculate for other models
for model in ['last_click', 'first_click', 'time_decay']:
    metrics = calculate_channel_metrics(all_attributions, data['marketing_spend'], model)
    metrics.to_csv(f'data/processed/channel_metrics_{model}.csv', index=False)
    print(f"✓ {model.replace('_', ' ').title()} attribution metrics calculated")

print()

# ============================================================================
# STEP 5: Generate Summary Report
# ============================================================================
print("STEP 5: Generating Summary Report")
print("-" * 80)

# Overall metrics
total_customers = len(data['customers'])
total_revenue = data['customers']['total_revenue'].sum()
total_spend = data['marketing_spend']['spend_amount'].sum()
avg_ltv = data['customers']['customer_lifetime_value'].mean()
overall_cac = total_spend / total_customers
ltv_cac_ratio = avg_ltv / overall_cac
overall_roas = total_revenue / total_spend
overall_roi = (total_revenue - total_spend) / total_spend * 100

print("\n" + "=" * 80)
print("SUMMARY REPORT")
print("=" * 80)

print("\n📊 OVERALL METRICS")
print(f"   Total Customers: {total_customers:,}")
print(f"   Total Revenue: ${total_revenue:,.2f}")
print(f"   Total Marketing Spend: ${total_spend:,.2f}")
print(f"   Average LTV: ${avg_ltv:.2f}")
print(f"   Overall CAC: ${overall_cac:.2f}")
print(f"   LTV:CAC Ratio: {ltv_cac_ratio:.2f}:1")
print(f"   Overall ROAS: {overall_roas:.2f}x")
print(f"   Overall ROI: {overall_roi:.1f}%")

print("\n📈 TOP PERFORMING CHANNELS (Linear Attribution)")
top_channels = linear_metrics.nlargest(3, 'roi_percent')[
    ['channel_name', 'attributed_revenue', 'spend_amount', 'roas', 'roi_percent', 'cac']
]
print(top_channels.to_string(index=False))

print("\n🎯 CHANNEL EFFICIENCY (by LTV:CAC - if we can calculate)")
# For simplicity, showing CAC by channel
channel_cac = data['customers'].groupby('acquisition_channel').agg({
    'customer_id': 'count',
    'customer_lifetime_value': 'mean'
}).rename(columns={'customer_id': 'customers', 'customer_lifetime_value': 'avg_ltv'})

channel_spend_summary = data['marketing_spend'].groupby('channel_name')['spend_amount'].sum()
channel_cac = channel_cac.join(channel_spend_summary, how='left').fillna(0)
channel_cac['cac'] = channel_cac['spend_amount'] / channel_cac['customers']
channel_cac['ltv_cac_ratio'] = channel_cac['avg_ltv'] / channel_cac['cac']

print(channel_cac.nlargest(5, 'ltv_cac_ratio')[['customers', 'cac', 'avg_ltv', 'ltv_cac_ratio']].to_string())

print("\n🔍 ATTRIBUTION MODEL COMPARISON")
model_comparison = attr_models.compare_models(all_attributions)
print("\nRevenue Attribution by Model (Top 5 Channels):")
comparison_cols = [col for col in model_comparison.columns
                  if col not in ['model_variance', 'coefficient_of_variation', 'total_revenue']]
print(model_comparison.head(5)[comparison_cols].to_string())

print("\n📊 CUSTOMER JOURNEY INSIGHTS")
touchpoints_per_customer = data['touchpoints'].groupby('customer_id').size()
journey_lengths = data['touchpoints'].groupby('customer_id').agg({
    'touchpoint_date': lambda x: (x.max() - x.min()).days
})

print(f"   Average Touchpoints per Customer: {touchpoints_per_customer.mean():.2f}")
print(f"   Median Touchpoints: {touchpoints_per_customer.median():.0f}")
print(f"   Average Journey Length: {journey_lengths['touchpoint_date'].mean():.1f} days")
print(f"   Multi-Touch Customers: {(touchpoints_per_customer > 1).sum() / len(touchpoints_per_customer) * 100:.1f}%")

# ============================================================================
# STEP 6: Export Results
# ============================================================================
print("\n" + "=" * 80)
print("STEP 6: Exporting Results")
print("-" * 80)

os.makedirs('output', exist_ok=True)

# Export to Excel
with pd.ExcelWriter('output/attribution_analysis_results.xlsx', engine='openpyxl') as writer:
    # Summary sheet
    summary_data = {
        'Metric': [
            'Total Customers',
            'Total Revenue',
            'Total Marketing Spend',
            'Average LTV',
            'Overall CAC',
            'LTV:CAC Ratio',
            'Overall ROAS',
            'Overall ROI (%)'
        ],
        'Value': [
            f"{total_customers:,}",
            f"${total_revenue:,.2f}",
            f"${total_spend:,.2f}",
            f"${avg_ltv:.2f}",
            f"${overall_cac:.2f}",
            f"{ltv_cac_ratio:.2f}:1",
            f"{overall_roas:.2f}x",
            f"{overall_roi:.1f}%"
        ]
    }
    pd.DataFrame(summary_data).to_excel(writer, sheet_name='Summary', index=False)

    # Channel metrics by model
    linear_metrics.to_excel(writer, sheet_name='Linear Attribution', index=False)

    for model in ['last_click', 'first_click', 'time_decay']:
        metrics = pd.read_csv(f'data/processed/channel_metrics_{model}.csv')
        metrics.to_excel(writer, sheet_name=f"{model.replace('_', ' ').title()}", index=False)

    # Model comparison
    model_comparison.to_excel(writer, sheet_name='Model Comparison')

    # Top channels
    top_channels.to_excel(writer, sheet_name='Top Channels', index=False)

print("✓ Results exported to: output/attribution_analysis_results.xlsx")

# Close database connection
conn.close()

# ============================================================================
# FINAL OUTPUT
# ============================================================================
print("\n" + "=" * 80)
print("✅ ANALYSIS COMPLETE!")
print("=" * 80)
print("\n📁 Generated Files:")
print("   data/raw/ - Sample datasets (CSV)")
print("   data/processed/ - Attribution results (CSV)")
print("   data/marketing_attribution.db - SQLite database")
print("   output/attribution_analysis_results.xlsx - Excel summary")

print("\n📊 Next Steps:")
print("   1. Open Jupyter notebooks in notebooks/ directory")
print("   2. Review output/attribution_analysis_results.xlsx")
print("   3. Query database: sqlite3 data/marketing_attribution.db")
print("   4. Create dashboard using Tableau/Looker Studio")
print("   5. Review docs/business_recommendations.md for insights")

print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("=" * 80)
