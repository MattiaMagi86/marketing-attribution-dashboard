# Quick Start Guide

Get your Marketing Attribution Dashboard up and running in 15 minutes!

## Prerequisites

- Python 3.9 or higher
- pip package manager
- 2GB free disk space
- (Optional) Tableau Public for dashboard visualization

## Step 1: Set Up Environment

```bash
# Navigate to project directory
cd marketing-attribution-dashboard

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Step 2: Generate Sample Data

```bash
# Navigate to src directory
cd src

# Run data generation script
python generate_sample_data.py
```

**Expected output**:
- `data/raw/customers.csv` (5,000 customers)
- `data/raw/orders.csv` (~7,000 orders)
- `data/raw/touchpoints.csv` (~15,000 touchpoints)
- `data/raw/marketing_spend.csv` (~6,000 spend records)

**Time**: ~1-2 minutes

## Step 3: Create Database and Load Data

```bash
# From project root directory
cd ..

# Create SQLite database
sqlite3 data/marketing_attribution.db < sql/schema.sql
```

**Alternative: Use Python to load data**

```python
import sqlite3
import pandas as pd

# Create connection
conn = sqlite3.connect('data/marketing_attribution.db')

# Load CSVs
customers = pd.read_csv('data/raw/customers.csv')
orders = pd.read_csv('data/raw/orders.csv')
touchpoints = pd.read_csv('data/raw/touchpoints.csv')
spend = pd.read_csv('data/raw/marketing_spend.csv')

# Load to database
customers.to_sql('customers', conn, if_exists='replace', index=False)
orders.to_sql('orders', conn, if_exists='replace', index=False)
touchpoints.to_sql('customer_touchpoints', conn, if_exists='replace', index=False)
spend.to_sql('marketing_spend', conn, if_exists='replace', index=False)

conn.close()
print("Database created successfully!")
```

## Step 4: Run Attribution Models

```python
# In Python or Jupyter notebook
import sys
sys.path.append('src')

from attribution_models import AttributionModels
import pandas as pd

# Load data
touchpoints = pd.read_csv('data/raw/touchpoints.csv')
orders = pd.read_csv('data/raw/orders.csv')

# Initialize attribution models
attr = AttributionModels(touchpoints, orders)

# Generate all attributions
all_attributions = attr.generate_all_attributions()

# Save results
all_attributions.to_csv('data/processed/attribution_results.csv', index=False)

print(f"Attribution results saved! {len(all_attributions)} records created.")
```

**Time**: ~2-3 minutes

## Step 5: Explore Data with Jupyter

```bash
# Start Jupyter notebook
jupyter notebook notebooks/01_data_exploration.ipynb
```

Run all cells to:
- Explore customer data
- Analyze customer journeys
- Calculate preliminary metrics
- Generate visualizations

**Time**: ~5 minutes

## Step 6: View Results

### Option A: Jupyter Notebook
Open and run the notebooks in order:
1. `01_data_exploration.ipynb` - Data overview and EDA
2. `02_attribution_analysis.ipynb` - Attribution model comparison
3. `03_roi_analysis.ipynb` - ROI and business recommendations

### Option B: SQL Queries
Run queries directly against the database:

```bash
sqlite3 data/marketing_attribution.db

# Example query: CAC by channel
SELECT
    acquisition_channel,
    COUNT(*) as customers,
    AVG(customer_lifetime_value) as avg_ltv
FROM customers
GROUP BY acquisition_channel
ORDER BY avg_ltv DESC;
```

### Option C: Python Scripts

```python
import pandas as pd
import sqlite3

conn = sqlite3.connect('data/marketing_attribution.db')

# Load pre-built views
cac_by_channel = pd.read_sql_query(
    "SELECT * FROM v_cac_by_channel ORDER BY cac ASC",
    conn
)

marketing_roi = pd.read_sql_query(
    "SELECT * FROM v_marketing_roi WHERE attribution_model = 'linear'",
    conn
)

print("CAC by Channel:")
print(cac_by_channel)

print("\nMarketing ROI:")
print(marketing_roi)
```

## Step 7: Create Dashboard (Optional)

### Tableau Public
1. Open Tableau Public
2. Connect to `data/marketing_attribution.db` (or use CSV exports)
3. Import dashboard template from `dashboards/` (if available)
4. Customize and publish

### Google Looker Studio
1. Export key datasets to Google Sheets:
   - Channel performance
   - Attribution comparison
   - Monthly trends
2. Create Looker Studio report
3. Add charts: KPIs, time series, channel comparison

### Plotly Dashboard
Run the included Python dashboard:

```python
# Coming soon
python src/dashboard_app.py
# Opens interactive dashboard at http://localhost:8050
```

## Common Commands

### Regenerate Data
```bash
cd src
python generate_sample_data.py
```

### Run All Attribution Models
```python
python src/run_attribution.py
```

### Export Results to Excel
```python
import pandas as pd

# Load attribution results
attr_df = pd.read_csv('data/processed/attribution_results.csv')

# Export summary by model
with pd.ExcelWriter('output/attribution_summary.xlsx') as writer:
    for model in attr_df['attribution_model'].unique():
        model_data = attr_df[attr_df['attribution_model'] == model]
        summary = model_data.groupby('channel_name')['revenue_credit'].sum()
        summary.to_excel(writer, sheet_name=model)
```

### Run SQL Queries from File
```bash
sqlite3 data/marketing_attribution.db < sql/metrics_queries.sql > output/metrics_results.txt
```

## Troubleshooting

### Issue: "No module named 'pandas'"
**Solution**: Ensure virtual environment is activated and dependencies installed:
```bash
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### Issue: "No such table: customers"
**Solution**: Database not created. Run schema creation:
```bash
sqlite3 data/marketing_attribution.db < sql/schema.sql
```

### Issue: "FileNotFoundError: customers.csv"
**Solution**: Generate sample data first:
```bash
cd src
python generate_sample_data.py
```

### Issue: Jupyter kernel not found
**Solution**: Install ipykernel in your virtual environment:
```bash
pip install ipykernel
python -m ipykernel install --user --name=venv
```

## Next Steps

1. ✅ Generate data
2. ✅ Run attribution models
3. ✅ Explore results in notebooks
4. 📊 Create dashboard visualizations
5. 📝 Write business recommendations
6. 🚀 Present insights

## Quick Wins

### 1. Identify Best Performing Channel
```python
import pandas as pd

attr = pd.read_csv('data/processed/attribution_results.csv')
linear = attr[attr['attribution_model'] == 'linear']
best_channel = linear.groupby('channel_name')['revenue_credit'].sum().idxmax()
print(f"Top channel: {best_channel}")
```

### 2. Calculate Overall ROI
```python
import pandas as pd

customers = pd.read_csv('data/raw/customers.csv')
spend = pd.read_csv('data/raw/marketing_spend.csv')

total_revenue = customers['total_revenue'].sum()
total_spend = spend['spend_amount'].sum()
roi = (total_revenue - total_spend) / total_spend * 100

print(f"Overall Marketing ROI: {roi:.1f}%")
```

### 3. Find Most Efficient Channel (LTV:CAC)
```python
import pandas as pd
import sqlite3

conn = sqlite3.connect('data/marketing_attribution.db')

ltv_cac = pd.read_sql_query("""
    SELECT
        channel_name,
        avg_ltv,
        cac,
        ltv_cac_ratio
    FROM v_cac_by_channel
    ORDER BY ltv_cac_ratio DESC
    LIMIT 1
""", conn)

print(f"Most efficient channel:")
print(ltv_cac.to_string(index=False))
```

## Resources

- 📚 [Methodology Documentation](docs/methodology.md)
- 📊 [Metric Definitions](docs/metric_definitions.md)
- 💡 [Business Recommendations](docs/business_recommendations.md)
- 🐛 [Report Issues](https://github.com/yourusername/marketing-attribution-dashboard/issues)

## Getting Help

If you encounter issues:
1. Check the troubleshooting section above
2. Review the methodology documentation
3. Examine sample data format in `data/raw/`
4. Open an issue on GitHub (if applicable)

---

**Estimated Total Time**: 15-20 minutes for full setup
**Skill Level**: Intermediate Python & SQL

Happy analyzing! 🚀
