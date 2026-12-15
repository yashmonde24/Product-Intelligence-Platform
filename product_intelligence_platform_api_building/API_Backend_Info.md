Here, We'll expose customer segmentation, product recommendations and demand forecasts through API endpoints, with request validation and consistent response schemas. 

Here, We'll also make sure the API reads saved model artifacts or Gold tables instead of retraining models for every request.

The API will connect to Databricks Gold tables and return precomputed results. It will not train models when someone sends a request.

Our first API will support:
- Customer segmentation lookup.
- Product recommendations for a customer.
- Product demand evaluation results.
The forecasting table currently contains historical test predictions, not future forecasts. We'll keep that distinction clear in the API.

This keeps configuration, database access, validation and API endpoints separate.