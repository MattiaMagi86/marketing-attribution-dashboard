# Marketing Attribution & ROI Dashboard

A comprehensive analytics project demonstrating marketing measurement expertise, attribution modeling, and data-driven decision making.

## 🎯 Project Overview

This project analyzes marketing channel performance using multiple attribution models and provides actionable insights for marketing investment optimization. Built to showcase skills in data science, SQL, Python, and business intelligence.

## 📊 Key Features

- **Multi-Touch Attribution Models**: Last-Click, First-Click, and Linear attribution
- **Key Metrics**: CAC (Customer Acquisition Cost), LTV (Lifetime Value), ROAS, Channel ROI
- **SQL-Based Analytics**: Complex queries for metric calculation and data transformation
- **Interactive Dashboard**: Self-serve analytics for stakeholders
- **Business Recommendations**: Data-driven insights for marketing optimization

## 🛠️ Tech Stack

- **Languages**: Python 3.9+, SQL
- **Database**: SQLite / PostgreSQL
- **Python Libraries**:
  - Data: pandas, numpy
  - Analysis: scipy, statsmodels
  - Visualization: plotly, matplotlib, seaborn
  - Database: sqlalchemy, sqlite3
- **BI Tool**: Tableau Public / Google Looker Studio
- **Version Control**: Git

## 📁 Project Structure

```
marketing-attribution-dashboard/
├── data/
│   ├── raw/                    # Original datasets
│   └── processed/              # Cleaned and transformed data
├── sql/
│   ├── schema.sql             # Database schema
│   ├── attribution_queries.sql # Attribution model queries
│   └── metrics_queries.sql    # CAC, LTV, ROI calculations
├── src/
│   ├── data_processing.py     # Data cleaning and preparation
│   ├── attribution_models.py  # Attribution logic
│   ├── metrics.py             # Metric calculations
│   └── visualization.py       # Chart generation
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_attribution_analysis.ipynb
│   └── 03_roi_analysis.ipynb
├── dashboards/
│   └── marketing_dashboard.twb # Tableau workbook
├── output/
│   └── figures/               # Generated charts
├── docs/
│   ├── methodology.md         # Technical approach
│   ├── metric_definitions.md  # Metric glossary
│   └── business_recommendations.md
├── requirements.txt
└── README.md
```

## 🚀 Getting Started

### Prerequisites

- Python 3.9 or higher
- pip package manager
- Tableau Public (optional, for dashboard)

### Installation

1. Clone the repository
```bash
git clone <repository-url>
cd marketing-attribution-dashboard
```

2. Create virtual environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies
```bash
pip install -r requirements.txt
```

4. Run data processing
```bash
python src/data_processing.py
```

5. Execute analysis notebooks
```bash
jupyter notebook notebooks/
```

## 📈 Key Metrics Defined

### Customer Acquisition Cost (CAC)
```
CAC = Total Marketing Spend / Number of New Customers Acquired
```

### Lifetime Value (LTV)
```
LTV = Average Purchase Value × Purchase Frequency × Customer Lifespan
```

### Return on Ad Spend (ROAS)
```
ROAS = Revenue from Ad Campaign / Cost of Ad Campaign
```

### Marketing ROI
```
ROI = (Revenue - Marketing Spend) / Marketing Spend × 100%
```

## 🔍 Attribution Models

### Last-Click Attribution
Credits 100% of the conversion to the last touchpoint before purchase.

### First-Click Attribution
Credits 100% of the conversion to the first touchpoint in the customer journey.

### Linear Attribution
Distributes credit equally across all touchpoints in the customer journey.

## 📊 Dashboard Features

- Channel performance comparison
- Attribution model comparison view
- CAC and LTV trends over time
- ROI by marketing channel
- Customer journey visualization
- Budget allocation recommendations

## 💼 Business Impact

This analysis demonstrates:
1. Which marketing channels drive the highest quality customers
2. Optimal budget allocation across channels
3. Impact of multi-touch vs single-touch attribution on decision-making
4. Trends in customer acquisition efficiency

## 📝 Key Findings

[To be populated after analysis]

## 🎓 Skills Demonstrated

- **Data Analysis**: ETL processes, statistical analysis, causal inference
- **SQL Expertise**: Complex queries, window functions, CTEs
- **Python Programming**: Data manipulation, modeling, automation
- **Business Intelligence**: Dashboard design, data storytelling
- **Marketing Analytics**: Attribution modeling, customer metrics, ROI analysis
- **Communication**: Technical documentation, business recommendations

## 📧 Contact

[Your Name]
[Your Email]
[LinkedIn Profile]
[GitHub Profile]

## 📄 License

This project is for portfolio demonstration purposes.

---

**Note**: This project uses simulated/public datasets and does not contain any proprietary or confidential information.
