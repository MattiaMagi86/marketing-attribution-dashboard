"""
Marketing Attribution Models

Implements various attribution models to assign credit to marketing touchpoints:
- Last-Click Attribution
- First-Click Attribution
- Linear Attribution
- Time-Decay Attribution
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Tuple


class AttributionModels:
    """
    Class containing various attribution model implementations.
    """

    def __init__(self, touchpoints_df: pd.DataFrame, orders_df: pd.DataFrame):
        """
        Initialize with touchpoints and orders data.

        Args:
            touchpoints_df: DataFrame with customer touchpoints
            orders_df: DataFrame with order information
        """
        self.touchpoints_df = touchpoints_df.copy()
        self.orders_df = orders_df.copy()

        # Ensure datetime columns
        self.touchpoints_df['touchpoint_date'] = pd.to_datetime(self.touchpoints_df['touchpoint_date'])
        self.orders_df['order_date'] = pd.to_datetime(self.orders_df['order_date'])

    def last_click_attribution(self) -> pd.DataFrame:
        """
        Last-Click Attribution: 100% credit to the last touchpoint before conversion.

        Returns:
            DataFrame with attribution results
        """
        attribution_results = []

        for _, order in self.orders_df.iterrows():
            customer_id = order['customer_id']
            order_date = order['order_date']
            order_value = order['order_value']

            # Get all touchpoints before this order
            customer_touchpoints = self.touchpoints_df[
                (self.touchpoints_df['customer_id'] == customer_id) &
                (self.touchpoints_df['touchpoint_date'] <= order_date)
            ].sort_values('touchpoint_date')

            if len(customer_touchpoints) > 0:
                # Last touchpoint gets 100% credit
                last_touchpoint = customer_touchpoints.iloc[-1]

                attribution_results.append({
                    'customer_id': customer_id,
                    'order_id': order['order_id'],
                    'channel_name': last_touchpoint['channel_name'],
                    'attribution_model': 'last_click',
                    'attribution_credit': 1.0,
                    'revenue_credit': order_value
                })

        return pd.DataFrame(attribution_results)

    def first_click_attribution(self) -> pd.DataFrame:
        """
        First-Click Attribution: 100% credit to the first touchpoint.

        Returns:
            DataFrame with attribution results
        """
        attribution_results = []

        for _, order in self.orders_df.iterrows():
            customer_id = order['customer_id']
            order_date = order['order_date']
            order_value = order['order_value']

            # Get all touchpoints before this order
            customer_touchpoints = self.touchpoints_df[
                (self.touchpoints_df['customer_id'] == customer_id) &
                (self.touchpoints_df['touchpoint_date'] <= order_date)
            ].sort_values('touchpoint_date')

            if len(customer_touchpoints) > 0:
                # First touchpoint gets 100% credit
                first_touchpoint = customer_touchpoints.iloc[0]

                attribution_results.append({
                    'customer_id': customer_id,
                    'order_id': order['order_id'],
                    'channel_name': first_touchpoint['channel_name'],
                    'attribution_model': 'first_click',
                    'attribution_credit': 1.0,
                    'revenue_credit': order_value
                })

        return pd.DataFrame(attribution_results)

    def linear_attribution(self) -> pd.DataFrame:
        """
        Linear Attribution: Equal credit distributed across all touchpoints.

        Returns:
            DataFrame with attribution results
        """
        attribution_results = []

        for _, order in self.orders_df.iterrows():
            customer_id = order['customer_id']
            order_date = order['order_date']
            order_value = order['order_value']

            # Get all touchpoints before this order
            customer_touchpoints = self.touchpoints_df[
                (self.touchpoints_df['customer_id'] == customer_id) &
                (self.touchpoints_df['touchpoint_date'] <= order_date)
            ].sort_values('touchpoint_date')

            if len(customer_touchpoints) > 0:
                num_touchpoints = len(customer_touchpoints)
                credit_per_touchpoint = 1.0 / num_touchpoints
                revenue_per_touchpoint = order_value / num_touchpoints

                # Distribute credit equally
                for _, touchpoint in customer_touchpoints.iterrows():
                    attribution_results.append({
                        'customer_id': customer_id,
                        'order_id': order['order_id'],
                        'channel_name': touchpoint['channel_name'],
                        'attribution_model': 'linear',
                        'attribution_credit': credit_per_touchpoint,
                        'revenue_credit': revenue_per_touchpoint
                    })

        return pd.DataFrame(attribution_results)

    def time_decay_attribution(self, half_life_days: int = 7) -> pd.DataFrame:
        """
        Time-Decay Attribution: More credit to recent touchpoints using exponential decay.

        Args:
            half_life_days: Number of days for credit to decay by half

        Returns:
            DataFrame with attribution results
        """
        attribution_results = []

        for _, order in self.orders_df.iterrows():
            customer_id = order['customer_id']
            order_date = order['order_date']
            order_value = order['order_value']

            # Get all touchpoints before this order
            customer_touchpoints = self.touchpoints_df[
                (self.touchpoints_df['customer_id'] == customer_id) &
                (self.touchpoints_df['touchpoint_date'] <= order_date)
            ].sort_values('touchpoint_date')

            if len(customer_touchpoints) > 0:
                # Calculate days from each touchpoint to conversion
                customer_touchpoints = customer_touchpoints.copy()
                customer_touchpoints['days_to_conversion'] = (
                    order_date - customer_touchpoints['touchpoint_date']
                ).dt.days

                # Calculate exponential decay weights
                decay_constant = np.log(2) / half_life_days
                customer_touchpoints['weight'] = np.exp(
                    -decay_constant * customer_touchpoints['days_to_conversion']
                )

                # Normalize weights to sum to 1
                total_weight = customer_touchpoints['weight'].sum()
                customer_touchpoints['credit'] = customer_touchpoints['weight'] / total_weight

                # Assign credit
                for _, touchpoint in customer_touchpoints.iterrows():
                    attribution_results.append({
                        'customer_id': customer_id,
                        'order_id': order['order_id'],
                        'channel_name': touchpoint['channel_name'],
                        'attribution_model': 'time_decay',
                        'attribution_credit': touchpoint['credit'],
                        'revenue_credit': touchpoint['credit'] * order_value
                    })

        return pd.DataFrame(attribution_results)

    def position_based_attribution(self, first_credit: float = 0.4,
                                   last_credit: float = 0.4) -> pd.DataFrame:
        """
        Position-Based (U-Shaped) Attribution: 40% to first, 40% to last, 20% to middle.

        Args:
            first_credit: Credit for first touchpoint (default 0.4)
            last_credit: Credit for last touchpoint (default 0.4)

        Returns:
            DataFrame with attribution results
        """
        attribution_results = []
        middle_credit = 1.0 - first_credit - last_credit

        for _, order in self.orders_df.iterrows():
            customer_id = order['customer_id']
            order_date = order['order_date']
            order_value = order['order_value']

            # Get all touchpoints before this order
            customer_touchpoints = self.touchpoints_df[
                (self.touchpoints_df['customer_id'] == customer_id) &
                (self.touchpoints_df['touchpoint_date'] <= order_date)
            ].sort_values('touchpoint_date')

            if len(customer_touchpoints) == 0:
                continue

            num_touchpoints = len(customer_touchpoints)

            if num_touchpoints == 1:
                # Only one touchpoint gets all credit
                touchpoint = customer_touchpoints.iloc[0]
                attribution_results.append({
                    'customer_id': customer_id,
                    'order_id': order['order_id'],
                    'channel_name': touchpoint['channel_name'],
                    'attribution_model': 'position_based',
                    'attribution_credit': 1.0,
                    'revenue_credit': order_value
                })

            elif num_touchpoints == 2:
                # First gets first_credit, last gets last_credit
                for idx, touchpoint in customer_touchpoints.iterrows():
                    if touchpoint.name == customer_touchpoints.index[0]:
                        credit = first_credit + (middle_credit / 2)
                    else:
                        credit = last_credit + (middle_credit / 2)

                    attribution_results.append({
                        'customer_id': customer_id,
                        'order_id': order['order_id'],
                        'channel_name': touchpoint['channel_name'],
                        'attribution_model': 'position_based',
                        'attribution_credit': credit,
                        'revenue_credit': credit * order_value
                    })

            else:
                # First and last get their credits, middle touchpoints share the rest
                middle_touchpoints = num_touchpoints - 2
                credit_per_middle = middle_credit / middle_touchpoints if middle_touchpoints > 0 else 0

                for i, (idx, touchpoint) in enumerate(customer_touchpoints.iterrows()):
                    if i == 0:
                        credit = first_credit
                    elif i == num_touchpoints - 1:
                        credit = last_credit
                    else:
                        credit = credit_per_middle

                    attribution_results.append({
                        'customer_id': customer_id,
                        'order_id': order['order_id'],
                        'channel_name': touchpoint['channel_name'],
                        'attribution_model': 'position_based',
                        'attribution_credit': credit,
                        'revenue_credit': credit * order_value
                    })

        return pd.DataFrame(attribution_results)

    def generate_all_attributions(self) -> pd.DataFrame:
        """
        Generate attribution results for all models.

        Returns:
            Combined DataFrame with all attribution models
        """
        print("Calculating Last-Click Attribution...")
        last_click = self.last_click_attribution()

        print("Calculating First-Click Attribution...")
        first_click = self.first_click_attribution()

        print("Calculating Linear Attribution...")
        linear = self.linear_attribution()

        print("Calculating Time-Decay Attribution...")
        time_decay = self.time_decay_attribution()

        print("Calculating Position-Based Attribution...")
        position_based = self.position_based_attribution()

        # Combine all results
        all_attributions = pd.concat([
            last_click,
            first_click,
            linear,
            time_decay,
            position_based
        ], ignore_index=True)

        return all_attributions

    def compare_models(self, attribution_df: pd.DataFrame) -> pd.DataFrame:
        """
        Compare revenue attribution across different models by channel.

        Args:
            attribution_df: DataFrame with attribution results

        Returns:
            Comparison DataFrame
        """
        comparison = attribution_df.groupby(
            ['attribution_model', 'channel_name']
        )['revenue_credit'].sum().reset_index()

        comparison_pivot = comparison.pivot(
            index='channel_name',
            columns='attribution_model',
            values='revenue_credit'
        ).fillna(0)

        # Calculate variance across models
        comparison_pivot['model_variance'] = comparison_pivot.var(axis=1)
        comparison_pivot['coefficient_of_variation'] = (
            comparison_pivot.std(axis=1) / comparison_pivot.mean(axis=1) * 100
        )

        # Add total column
        comparison_pivot['total_revenue'] = comparison_pivot[
            [col for col in comparison_pivot.columns if col not in ['model_variance', 'coefficient_of_variation']]
        ].mean(axis=1)

        return comparison_pivot.sort_values('total_revenue', ascending=False)


def calculate_channel_metrics(attribution_df: pd.DataFrame,
                              spend_df: pd.DataFrame,
                              attribution_model: str = 'linear') -> pd.DataFrame:
    """
    Calculate CAC, ROAS, and ROI by channel for a specific attribution model.

    Args:
        attribution_df: Attribution results DataFrame
        spend_df: Marketing spend DataFrame
        attribution_model: Which attribution model to use

    Returns:
        DataFrame with channel metrics
    """
    # Filter to specific attribution model
    model_attribution = attribution_df[
        attribution_df['attribution_model'] == attribution_model
    ]

    # Aggregate revenue by channel
    channel_revenue = model_attribution.groupby('channel_name').agg({
        'revenue_credit': 'sum',
        'customer_id': 'nunique'  # Unique customers
    }).reset_index()
    channel_revenue.columns = ['channel_name', 'attributed_revenue', 'customers']

    # Aggregate spend by channel
    channel_spend = spend_df.groupby('channel_name').agg({
        'spend_amount': 'sum',
        'clicks': 'sum',
        'impressions': 'sum'
    }).reset_index()

    # Merge revenue and spend
    metrics = pd.merge(channel_revenue, channel_spend, on='channel_name', how='outer').fillna(0)

    # Calculate metrics
    metrics['cac'] = metrics.apply(
        lambda row: row['spend_amount'] / row['customers'] if row['customers'] > 0 else 0,
        axis=1
    )

    metrics['roas'] = metrics.apply(
        lambda row: row['attributed_revenue'] / row['spend_amount'] if row['spend_amount'] > 0 else 0,
        axis=1
    )

    metrics['roi_percent'] = metrics.apply(
        lambda row: ((row['attributed_revenue'] - row['spend_amount']) / row['spend_amount'] * 100)
        if row['spend_amount'] > 0 else 0,
        axis=1
    )

    metrics['cpc'] = metrics.apply(
        lambda row: row['spend_amount'] / row['clicks'] if row['clicks'] > 0 else 0,
        axis=1
    )

    metrics['ctr_percent'] = metrics.apply(
        lambda row: (row['clicks'] / row['impressions'] * 100) if row['impressions'] > 0 else 0,
        axis=1
    )

    metrics['profit'] = metrics['attributed_revenue'] - metrics['spend_amount']

    return metrics.sort_values('attributed_revenue', ascending=False)


if __name__ == "__main__":
    # Example usage
    print("Attribution Models module loaded successfully.")
    print("Available models:")
    print("  - Last-Click Attribution")
    print("  - First-Click Attribution")
    print("  - Linear Attribution")
    print("  - Time-Decay Attribution")
    print("  - Position-Based (U-Shaped) Attribution")
