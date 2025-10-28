-- Marketing Attribution Database Schema
-- Database: SQLite / PostgreSQL compatible

-- ============================================================================
-- CUSTOMERS TABLE
-- ============================================================================
CREATE TABLE IF NOT EXISTS customers (
    customer_id VARCHAR(50) PRIMARY KEY,
    first_purchase_date DATE NOT NULL,
    total_orders INTEGER DEFAULT 0,
    total_revenue DECIMAL(10, 2) DEFAULT 0.00,
    customer_lifetime_value DECIMAL(10, 2),
    acquisition_channel VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_customers_acquisition ON customers(acquisition_channel);
CREATE INDEX idx_customers_purchase_date ON customers(first_purchase_date);

-- ============================================================================
-- MARKETING CHANNELS TABLE
-- ============================================================================
CREATE TABLE IF NOT EXISTS marketing_channels (
    channel_id INTEGER PRIMARY KEY AUTOINCREMENT,
    channel_name VARCHAR(100) UNIQUE NOT NULL,
    channel_type VARCHAR(50), -- 'paid', 'organic', 'social', 'email', 'direct'
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert default channels
INSERT OR IGNORE INTO marketing_channels (channel_name, channel_type) VALUES
    ('Google Ads', 'paid'),
    ('Facebook Ads', 'paid'),
    ('Instagram Ads', 'paid'),
    ('LinkedIn Ads', 'paid'),
    ('Organic Search', 'organic'),
    ('Email Marketing', 'email'),
    ('Social Media Organic', 'social'),
    ('Direct Traffic', 'direct'),
    ('Referral', 'referral'),
    ('Display Ads', 'paid'),
    ('YouTube Ads', 'paid'),
    ('TikTok Ads', 'paid');

-- ============================================================================
-- CUSTOMER TOUCHPOINTS TABLE
-- Stores every marketing touchpoint in a customer's journey
-- ============================================================================
CREATE TABLE IF NOT EXISTS customer_touchpoints (
    touchpoint_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id VARCHAR(50) NOT NULL,
    session_id VARCHAR(100),
    channel_name VARCHAR(100) NOT NULL,
    touchpoint_date TIMESTAMP NOT NULL,
    touchpoint_position INTEGER, -- 1 for first touch, incrementing
    days_since_first_touch INTEGER,
    page_views INTEGER DEFAULT 1,
    time_spent_seconds INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (channel_name) REFERENCES marketing_channels(channel_name)
);

CREATE INDEX idx_touchpoints_customer ON customer_touchpoints(customer_id);
CREATE INDEX idx_touchpoints_channel ON customer_touchpoints(channel_name);
CREATE INDEX idx_touchpoints_date ON customer_touchpoints(touchpoint_date);

-- ============================================================================
-- ORDERS TABLE
-- ============================================================================
CREATE TABLE IF NOT EXISTS orders (
    order_id VARCHAR(50) PRIMARY KEY,
    customer_id VARCHAR(50) NOT NULL,
    order_date TIMESTAMP NOT NULL,
    order_value DECIMAL(10, 2) NOT NULL,
    order_cost DECIMAL(10, 2), -- COGS
    order_profit DECIMAL(10, 2),
    is_first_order BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_orders_date ON orders(order_date);

-- ============================================================================
-- MARKETING SPEND TABLE
-- Daily marketing spend by channel
-- ============================================================================
CREATE TABLE IF NOT EXISTS marketing_spend (
    spend_id INTEGER PRIMARY KEY AUTOINCREMENT,
    channel_name VARCHAR(100) NOT NULL,
    spend_date DATE NOT NULL,
    spend_amount DECIMAL(10, 2) NOT NULL,
    impressions INTEGER,
    clicks INTEGER,
    campaign_name VARCHAR(200),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (channel_name) REFERENCES marketing_channels(channel_name),
    UNIQUE(channel_name, spend_date, campaign_name)
);

CREATE INDEX idx_spend_channel ON marketing_spend(channel_name);
CREATE INDEX idx_spend_date ON marketing_spend(spend_date);

-- ============================================================================
-- ATTRIBUTION RESULTS TABLE
-- Stores pre-calculated attribution results for different models
-- ============================================================================
CREATE TABLE IF NOT EXISTS attribution_results (
    attribution_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id VARCHAR(50) NOT NULL,
    order_id VARCHAR(50) NOT NULL,
    channel_name VARCHAR(100) NOT NULL,
    attribution_model VARCHAR(50) NOT NULL, -- 'last_click', 'first_click', 'linear', 'time_decay'
    attribution_credit DECIMAL(5, 4) NOT NULL, -- 0.0 to 1.0
    revenue_credit DECIMAL(10, 2) NOT NULL,
    calculation_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (channel_name) REFERENCES marketing_channels(channel_name)
);

CREATE INDEX idx_attribution_model ON attribution_results(attribution_model);
CREATE INDEX idx_attribution_channel ON attribution_results(channel_name);
CREATE INDEX idx_attribution_customer ON attribution_results(customer_id);

-- ============================================================================
-- VIEWS FOR COMMON QUERIES
-- ============================================================================

-- View: Customer Journey Summary
CREATE VIEW IF NOT EXISTS v_customer_journey_summary AS
SELECT
    c.customer_id,
    c.first_purchase_date,
    c.total_revenue,
    c.acquisition_channel,
    COUNT(DISTINCT ct.channel_name) as num_touchpoints,
    COUNT(DISTINCT ct.touchpoint_date) as num_sessions,
    MIN(ct.touchpoint_date) as first_touch_date,
    MAX(ct.touchpoint_date) as last_touch_date,
    JULIANDAY(MAX(ct.touchpoint_date)) - JULIANDAY(MIN(ct.touchpoint_date)) as journey_length_days
FROM customers c
LEFT JOIN customer_touchpoints ct ON c.customer_id = ct.customer_id
GROUP BY c.customer_id, c.first_purchase_date, c.total_revenue, c.acquisition_channel;

-- View: Channel Performance Summary
CREATE VIEW IF NOT EXISTS v_channel_performance AS
SELECT
    ms.channel_name,
    DATE(ms.spend_date, 'start of month') as month,
    SUM(ms.spend_amount) as total_spend,
    SUM(ms.impressions) as total_impressions,
    SUM(ms.clicks) as total_clicks,
    CASE
        WHEN SUM(ms.impressions) > 0
        THEN CAST(SUM(ms.clicks) AS FLOAT) / SUM(ms.impressions) * 100
        ELSE 0
    END as ctr_percent,
    CASE
        WHEN SUM(ms.clicks) > 0
        THEN SUM(ms.spend_amount) / SUM(ms.clicks)
        ELSE 0
    END as cpc
FROM marketing_spend ms
GROUP BY ms.channel_name, DATE(ms.spend_date, 'start of month');

-- View: Customer Acquisition Cost by Channel
CREATE VIEW IF NOT EXISTS v_cac_by_channel AS
SELECT
    c.acquisition_channel as channel_name,
    DATE(c.first_purchase_date, 'start of month') as month,
    COUNT(DISTINCT c.customer_id) as customers_acquired,
    COALESCE(SUM(ms.spend_amount), 0) as total_spend,
    CASE
        WHEN COUNT(DISTINCT c.customer_id) > 0
        THEN COALESCE(SUM(ms.spend_amount), 0) / COUNT(DISTINCT c.customer_id)
        ELSE 0
    END as cac
FROM customers c
LEFT JOIN marketing_spend ms
    ON c.acquisition_channel = ms.channel_name
    AND DATE(c.first_purchase_date, 'start of month') = DATE(ms.spend_date, 'start of month')
GROUP BY c.acquisition_channel, DATE(c.first_purchase_date, 'start of month');

-- View: LTV by Cohort
CREATE VIEW IF NOT EXISTS v_ltv_by_cohort AS
SELECT
    DATE(c.first_purchase_date, 'start of month') as cohort_month,
    c.acquisition_channel,
    COUNT(DISTINCT c.customer_id) as num_customers,
    AVG(c.total_revenue) as avg_ltv,
    SUM(c.total_revenue) as total_revenue,
    AVG(c.total_orders) as avg_orders_per_customer
FROM customers c
GROUP BY DATE(c.first_purchase_date, 'start of month'), c.acquisition_channel;

-- View: Marketing ROI by Channel
CREATE VIEW IF NOT EXISTS v_marketing_roi AS
WITH channel_revenue AS (
    SELECT
        ar.channel_name,
        DATE(o.order_date, 'start of month') as month,
        ar.attribution_model,
        SUM(ar.revenue_credit) as attributed_revenue
    FROM attribution_results ar
    JOIN orders o ON ar.order_id = o.order_id
    GROUP BY ar.channel_name, DATE(o.order_date, 'start of month'), ar.attribution_model
),
channel_spend AS (
    SELECT
        channel_name,
        DATE(spend_date, 'start of month') as month,
        SUM(spend_amount) as total_spend
    FROM marketing_spend
    GROUP BY channel_name, DATE(spend_date, 'start of month')
)
SELECT
    cr.channel_name,
    cr.month,
    cr.attribution_model,
    cr.attributed_revenue,
    COALESCE(cs.total_spend, 0) as total_spend,
    cr.attributed_revenue - COALESCE(cs.total_spend, 0) as profit,
    CASE
        WHEN COALESCE(cs.total_spend, 0) > 0
        THEN (cr.attributed_revenue - COALESCE(cs.total_spend, 0)) / cs.total_spend * 100
        ELSE 0
    END as roi_percent,
    CASE
        WHEN COALESCE(cs.total_spend, 0) > 0
        THEN cr.attributed_revenue / cs.total_spend
        ELSE 0
    END as roas
FROM channel_revenue cr
LEFT JOIN channel_spend cs
    ON cr.channel_name = cs.channel_name
    AND cr.month = cs.month;

-- ============================================================================
-- COMMENTS
-- ============================================================================

-- This schema supports:
-- 1. Multi-touch attribution modeling
-- 2. Customer journey analysis
-- 3. CAC and LTV calculations
-- 4. Marketing ROI analysis by channel
-- 5. Cohort analysis
-- 6. Comparison of different attribution models
