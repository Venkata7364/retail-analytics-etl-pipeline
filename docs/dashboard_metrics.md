# Dashboard Metrics

Connect Power BI or Tableau to the `RETAIL_DB.ANALYTICS` schema in Snowflake.

Recommended dashboard pages:

1. Executive Sales Overview
   - Revenue
   - Orders
   - Units sold
   - Estimated margin
   - Revenue by day

2. Product Performance
   - Top products by revenue
   - Units sold by category
   - Estimated margin by brand

3. Customer Insights
   - Repeat customer count
   - Lifetime revenue by customer
   - Customers by region

4. Regional Trends
   - Revenue by region
   - Orders by region
   - Customers by region

Primary Snowflake tables:

- `ANALYTICS.FACT_SALES`
- `ANALYTICS.DAILY_REVENUE`
- `ANALYTICS.PRODUCT_PERFORMANCE`
- `ANALYTICS.REGION_SALES`
- `ANALYTICS.CUSTOMER_INSIGHTS`
