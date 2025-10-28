"""
Generate realistic sample marketing data for attribution modeling.

This script creates synthetic but realistic marketing data including:
- Customer journeys with multiple touchpoints
- Marketing spend by channel
- Orders and revenue
- Realistic customer behavior patterns
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import string

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)


class MarketingDataGenerator:
    """Generate synthetic marketing attribution data."""

    def __init__(self, start_date='2023-01-01', end_date='2024-12-31', num_customers=5000):
        self.start_date = pd.to_datetime(start_date)
        self.end_date = pd.to_datetime(end_date)
        self.num_customers = num_customers
        self.date_range = pd.date_range(start=self.start_date, end=self.end_date, freq='D')

        # Marketing channels with realistic conversion rates and costs
        self.channels = {
            'Google Ads': {'type': 'paid', 'conversion_rate': 0.04, 'avg_cpc': 2.5, 'traffic_weight': 0.25},
            'Facebook Ads': {'type': 'paid', 'conversion_rate': 0.03, 'avg_cpc': 1.8, 'traffic_weight': 0.20},
            'Instagram Ads': {'type': 'paid', 'conversion_rate': 0.025, 'avg_cpc': 2.0, 'traffic_weight': 0.12},
            'LinkedIn Ads': {'type': 'paid', 'conversion_rate': 0.05, 'avg_cpc': 5.5, 'traffic_weight': 0.08},
            'Organic Search': {'type': 'organic', 'conversion_rate': 0.06, 'avg_cpc': 0, 'traffic_weight': 0.15},
            'Email Marketing': {'type': 'email', 'conversion_rate': 0.08, 'avg_cpc': 0.1, 'traffic_weight': 0.10},
            'Social Media Organic': {'type': 'social', 'conversion_rate': 0.02, 'avg_cpc': 0, 'traffic_weight': 0.05},
            'Direct Traffic': {'type': 'direct', 'conversion_rate': 0.10, 'avg_cpc': 0, 'traffic_weight': 0.05},
        }

        # Customer behavior parameters
        self.avg_order_value = 150
        self.order_value_std = 50
        self.avg_customer_lifetime_months = 18
        self.repeat_purchase_rate = 0.35

    def generate_customer_id(self, index):
        """Generate a unique customer ID."""
        return f"CUST{str(index).zfill(6)}"

    def generate_order_id(self, customer_index, order_index):
        """Generate a unique order ID."""
        return f"ORD{str(customer_index).zfill(6)}{str(order_index).zfill(3)}"

    def generate_session_id(self):
        """Generate a unique session ID."""
        return ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))

    def generate_customer_journey(self, customer_id, first_purchase_date):
        """
        Generate a realistic customer journey with multiple touchpoints.
        Returns list of touchpoints leading to conversion.
        """
        # Number of touchpoints before conversion (1-7, weighted toward fewer)
        num_touchpoints = np.random.choice([1, 2, 3, 4, 5, 6, 7],
                                           p=[0.30, 0.25, 0.20, 0.12, 0.08, 0.03, 0.02])

        touchpoints = []
        channels_pool = list(self.channels.keys())
        channel_weights = [self.channels[ch]['traffic_weight'] for ch in channels_pool]

        # Generate journey over 0-60 days before purchase
        journey_length_days = random.randint(0, 60)
        journey_start = first_purchase_date - timedelta(days=journey_length_days)

        # First touchpoint (usually awareness channels)
        first_touch_channels = ['Google Ads', 'Facebook Ads', 'Organic Search', 'Social Media Organic']
        first_channel = random.choices(first_touch_channels,
                                       weights=[0.35, 0.30, 0.25, 0.10])[0]

        first_touch_date = journey_start + timedelta(days=random.randint(0, 3))

        touchpoints.append({
            'customer_id': customer_id,
            'session_id': self.generate_session_id(),
            'channel_name': first_channel,
            'touchpoint_date': first_touch_date,
            'touchpoint_position': 1,
            'days_since_first_touch': 0,
            'page_views': random.randint(1, 8),
            'time_spent_seconds': random.randint(30, 600)
        })

        # Subsequent touchpoints
        for i in range(1, num_touchpoints):
            # Later touchpoints tend toward conversion channels
            if i == num_touchpoints - 1:  # Last touchpoint
                last_touch_channels = ['Google Ads', 'Email Marketing', 'Direct Traffic', 'Organic Search']
                channel = random.choices(last_touch_channels,
                                         weights=[0.35, 0.25, 0.25, 0.15])[0]
            else:
                channel = random.choices(channels_pool, weights=channel_weights)[0]

            # Spread touchpoints across the journey
            days_from_start = int((journey_length_days * i) / num_touchpoints) + random.randint(0, 5)
            touchpoint_date = journey_start + timedelta(days=min(days_from_start, journey_length_days))

            touchpoints.append({
                'customer_id': customer_id,
                'session_id': self.generate_session_id(),
                'channel_name': channel,
                'touchpoint_date': touchpoint_date,
                'touchpoint_position': i + 1,
                'days_since_first_touch': (touchpoint_date - first_touch_date).days,
                'page_views': random.randint(1, 5),
                'time_spent_seconds': random.randint(60, 900)
            })

        return touchpoints, first_channel

    def generate_customers_and_orders(self):
        """Generate customers and their purchase history."""
        customers = []
        orders = []
        all_touchpoints = []

        for i in range(self.num_customers):
            customer_id = self.generate_customer_id(i)

            # First purchase date (weighted toward more recent)
            days_from_start = int(np.random.exponential(scale=180))
            days_from_start = min(days_from_start, len(self.date_range) - 1)
            first_purchase_date = self.start_date + timedelta(days=days_from_start)

            # Generate customer journey
            touchpoints, acquisition_channel = self.generate_customer_journey(customer_id, first_purchase_date)
            all_touchpoints.extend(touchpoints)

            # Generate first order
            order_value = max(10, np.random.normal(self.avg_order_value, self.order_value_std))
            order_cost = order_value * random.uniform(0.3, 0.5)  # COGS
            order_profit = order_value - order_cost

            order_id = self.generate_order_id(i, 0)
            orders.append({
                'order_id': order_id,
                'customer_id': customer_id,
                'order_date': first_purchase_date,
                'order_value': round(order_value, 2),
                'order_cost': round(order_cost, 2),
                'order_profit': round(order_profit, 2),
                'is_first_order': True
            })

            num_orders = 1
            total_revenue = order_value

            # Generate repeat purchases (35% of customers)
            if random.random() < self.repeat_purchase_rate:
                num_repeat_orders = np.random.choice([1, 2, 3, 4, 5],
                                                     p=[0.40, 0.30, 0.15, 0.10, 0.05])

                for j in range(num_repeat_orders):
                    # Repeat order 30-180 days after previous order
                    days_later = random.randint(30, 180)
                    order_date = first_purchase_date + timedelta(days=days_later * (j + 1))

                    if order_date > self.end_date:
                        break

                    order_value = max(10, np.random.normal(self.avg_order_value, self.order_value_std))
                    order_cost = order_value * random.uniform(0.3, 0.5)
                    order_profit = order_value - order_cost

                    order_id = self.generate_order_id(i, j + 1)
                    orders.append({
                        'order_id': order_id,
                        'customer_id': customer_id,
                        'order_date': order_date,
                        'order_value': round(order_value, 2),
                        'order_cost': round(order_cost, 2),
                        'order_profit': round(order_profit, 2),
                        'is_first_order': False
                    })

                    num_orders += 1
                    total_revenue += order_value

            # Calculate simple LTV (could be more sophisticated)
            ltv = total_revenue * random.uniform(1.2, 2.0)  # Project future value

            customers.append({
                'customer_id': customer_id,
                'first_purchase_date': first_purchase_date,
                'total_orders': num_orders,
                'total_revenue': round(total_revenue, 2),
                'customer_lifetime_value': round(ltv, 2),
                'acquisition_channel': acquisition_channel
            })

        return pd.DataFrame(customers), pd.DataFrame(orders), pd.DataFrame(all_touchpoints)

    def generate_marketing_spend(self):
        """Generate daily marketing spend by channel."""
        spend_data = []

        for date in self.date_range:
            for channel_name, channel_info in self.channels.items():
                if channel_info['type'] in ['paid', 'email']:
                    # Base daily spend with some variance
                    if channel_name == 'Google Ads':
                        base_spend = random.uniform(800, 1500)
                    elif channel_name == 'Facebook Ads':
                        base_spend = random.uniform(600, 1200)
                    elif channel_name == 'Instagram Ads':
                        base_spend = random.uniform(400, 800)
                    elif channel_name == 'LinkedIn Ads':
                        base_spend = random.uniform(300, 700)
                    elif channel_name == 'Email Marketing':
                        base_spend = random.uniform(50, 150)
                    else:
                        base_spend = random.uniform(100, 500)

                    # Add seasonality (higher spend toward year-end)
                    month = date.month
                    if month in [11, 12]:  # Black Friday, Holidays
                        base_spend *= 1.5
                    elif month in [1, 7]:  # New Year, Summer
                        base_spend *= 1.2

                    # Calculate clicks and impressions
                    cpc = channel_info['avg_cpc']
                    if cpc > 0:
                        clicks = int(base_spend / cpc)
                        impressions = int(clicks / random.uniform(0.02, 0.05))  # CTR 2-5%
                    else:
                        clicks = 0
                        impressions = 0

                    spend_data.append({
                        'channel_name': channel_name,
                        'spend_date': date,
                        'spend_amount': round(base_spend, 2),
                        'impressions': impressions,
                        'clicks': clicks,
                        'campaign_name': f"{channel_name.replace(' ', '_')}_Campaign"
                    })

        return pd.DataFrame(spend_data)

    def generate_all_data(self):
        """Generate all datasets."""
        print("Generating customers, orders, and touchpoints...")
        customers_df, orders_df, touchpoints_df = self.generate_customers_and_orders()

        print("Generating marketing spend data...")
        spend_df = self.generate_marketing_spend()

        return {
            'customers': customers_df,
            'orders': orders_df,
            'touchpoints': touchpoints_df,
            'marketing_spend': spend_df
        }


def main():
    """Main function to generate and save data."""
    print("Starting data generation...")
    print("=" * 80)

    # Initialize generator
    generator = MarketingDataGenerator(
        start_date='2023-01-01',
        end_date='2024-12-31',
        num_customers=5000
    )

    # Generate data
    data = generator.generate_all_data()

    # Create output directory
    import os
    output_dir = '../data/raw'
    os.makedirs(output_dir, exist_ok=True)

    # Save to CSV
    print("\nSaving data to CSV files...")
    for name, df in data.items():
        filepath = f"{output_dir}/{name}.csv"
        df.to_csv(filepath, index=False)
        print(f"✓ Saved {name}: {len(df):,} rows → {filepath}")

    # Print summary statistics
    print("\n" + "=" * 80)
    print("DATA GENERATION SUMMARY")
    print("=" * 80)

    print(f"\nCustomers: {len(data['customers']):,}")
    print(f"  - Total Revenue: ${data['customers']['total_revenue'].sum():,.2f}")
    print(f"  - Avg LTV: ${data['customers']['customer_lifetime_value'].mean():.2f}")
    print(f"  - Avg Orders per Customer: {data['customers']['total_orders'].mean():.2f}")

    print(f"\nOrders: {len(data['orders']):,}")
    print(f"  - Total Order Value: ${data['orders']['order_value'].sum():,.2f}")
    print(f"  - Avg Order Value: ${data['orders']['order_value'].mean():.2f}")
    print(f"  - First Orders: {data['orders']['is_first_order'].sum():,}")
    print(f"  - Repeat Orders: {(~data['orders']['is_first_order']).sum():,}")

    print(f"\nTouchpoints: {len(data['touchpoints']):,}")
    print(f"  - Avg Touchpoints per Customer: {len(data['touchpoints']) / len(data['customers']):.2f}")
    print("\nTouchpoints by Channel:")
    print(data['touchpoints']['channel_name'].value_counts())

    print(f"\nMarketing Spend: {len(data['marketing_spend']):,} records")
    print(f"  - Total Spend: ${data['marketing_spend']['spend_amount'].sum():,.2f}")
    print(f"  - Avg Daily Spend: ${data['marketing_spend']['spend_amount'].mean():.2f}")
    print("\nSpend by Channel:")
    channel_spend = data['marketing_spend'].groupby('channel_name')['spend_amount'].sum().sort_values(ascending=False)
    for channel, spend in channel_spend.items():
        print(f"  {channel}: ${spend:,.2f}")

    # Calculate preliminary metrics
    total_spend = data['marketing_spend']['spend_amount'].sum()
    total_revenue = data['customers']['total_revenue'].sum()
    num_customers = len(data['customers'])

    print("\n" + "=" * 80)
    print("PRELIMINARY METRICS")
    print("=" * 80)
    print(f"Overall CAC: ${total_spend / num_customers:.2f}")
    print(f"Overall LTV: ${data['customers']['customer_lifetime_value'].mean():.2f}")
    print(f"LTV:CAC Ratio: {data['customers']['customer_lifetime_value'].mean() / (total_spend / num_customers):.2f}:1")
    print(f"Overall ROAS: {total_revenue / total_spend:.2f}x")
    print(f"Overall Marketing ROI: {((total_revenue - total_spend) / total_spend * 100):.1f}%")

    print("\n" + "=" * 80)
    print("✓ Data generation complete!")
    print("=" * 80)


if __name__ == "__main__":
    main()
