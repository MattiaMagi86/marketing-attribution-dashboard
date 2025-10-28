# Marketing Attribution Methodology

## Overview

This document outlines the technical methodology used in the Marketing Attribution & ROI Dashboard project. It covers data generation, attribution modeling approaches, metric calculations, and analytical frameworks.

---

## 1. Data Architecture

### 1.1 Data Model

The project uses a relational data model with four core tables:

```
customers
├── customer_id (PK)
├── first_purchase_date
├── total_orders
├── total_revenue
├── customer_lifetime_value
└── acquisition_channel

orders
├── order_id (PK)
├── customer_id (FK)
├── order_date
├── order_value
├── order_cost
└── is_first_order

customer_touchpoints
├── touchpoint_id (PK)
├── customer_id (FK)
├── channel_name (FK)
├── touchpoint_date
├── touchpoint_position
├── days_since_first_touch
└── session_id

marketing_spend
├── spend_id (PK)
├── channel_name (FK)
├── spend_date
├── spend_amount
├── impressions
├── clicks
└── campaign_name
```

### 1.2 Data Relationships

- **One-to-Many**: Customer → Orders
- **One-to-Many**: Customer → Touchpoints
- **Many-to-One**: Touchpoints → Marketing Channels
- **Many-to-One**: Marketing Spend → Marketing Channels

---

## 2. Attribution Models

### 2.1 Last-Click Attribution

**Definition**: Assigns 100% of conversion credit to the last marketing touchpoint before purchase.

**Algorithm**:
```python
for each conversion:
    last_touchpoint = get_last_touchpoint_before_conversion()
    attribution_credit[last_touchpoint.channel] = 1.0
```

**Pros**:
- Simple to implement and understand
- Clear accountability for conversion channels
- Good for bottom-of-funnel optimization

**Cons**:
- Ignores awareness and consideration touchpoints
- Undervalues top-of-funnel channels
- Oversimplifies multi-touch journeys

**Use Case**: When focusing on direct response and conversion optimization.

---

### 2.2 First-Click Attribution

**Definition**: Assigns 100% of conversion credit to the first marketing touchpoint.

**Algorithm**:
```python
for each conversion:
    first_touchpoint = get_first_touchpoint_in_journey()
    attribution_credit[first_touchpoint.channel] = 1.0
```

**Pros**:
- Values awareness and discovery channels
- Good for understanding customer acquisition sources
- Recognizes top-of-funnel importance

**Cons**:
- Ignores nurturing and conversion touchpoints
- Doesn't account for multi-touch influence
- May overvalue channels with low conversion rates

**Use Case**: When prioritizing brand awareness and new customer discovery.

---

### 2.3 Linear Attribution

**Definition**: Distributes conversion credit equally across all touchpoints in the customer journey.

**Algorithm**:
```python
for each conversion:
    touchpoints = get_all_touchpoints_before_conversion()
    credit_per_touchpoint = 1.0 / len(touchpoints)
    for touchpoint in touchpoints:
        attribution_credit[touchpoint.channel] += credit_per_touchpoint
```

**Mathematical Formula**:
```
Credit_i = 1 / N
where N = total number of touchpoints
```

**Pros**:
- Fair representation of multi-touch journeys
- Recognizes all channels in the conversion path
- Balanced view across funnel stages

**Cons**:
- Treats all touchpoints equally (may not reflect reality)
- Doesn't account for temporal proximity to conversion
- Can dilute credit for high-impact touchpoints

**Use Case**: When seeking a balanced, holistic view of channel contribution.

---

### 2.4 Time-Decay Attribution

**Definition**: Assigns more credit to touchpoints closer to the conversion event using exponential decay.

**Algorithm**:
```python
for each conversion:
    touchpoints = get_all_touchpoints_before_conversion()
    for touchpoint in touchpoints:
        days_to_conversion = conversion_date - touchpoint.date
        weight = exp(-decay_constant * days_to_conversion)

    # Normalize weights to sum to 1
    total_weight = sum(all_weights)
    for touchpoint in touchpoints:
        attribution_credit[touchpoint.channel] += weight / total_weight
```

**Mathematical Formula**:
```
Weight_i = e^(-λ * t_i)
Credit_i = Weight_i / Σ(Weight_j)

where:
- λ = decay constant (ln(2) / half_life_days)
- t_i = days from touchpoint i to conversion
- half_life_days = days for credit to decay by 50% (default: 7)
```

**Pros**:
- Reflects recency bias in consumer behavior
- More credit to channels driving final conversion
- Flexible decay rate parameter

**Cons**:
- Requires tuning of decay parameter
- Still somewhat arbitrary
- Complex to explain to stakeholders

**Use Case**: When conversion-driving touchpoints should be prioritized but early touchpoints recognized.

---

### 2.5 Position-Based (U-Shaped) Attribution

**Definition**: Assigns 40% credit to first touchpoint, 40% to last touchpoint, and 20% distributed among middle touchpoints.

**Algorithm**:
```python
for each conversion:
    touchpoints = get_all_touchpoints_before_conversion()
    n = len(touchpoints)

    if n == 1:
        attribution_credit[touchpoints[0].channel] = 1.0
    elif n == 2:
        attribution_credit[touchpoints[0].channel] = 0.5
        attribution_credit[touchpoints[1].channel] = 0.5
    else:
        attribution_credit[touchpoints[0].channel] = 0.4  # First
        attribution_credit[touchpoints[-1].channel] = 0.4  # Last

        middle_credit = 0.2 / (n - 2)
        for touchpoint in touchpoints[1:-1]:
            attribution_credit[touchpoint.channel] += middle_credit
```

**Pros**:
- Values both awareness and conversion
- Recognizes middle-funnel touchpoints
- Aligns with typical customer journey models

**Cons**:
- Arbitrary credit distribution
- May not fit all business models
- Middle touchpoints get minimal credit

**Use Case**: When both awareness and conversion channels are strategically important.

---

## 3. Metric Calculations

### 3.1 Customer Acquisition Cost (CAC)

**Formula**:
```sql
CAC = Total Marketing Spend / Number of Customers Acquired
```

**Implementation**:
```sql
SELECT
    channel_name,
    SUM(spend_amount) as total_spend,
    COUNT(DISTINCT customer_id) as customers,
    SUM(spend_amount) / COUNT(DISTINCT customer_id) as cac
FROM marketing_spend
JOIN customers ON channel_name = acquisition_channel
GROUP BY channel_name;
```

**Considerations**:
- Include all marketing costs (ad spend, agency fees, tools)
- Match time periods correctly (when was spend incurred vs. when customer acquired)
- Segment by channel for actionable insights
- Track trends over time to identify efficiency improvements

---

### 3.2 Customer Lifetime Value (LTV)

**Simple Formula**:
```
LTV = Average Order Value × Purchase Frequency × Customer Lifespan
```

**Cohort-Based Formula**:
```
LTV = Σ(Revenue_t / (1 + d)^t) × Retention_Rate_t
where:
- Revenue_t = revenue in period t
- d = discount rate
- t = time period
```

**Implementation**:
```sql
SELECT
    customer_id,
    SUM(order_value) as total_revenue,
    COUNT(order_id) as total_orders,
    AVG(order_value) as avg_order_value,
    -- Project future value based on cohort behavior
    SUM(order_value) * 1.5 as estimated_ltv
FROM orders
GROUP BY customer_id;
```

**Considerations**:
- Use cohort analysis for more accurate predictions
- Account for customer retention rates
- Consider gross margin, not just revenue
- Update LTV predictions as new data becomes available

---

### 3.3 Return on Ad Spend (ROAS)

**Formula**:
```
ROAS = Revenue from Ads / Cost of Ads
```

**With Attribution**:
```
ROAS_channel = Attributed Revenue / Channel Spend
```

**Implementation**:
```sql
SELECT
    ar.channel_name,
    ar.attribution_model,
    SUM(ar.revenue_credit) as attributed_revenue,
    SUM(ms.spend_amount) as total_spend,
    SUM(ar.revenue_credit) / SUM(ms.spend_amount) as roas
FROM attribution_results ar
JOIN marketing_spend ms ON ar.channel_name = ms.channel_name
GROUP BY ar.channel_name, ar.attribution_model;
```

**Interpretation**:
- ROAS of 4.0 means $4 revenue for every $1 spent
- Minimum viable ROAS depends on gross margin
- Compare to break-even ROAS: `1 / Gross Margin %`
- Example: 40% margin requires 2.5 ROAS to break even

---

### 3.4 Marketing ROI

**Formula**:
```
ROI = (Revenue - Cost) / Cost × 100%
```

**With Gross Margin**:
```
ROI = (Revenue × Gross Margin % - Marketing Cost) / Marketing Cost × 100%
```

**Implementation**:
```sql
SELECT
    channel_name,
    SUM(attributed_revenue) as revenue,
    SUM(spend_amount) as cost,
    (SUM(attributed_revenue) - SUM(spend_amount)) / SUM(spend_amount) * 100 as roi_percent
FROM attribution_results
JOIN marketing_spend USING (channel_name)
GROUP BY channel_name;
```

**Benchmarks**:
- **100%+ ROI**: Profitable
- **500% ROI (5:1)**: Industry average for digital marketing
- **< 0% ROI**: Unprofitable, need optimization

---

### 3.5 Payback Period

**Formula**:
```
Payback Period (months) = CAC / Monthly Profit per Customer
```

**Implementation**:
```python
monthly_revenue = customer_ltv / expected_lifetime_months
monthly_profit = monthly_revenue * gross_margin
payback_months = cac / monthly_profit
```

**Target**:
- **< 12 months**: Healthy, sustainable
- **12-18 months**: Acceptable for SaaS
- **> 18 months**: Cash flow concern, optimize CAC

---

## 4. Statistical Considerations

### 4.1 Attribution Windows

Define lookback periods for assigning credit:
- **7-day window**: Short consideration cycle (e.g., e-commerce)
- **30-day window**: Medium consideration cycle (most businesses)
- **90-day window**: Long consideration cycle (B2B, enterprise)

### 4.2 Data Quality Requirements

1. **Completeness**: All touchpoints tracked
2. **Accuracy**: Correct channel identification
3. **Consistency**: Same tracking across channels
4. **Timeliness**: Real-time or near-real-time data

### 4.3 Sample Size Considerations

Minimum data requirements for reliable attribution:
- **1,000+ conversions** for basic attribution
- **5,000+ conversions** for advanced models
- **Multiple months** of data for trend analysis

### 4.4 Handling Edge Cases

**Single-Touch Journeys**:
- All models assign 100% credit to that touchpoint

**Missing Touchpoint Data**:
- Use acquisition channel as fallback
- Flag incomplete journeys for investigation

**Direct Traffic**:
- May represent dark social, bookmarks, or incomplete tracking
- Consider splitting or redistributing credit

---

## 5. Model Comparison Framework

### 5.1 Comparison Metrics

Compare attribution models using:

1. **Revenue Attribution Variance**:
```python
coefficient_of_variation = std_dev(attributed_revenue) / mean(attributed_revenue)
```

2. **Channel Rank Stability**:
```python
rank_variance = max(channel_rank) - min(channel_rank)
```

3. **Business Alignment**:
- Does the model match marketing strategy?
- Does it align with known customer behavior?

### 5.2 Model Selection Criteria

Choose attribution model based on:

| Business Context | Recommended Model |
|-----------------|-------------------|
| Direct response focus | Last-Click |
| Brand awareness focus | First-Click |
| Balanced strategy | Linear |
| Complex B2B sales | Position-Based |
| Data-driven optimization | Time-Decay |

---

## 6. Limitations & Assumptions

### 6.1 Known Limitations

1. **Cross-Device Tracking**: Does not account for multi-device journeys
2. **Offline Touchpoints**: Online-only attribution
3. **Dark Social**: Direct traffic may hide social sharing
4. **View-Through Attribution**: Only click-based tracking

### 6.2 Key Assumptions

1. All touchpoints are tracked accurately
2. Last touchpoint before conversion is within attribution window
3. Customer behavior is rational and measurable
4. Past behavior predicts future performance

### 6.3 Data Privacy Compliance

- Anonymized customer IDs
- No PII in analysis
- GDPR/CCPA compliant tracking
- User consent for tracking

---

## 7. Implementation Best Practices

### 7.1 Data Pipeline

1. **Extract**: Collect data from all marketing platforms
2. **Transform**: Standardize formats, clean data
3. **Load**: Store in database with proper schema
4. **Analyze**: Run attribution models
5. **Visualize**: Create dashboards
6. **Act**: Optimize based on insights

### 7.2 Refresh Cadence

- **Daily**: Marketing spend, new touchpoints
- **Weekly**: Attribution model recalculation
- **Monthly**: Cohort LTV updates, trend analysis
- **Quarterly**: Model evaluation and tuning

### 7.3 Stakeholder Communication

- **Executives**: Focus on ROI, LTV:CAC, overall performance
- **Marketing Team**: Channel performance, optimization opportunities
- **Finance**: Budget allocation, payback period, cash flow impact
- **Data Team**: Technical methodology, data quality

---

## 8. Future Enhancements

### 8.1 Advanced Attribution

- **Algorithmic Attribution**: Machine learning-based credit assignment
- **Incrementality Testing**: Controlled experiments to measure true lift
- **Markov Chain Models**: Probabilistic journey modeling

### 8.2 Predictive Analytics

- Customer LTV prediction models
- Churn risk scoring
- Optimal budget allocation algorithms

### 8.3 Integration

- Real-time API connections to marketing platforms
- Automated reporting and alerting
- A/B testing framework integration

---

## References

- Dalessandro, B., et al. (2012). "Causally Motivated Attribution for Online Advertising"
- Shao, X., & Li, L. (2011). "Data-driven Multi-touch Attribution Models"
- Google Analytics Attribution Modeling Best Practices
- Facebook Attribution Methodology Documentation

---

**Document Version**: 1.0
**Last Updated**: 2025-01-28
**Author**: Marketing Data Science Team
