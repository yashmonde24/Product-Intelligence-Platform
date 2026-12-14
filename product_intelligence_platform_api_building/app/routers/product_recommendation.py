# Product Recommendation Endpoint 
# The limit parameter is validated by FastAPI. 
# SQL parameters are used for the customer ID and row limit rather than building SQL through string interpolation.
from fastapi import APIRouter, HTTPException, Query

from app.services.database import fetch_all
from app.schemas.response import RecommendationResponse

router = APIRouter(
    prefix="/recommendations",
    tags=["Recommendations"]
)

@router.get("/{customer_id}",response_model=RecommendationResponse)
def get_recommendations(customer_id: str, limit: int = Query(default=10, ge=1, le=20)):

    query = """
        SELECT
            customer_id,
            article_id,
            prod_name,
            product_type_name,
            recommendation_score,
            recommendation_rank
        FROM product_recommendation_platform.gold.product_recommendations
        WHERE customer_id = ?
        ORDER BY recommendation_rank
        LIMIT ?
    """

    rows = fetch_all(query, [customer_id, limit])

    if not rows:
        raise HTTPException(status_code=404, detail="No recommendations found")

    return {
        "customer_id": customer_id,
        "recommendations": rows
    }