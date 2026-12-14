# Gemini needs to know which columns exist. 
# We should give it the actual table schemas rather than ask it to guess.

SCHEMA_CONTEXT = """
Available Gold tables:

1. product_intelligence_platform.gold.dim_product
   Purpose: Product attributes and product descriptions.
   Columns: article_id,
            product_code,
            prod_name,
            product_type_name,
            product_group_name,
            graphical_appearance_name,
            colour_group_name

2. product_intelligence_platform.gold.dim_customer
   Purpose: Customer attributes.
   Columns: customer_id,            
            age,
            club_member_status,   
            fashion_news_frequency,   
            FN, 
            Active, 
            postal_code,

3. product_intelligence_platform.gold.dim_date
   Purpose: Date dimension.
   Columns: full_date,
            date_key,
            year,
            quarter,
            month,
            month_name,
            day

4. product_intelligence_platform.gold.dim_sales_channel
   Purpose: Sales channel dimension.
   Columns: sales_channel_id,
            channel_name

5. product_intelligence_platform.gold.fact_transactions
   Purpose: Transaction-level product purchase records.
   Columns: customer_id,
            article_id,
            transaction_date,
            sales_channel_id,
            sales_amount,
            date_key

6. product_intelligence_platform.gold.product_performance
   Purpose: Aggregated product performance metrics.
   Columns: transaction_date,
            article_id,
            prod_name,
            product_type_name,
            product_group_name,
            sales_channel_id,
            units_sold

7. product_intelligence_platform.gold.customer_metrics
   Purpose: Aggregated customer purchase metrics.
   Columns: customer_id,
            purchase_frequency,
            total_spend,
            average_purchase_value,
            last_purchase_date,
            first_purchase_date,
            recency_days

8. product_intelligence_platform.gold.customer_segments
   Purpose: Customer segmentation results.
   Columns: customer_id,
            recency,
            frequency,
            monetary,
            segment_id

9. product_intelligence_platform.gold.customer_segment_profiles
   Purpose: Summary statistics for customer segments.
   Columns: segment_id,
            customer_count,
            avg_recency,
            avg_frequency,
            avg_monetary,
            median_monetary

# 10. product_intelligence_platform.gold.product_recommendations
#     Purpose: Recommended products for customers.
#     Columns: REPLACE_WITH_VERIFIED_COLUMNS

11. product_intelligence_platform.gold.daily_product_demand
    Purpose: Daily product demand history.
    Columns: article_id,
            t_dat,
            units_sold,
            daily_sales,
            unique_customers

12. product_intelligence_platform.gold.demand_forecast_evaluation
    Purpose: Historical actual-versus-predicted demand evaluation.
    Columns: article_id,
            forecast_date,
            actual_units,
            predicted_units,
            model_name
"""