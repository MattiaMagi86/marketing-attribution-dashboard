# Marketing Metrics Definitions

This document provides clear definitions for all metrics used in the Marketing Attribution & ROI Dashboard.

## Customer Acquisition Metrics

### Customer Acquisition Cost (CAC)
**Definition**: The total cost of acquiring a new customer, including all marketing and sales expenses.

**Formula**:
```
CAC = Total Marketing & Sales Spend / Number of New Customers Acquired
```

**Interpretation**:
- Lower CAC indicates more efficient customer acquisition
- Should be analyzed by channel to identify most cost-effective sources
- Compare with LTV to ensure profitability (LTV:CAC ratio should be > 3:1)

**Example**:
```
Marketing Spend: $50,000
New Customers: 500
CAC = $50,000 / 500 = $100 per customer
```

---

### Customer Lifetime Value (LTV / CLV)
**Definition**: The predicted net profit attributed to the entire future relationship with a customer.

**Formula** (Simple):
```
LTV = Average Purchase Value × Purchase Frequency × Customer Lifespan (in years)
```

**Formula** (Discounted):
```
LTV = Σ (Revenue × Gross Margin) / (1 + Discount Rate)^t
```

**Interpretation**:
- Higher LTV indicates more valuable customers
- Use to justify acquisition costs
- Segment by channel to identify highest-quality traffic sources

**Example**:
```
Avg Purchase Value: $50
Purchase Frequency: 4 times/year
Customer Lifespan: 3 years
LTV = $50 × 4 × 3 = $600
```

---

### LTV:CAC Ratio
**Definition**: The ratio of customer lifetime value to customer acquisition cost.

**Formula**:
```
LTV:CAC Ratio = LTV / CAC
```

**Interpretation**:
- **< 1:1** - Losing money on each customer (unsustainable)
- **1:1 to 3:1** - Break-even to marginal profit
- **3:1 to 5:1** - Healthy, sustainable growth
- **> 5:1** - Potential to invest more in acquisition

---

## Channel Performance Metrics

### Return on Ad Spend (ROAS)
**Definition**: Revenue generated for every dollar spent on advertising.

**Formula**:
```
ROAS = Revenue from Ad Campaign / Cost of Ad Campaign
```

**Interpretation**:
- ROAS of 4:1 means $4 revenue for every $1 spent
- Minimum viable ROAS depends on gross margin
- Compare across channels to optimize budget allocation

**Example**:
```
Ad Spend: $10,000
Revenue Generated: $40,000
ROAS = $40,000 / $10,000 = 4.0 or 400%
```

---

### Marketing ROI
**Definition**: The return on investment from marketing activities.

**Formula**:
```
Marketing ROI = ((Revenue - Marketing Spend) / Marketing Spend) × 100%
```

**Alternative Formula** (with COGS):
```
Marketing ROI = ((Revenue - COGS - Marketing Spend) / Marketing Spend) × 100%
```

**Interpretation**:
- Positive ROI indicates profitable marketing
- Higher ROI = more efficient marketing spend
- Industry benchmark: 5:1 ratio (500% ROI)

---

### Cost Per Click (CPC)
**Definition**: Average cost paid for each click in a paid advertising campaign.

**Formula**:
```
CPC = Total Ad Spend / Total Clicks
```

**Interpretation**:
- Lower CPC means more efficient ad spending
- Varies significantly by platform and industry
- Use to optimize ad creative and targeting

---

### Cost Per Acquisition (CPA)
**Definition**: Cost to acquire one paying customer through a specific channel.

**Formula**:
```
CPA = Total Campaign Spend / Number of Conversions
```

**Note**: Often used interchangeably with CAC, but CPA typically refers to a specific campaign.

---

### Conversion Rate
**Definition**: Percentage of users who complete a desired action.

**Formula**:
```
Conversion Rate = (Number of Conversions / Total Visitors) × 100%
```

**Interpretation**:
- Higher conversion rate = more effective marketing/website
- Benchmark varies by industry (avg. 2-5% for e-commerce)
- Optimize through A/B testing and UX improvements

---

## Attribution Metrics

### Attribution Credit
**Definition**: The percentage of credit assigned to each marketing touchpoint in a customer journey.

**Last-Click Attribution**:
- 100% credit to the last touchpoint before conversion
- Simple but overvalues bottom-funnel channels

**First-Click Attribution**:
- 100% credit to the first touchpoint
- Emphasizes awareness channels

**Linear Attribution**:
- Equal credit distributed across all touchpoints
- Formula: `Credit per touchpoint = 1 / Number of touchpoints`

**Time-Decay Attribution**:
- More credit to recent touchpoints
- Recognizes recency bias in decision-making

---

### Assisted Conversions
**Definition**: Number of conversions where a channel appeared in the customer journey but wasn't the final touchpoint.

**Formula**:
```
Assisted Conversions = Total Conversions - Last-Click Conversions
```

**Interpretation**:
- High assisted conversions indicate important mid-funnel influence
- Channels with low last-click but high assists are valuable for awareness

---

## Cohort & Retention Metrics

### Customer Retention Rate
**Definition**: Percentage of customers who continue to purchase over a given period.

**Formula**:
```
Retention Rate = ((Customers at End - New Customers) / Customers at Start) × 100%
```

---

### Customer Churn Rate
**Definition**: Percentage of customers who stop doing business during a period.

**Formula**:
```
Churn Rate = (Customers Lost / Customers at Start) × 100%
```

**Note**: Churn Rate = 100% - Retention Rate

---

## Payback Period

**Definition**: Time required to recover the customer acquisition cost.

**Formula**:
```
Payback Period (months) = CAC / (Monthly Revenue per Customer - Monthly Cost to Serve)
```

**Interpretation**:
- Shorter payback period = faster return on investment
- Typical target: < 12 months
- Critical for cash flow management

---

## Channel-Specific Metrics

### Email Marketing
- **Open Rate**: % of recipients who opened the email
- **Click-Through Rate (CTR)**: % of recipients who clicked a link
- **Unsubscribe Rate**: % who opted out

### Social Media
- **Engagement Rate**: (Likes + Comments + Shares) / Followers
- **Reach**: Number of unique users who saw content
- **Impressions**: Total number of times content was displayed

### Paid Search
- **Quality Score**: Google's rating of ad relevance (1-10)
- **Impression Share**: % of available impressions your ads received

### Content Marketing
- **Organic Traffic**: Visitors from non-paid search
- **Bounce Rate**: % of single-page sessions
- **Time on Page**: Average session duration

---

## Business Context

### When to Use Each Metric

| Business Question | Primary Metric | Supporting Metrics |
|-------------------|---------------|-------------------|
| Which channels are most efficient? | CAC by channel | ROAS, CPA |
| Are we acquiring profitable customers? | LTV:CAC ratio | Payback period |
| Should we increase ad spend? | Marketing ROI | ROAS, Contribution margin |
| Which channels drive awareness? | First-click attribution | Assisted conversions |
| Which channels close deals? | Last-click attribution | Conversion rate |
| What's the true channel impact? | Linear/time-decay attribution | Customer journey analysis |

---

## Calculation Best Practices

1. **Consistency**: Use the same time periods when comparing metrics
2. **Segmentation**: Break down by channel, campaign, cohort for actionable insights
3. **Attribution Windows**: Define lookback periods (e.g., 30-day, 90-day)
4. **Data Quality**: Validate data sources and handle missing data appropriately
5. **Statistical Significance**: Ensure sufficient sample size before drawing conclusions

---

## Data Sources

- **Transaction Data**: Revenue, orders, customer IDs
- **Marketing Spend**: Campaign costs by channel
- **Clickstream Data**: User journeys, touchpoints, timestamps
- **CRM Data**: Customer information, lifecycle stage
- **Analytics Platforms**: Google Analytics, Facebook Ads, etc.

---

**Last Updated**: 2025-01-28
**Author**: Marketing Data Science Team
