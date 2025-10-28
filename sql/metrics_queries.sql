-- ============================================================================
-- MARKETING METRICS SQL QUERIES
-- Comprehensive queries for CAC, LTV, ROAS, ROI, and other key metrics
-- ============================================================================

-- ============================================================================
-- 1. CUSTOMER ACQUISITION COST (CAC) BY CHANNEL
-- ============================================================================

-- CAC by Channel (Monthly)
SELECT
    c.acquisition_channel as channel_name,
    STRFTIME('%Y-%m', c.first_purchase_date) as cohort_month,
    COUNT(DISTINCT c.customer_id) as customers_acquired,
    COALESCE(SUM(ms.spend_amount), 0) as total_spend,
    CASE
        WHEN COUNT(DISTINCT c.customer_id) > 0
        THEN COALESCE(SUM(ms.spend_amount), 0) / COUNT(DISTINCT c.customer_id)
        ELSE 0
    END as cac,
    CASE
        WHEN COALESCE(SUM(ms.spend_amount), 0) > 0
        THEN COUNT(DISTINCT c.customer_id) / SUM(ms.spend_amount) * 1000
        ELSE 0
    END as customers_per_1000_dollars
FROM customers c
LEFT JOIN marketing_spend ms
    ON c.acquisition_channel = ms.channel_name
    AND STRFTIME('%Y-%m', c.first_purchase_date) = STRFTIME('%Y-%m', ms.spend_date)
GROUP BY c.acquisition_channel, STRFTIME('%Y-%m', c.first_purchase_date)
ORDER BY cohort_month DESC, cac ASC;

-- Overall CAC by Channel (All-Time)
SELECT
    c.acquisition_channel as channel_name,
    COUNT(DISTINCT c.customer_id) as total_customers,
    COALESCE(SUM(ms.spend_amount), 0) as total_spend,
    CASE
        WHEN COUNT(DISTINCT c.customer_id) > 0
        THEN COALESCE(SUM(ms.spend_amount), 0) / COUNT(DISTINCT c.customer_id)
        ELSE 0
    END as avg_cac
FROM customers c
LEFT JOIN marketing_spend ms ON c.acquisition_channel = ms.channel_name
GROUP BY c.acquisition_channel
ORDER BY avg_cac ASC;

-- ============================================================================
-- 2. LIFETIME VALUE (LTV) ANALYSIS
-- ============================================================================

-- LTV by Acquisition Channel
SELECT
    acquisition_channel,
    COUNT(DISTINCT customer_id) as num_customers,
    AVG(total_orders) as avg_orders_per_customer,
    AVG(total_revenue) as avg_revenue_per_customer,
    AVG(customer_lifetime_value) as avg_ltv,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY customer_lifetime_value) as median_ltv,
    MIN(customer_lifetime_value) as min_ltv,
    MAX(customer_lifetime_value) as max_ltv
FROM customers
GROUP BY acquisition_channel
ORDER BY avg_ltv DESC;

-- LTV by Cohort (Monthly)
SELECT
    STRFTIME('%Y-%m', first_purchase_date) as cohort_month,
    acquisition_channel,
    COUNT(DISTINCT customer_id) as cohort_size,
    AVG(customer_lifetime_value) as avg_ltv,
    SUM(total_revenue) as total_revenue,
    AVG(total_orders) as avg_orders
FROM customers
GROUP BY STRFTIME('%Y-%m', first_purchase_date), acquisition_channel
ORDER BY cohort_month DESC, avg_ltv DESC;

-- Customer Segmentation by LTV Quartiles
WITH ltv_quartiles AS (
    SELECT
        customer_id,
        customer_lifetime_value,
        acquisition_channel,
        NTILE(4) OVER (ORDER BY customer_lifetime_value) as ltv_quartile
    FROM customers
)
SELECT
    ltv_quartile,
    CASE
        WHEN ltv_quartile = 4 THEN 'High Value'
        WHEN ltv_quartile = 3 THEN 'Medium-High Value'
        WHEN ltv_quartile = 2 THEN 'Medium-Low Value'
        ELSE 'Low Value'
    END as segment_name,
    COUNT(*) as num_customers,
    AVG(customer_lifetime_value) as avg_ltv,
    MIN(customer_lifetime_value) as min_ltv,
    MAX(customer_lifetime_value) as max_ltv
FROM ltv_quartiles
GROUP BY ltv_quartile
ORDER BY ltv_quartile DESC;

-- ============================================================================
-- 3. LTV:CAC RATIO ANALYSIS
-- ============================================================================

-- LTV:CAC Ratio by Channel
WITH channel_cac AS (
    SELECT
        c.acquisition_channel,
        COUNT(DISTINCT c.customer_id) as customers,
        COALESCE(SUM(ms.spend_amount), 0) as total_spend,
        CASE
            WHEN COUNT(DISTINCT c.customer_id) > 0
            THEN COALESCE(SUM(ms.spend_amount), 0) / COUNT(DISTINCT c.customer_id)
            ELSE 0
        END as cac
    FROM customers c
    LEFT JOIN marketing_spend ms ON c.acquisition_channel = ms.channel_name
    GROUP BY c.acquisition_channel
),
channel_ltv AS (
    SELECT
        acquisition_channel,
        AVG(customer_lifetime_value) as avg_ltv
    FROM customers
    GROUP BY acquisition_channel
)
SELECT
    cac.acquisition_channel as channel_name,
    cac.customers,
    cac.total_spend,
    cac.cac,
    ltv.avg_ltv,
    CASE
        WHEN cac.cac > 0
        THEN ltv.avg_ltv / cac.cac
        ELSE 0
    END as ltv_cac_ratio,
    CASE
        WHEN cac.cac > 0 AND ltv.avg_ltv / cac.cac >= 3 THEN 'Healthy (≥3:1)'
        WHEN cac.cac > 0 AND ltv.avg_ltv / cac.cac >= 1 THEN 'Marginal (1-3:1)'
        WHEN cac.cac > 0 THEN 'Unprofitable (<1:1)'
        ELSE 'N/A'
    END as health_status,
    ltv.avg_ltv - cac.cac as profit_per_customer
FROM channel_cac cac
JOIN channel_ltv ltv ON cac.acquisition_channel = ltv.acquisition_channel
ORDER BY ltv_cac_ratio DESC;

-- ============================================================================
-- 4. RETURN ON AD SPEND (ROAS) - Using Attribution Data
-- ============================================================================

-- ROAS by Channel and Attribution Model
SELECT
    ar.channel_name,
    ar.attribution_model,
    SUM(ar.revenue_credit) as attributed_revenue,
    COALESCE(SUM(ms.spend_amount), 0) as total_spend,
    CASE
        WHEN COALESCE(SUM(ms.spend_amount), 0) > 0
        THEN SUM(ar.revenue_credit) / SUM(ms.spend_amount)
        ELSE 0
    END as roas,
    SUM(ar.revenue_credit) - COALESCE(SUM(ms.spend_amount), 0) as profit
FROM attribution_results ar
LEFT JOIN marketing_spend ms ON ar.channel_name = ms.channel_name
GROUP BY ar.channel_name, ar.attribution_model
ORDER BY ar.attribution_model, roas DESC;

-- Monthly ROAS Trend by Channel (Linear Attribution)
SELECT
    STRFTIME('%Y-%m', o.order_date) as month,
    ar.channel_name,
    SUM(ar.revenue_credit) as attributed_revenue,
    COALESCE(SUM(ms.spend_amount), 0) as total_spend,
    CASE
        WHEN COALESCE(SUM(ms.spend_amount), 0) > 0
        THEN SUM(ar.revenue_credit) / SUM(ms.spend_amount)
        ELSE 0
    END as roas
FROM attribution_results ar
JOIN orders o ON ar.order_id = o.order_id
LEFT JOIN marketing_spend ms
    ON ar.channel_name = ms.channel_name
    AND STRFTIME('%Y-%m', o.order_date) = STRFTIME('%Y-%m', ms.spend_date)
WHERE ar.attribution_model = 'linear'
GROUP BY STRFTIME('%Y-%m', o.order_date), ar.channel_name
ORDER BY month DESC, roas DESC;

-- ============================================================================
-- 5. MARKETING ROI BY CHANNEL
-- ============================================================================

-- Comprehensive Marketing ROI Analysis
WITH channel_metrics AS (
    SELECT
        ar.channel_name,
        ar.attribution_model,
        SUM(ar.revenue_credit) as attributed_revenue,
        COUNT(DISTINCT ar.customer_id) as customers,
        COUNT(DISTINCT ar.order_id) as orders,
        COALESCE(SUM(ms.spend_amount), 0) as total_spend,
        COALESCE(SUM(ms.clicks), 0) as total_clicks,
        COALESCE(SUM(ms.impressions), 0) as total_impressions
    FROM attribution_results ar
    LEFT JOIN marketing_spend ms ON ar.channel_name = ms.channel_name
    GROUP BY ar.channel_name, ar.attribution_model
)
SELECT
    channel_name,
    attribution_model,
    attributed_revenue,
    total_spend,
    attributed_revenue - total_spend as profit,
    CASE
        WHEN total_spend > 0
        THEN (attributed_revenue - total_spend) / total_spend * 100
        ELSE 0
    END as roi_percent,
    CASE
        WHEN total_spend > 0
        THEN attributed_revenue / total_spend
        ELSE 0
    END as roas,
    customers,
    orders,
    CASE
        WHEN customers > 0
        THEN total_spend / customers
        ELSE 0
    END as cac,
    CASE
        WHEN total_clicks > 0
        THEN total_spend / total_clicks
        ELSE 0
    END as cpc,
    CASE
        WHEN total_impressions > 0
        THEN CAST(total_clicks AS FLOAT) / total_impressions * 100
        ELSE 0
    END as ctr_percent
FROM channel_metrics
ORDER BY attribution_model, roi_percent DESC;

-- ============================================================================
-- 6. CHANNEL EFFICIENCY METRICS
-- ============================================================================

-- Cost Per Click (CPC) and Click-Through Rate (CTR)
SELECT
    channel_name,
    STRFTIME('%Y-%m', spend_date) as month,
    SUM(spend_amount) as total_spend,
    SUM(impressions) as total_impressions,
    SUM(clicks) as total_clicks,
    CASE
        WHEN SUM(clicks) > 0
        THEN SUM(spend_amount) / SUM(clicks)
        ELSE 0
    END as avg_cpc,
    CASE
        WHEN SUM(impressions) > 0
        THEN CAST(SUM(clicks) AS FLOAT) / SUM(impressions) * 100
        ELSE 0
    END as ctr_percent
FROM marketing_spend
WHERE clicks > 0 AND impressions > 0
GROUP BY channel_name, STRFTIME('%Y-%m', spend_date)
ORDER BY month DESC, ctr_percent DESC;

-- Conversion Rate by Channel
WITH channel_sessions AS (
    SELECT
        channel_name,
        COUNT(DISTINCT session_id) as total_sessions
    FROM customer_touchpoints
    GROUP BY channel_name
),
channel_conversions AS (
    SELECT
        acquisition_channel as channel_name,
        COUNT(DISTINCT customer_id) as conversions
    FROM customers
    GROUP BY acquisition_channel
)
SELECT
    s.channel_name,
    s.total_sessions,
    COALESCE(c.conversions, 0) as conversions,
    CASE
        WHEN s.total_sessions > 0
        THEN CAST(COALESCE(c.conversions, 0) AS FLOAT) / s.total_sessions * 100
        ELSE 0
    END as conversion_rate_percent
FROM channel_sessions s
LEFT JOIN channel_conversions c ON s.channel_name = c.channel_name
ORDER BY conversion_rate_percent DESC;

-- ============================================================================
-- 7. CUSTOMER JOURNEY ANALYSIS
-- ============================================================================

-- Average Touchpoints Before Conversion
SELECT
    c.acquisition_channel,
    COUNT(DISTINCT c.customer_id) as customers,
    AVG(touchpoint_count) as avg_touchpoints,
    AVG(journey_length_days) as avg_journey_days,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY touchpoint_count) as median_touchpoints
FROM customers c
JOIN (
    SELECT
        customer_id,
        COUNT(*) as touchpoint_count,
        MAX(JULIANDAY(touchpoint_date)) - MIN(JULIANDAY(touchpoint_date)) as journey_length_days
    FROM customer_touchpoints
    GROUP BY customer_id
) tp ON c.customer_id = tp.customer_id
GROUP BY c.acquisition_channel
ORDER BY avg_touchpoints DESC;

-- Most Common Channel Combinations
WITH channel_paths AS (
    SELECT
        ct.customer_id,
        GROUP_CONCAT(ct.channel_name, ' → ') as journey_path
    FROM customer_touchpoints ct
    JOIN customers c ON ct.customer_id = c.customer_id
    WHERE ct.touchpoint_date <= c.first_purchase_date
    GROUP BY ct.customer_id
)
SELECT
    journey_path,
    COUNT(*) as frequency,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) as percentage
FROM channel_paths
GROUP BY journey_path
ORDER BY frequency DESC
LIMIT 20;

-- ============================================================================
-- 8. COHORT RETENTION & PAYBACK ANALYSIS
-- ============================================================================

-- Payback Period by Channel
WITH monthly_revenue AS (
    SELECT
        c.customer_id,
        c.acquisition_channel,
        STRFTIME('%Y-%m', o.order_date) as order_month,
        SUM(o.order_value) as month_revenue
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    GROUP BY c.customer_id, c.acquisition_channel, STRFTIME('%Y-%m', o.order_date)
)
SELECT
    acquisition_channel,
    AVG(months_to_payback) as avg_payback_months
FROM (
    SELECT
        c.customer_id,
        c.acquisition_channel,
        CASE
            WHEN cac.cac > 0
            THEN MIN(
                CASE
                    WHEN running_revenue >= cac.cac
                    THEN months_since_acquisition
                    ELSE NULL
                END
            )
            ELSE 0
        END as months_to_payback
    FROM customers c
    JOIN (
        SELECT
            acquisition_channel,
            AVG(cac_value) as cac
        FROM (
            SELECT
                c2.acquisition_channel,
                ms.spend_amount / COUNT(DISTINCT c2.customer_id) as cac_value
            FROM customers c2
            LEFT JOIN marketing_spend ms ON c2.acquisition_channel = ms.channel_name
            GROUP BY c2.acquisition_channel, ms.spend_date
        )
        GROUP BY acquisition_channel
    ) cac ON c.acquisition_channel = cac.acquisition_channel
    LEFT JOIN (
        SELECT
            customer_id,
            order_month,
            SUM(month_revenue) OVER (
                PARTITION BY customer_id
                ORDER BY order_month
                ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
            ) as running_revenue,
            (JULIANDAY(order_month) - JULIANDAY(first_purchase_date)) / 30.0 as months_since_acquisition
        FROM monthly_revenue
        JOIN customers USING (customer_id)
    ) rev ON c.customer_id = rev.customer_id
    GROUP BY c.customer_id, c.acquisition_channel, cac.cac
)
WHERE months_to_payback IS NOT NULL
GROUP BY acquisition_channel
ORDER BY avg_payback_months ASC;

-- ============================================================================
-- 9. ATTRIBUTION MODEL COMPARISON
-- ============================================================================

-- Compare Attribution Models Side-by-Side
SELECT
    channel_name,
    SUM(CASE WHEN attribution_model = 'first_click' THEN revenue_credit ELSE 0 END) as first_click_revenue,
    SUM(CASE WHEN attribution_model = 'last_click' THEN revenue_credit ELSE 0 END) as last_click_revenue,
    SUM(CASE WHEN attribution_model = 'linear' THEN revenue_credit ELSE 0 END) as linear_revenue,
    SUM(CASE WHEN attribution_model = 'time_decay' THEN revenue_credit ELSE 0 END) as time_decay_revenue,
    -- Calculate variance across models
    (
        (SUM(CASE WHEN attribution_model = 'first_click' THEN revenue_credit ELSE 0 END) +
         SUM(CASE WHEN attribution_model = 'last_click' THEN revenue_credit ELSE 0 END) +
         SUM(CASE WHEN attribution_model = 'linear' THEN revenue_credit ELSE 0 END) +
         SUM(CASE WHEN attribution_model = 'time_decay' THEN revenue_credit ELSE 0 END)) / 4.0
    ) as avg_revenue_across_models
FROM attribution_results
GROUP BY channel_name
ORDER BY linear_revenue DESC;

-- Attribution Model Impact on Channel Rankings
WITH ranked_channels AS (
    SELECT
        attribution_model,
        channel_name,
        SUM(revenue_credit) as total_revenue,
        ROW_NUMBER() OVER (PARTITION BY attribution_model ORDER BY SUM(revenue_credit) DESC) as rank
    FROM attribution_results
    GROUP BY attribution_model, channel_name
)
SELECT
    channel_name,
    MAX(CASE WHEN attribution_model = 'first_click' THEN rank END) as first_click_rank,
    MAX(CASE WHEN attribution_model = 'last_click' THEN rank END) as last_click_rank,
    MAX(CASE WHEN attribution_model = 'linear' THEN rank END) as linear_rank,
    MAX(CASE WHEN attribution_model = 'time_decay' THEN rank END) as time_decay_rank,
    MAX(rank) - MIN(rank) as rank_variance
FROM ranked_channels
GROUP BY channel_name
ORDER BY rank_variance DESC, linear_rank ASC;

-- ============================================================================
-- 10. EXECUTIVE SUMMARY DASHBOARD
-- ============================================================================

-- Overall Marketing Performance Summary
WITH overall_metrics AS (
    SELECT
        COUNT(DISTINCT c.customer_id) as total_customers,
        SUM(c.total_revenue) as total_revenue,
        AVG(c.customer_lifetime_value) as avg_ltv,
        SUM(ms.spend_amount) as total_marketing_spend,
        COUNT(DISTINCT o.order_id) as total_orders,
        AVG(o.order_value) as avg_order_value
    FROM customers c
    CROSS JOIN marketing_spend ms
    LEFT JOIN orders o ON c.customer_id = o.customer_id
)
SELECT
    total_customers,
    total_revenue,
    total_marketing_spend,
    total_revenue - total_marketing_spend as profit,
    CASE
        WHEN total_customers > 0
        THEN total_marketing_spend / total_customers
        ELSE 0
    END as overall_cac,
    avg_ltv,
    CASE
        WHEN total_marketing_spend > 0
        THEN avg_ltv / (total_marketing_spend / total_customers)
        ELSE 0
    END as ltv_cac_ratio,
    CASE
        WHEN total_marketing_spend > 0
        THEN total_revenue / total_marketing_spend
        ELSE 0
    END as overall_roas,
    CASE
        WHEN total_marketing_spend > 0
        THEN (total_revenue - total_marketing_spend) / total_marketing_spend * 100
        ELSE 0
    END as overall_roi_percent,
    total_orders,
    avg_order_value
FROM overall_metrics;
