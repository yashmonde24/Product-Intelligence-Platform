# Demand Evaluation Endpoints : 
# This endpoint returns historical test predictions so the dashboard can compare actual and predicted demand.

from fastapi import APIRouter, HTTPException, Query

from app.services.database import fetch_all
from app.schemas.response import DemandEvaluationResponse

router = APIRouter(
    prefix="/forecasting",
    tags=["Demand Forecasting"]
)

@router.get("/products/{article_id}/evaluation", response_model=list[DemandEvaluationResponse])
def get_demand_evaluation(article_id: str, limit: int = Query(default=28, ge=1, le=90)):

    query = """
        SELECT
            article_id,
            forecast_date,
            actual_units,
            predicted_units,
            model_name
        FROM product_intelligence_platform.gold.demand_forecast_evaluation
        WHERE article_id = ?
        ORDER BY forecast_date DESC
        LIMIT ?
    """

    rows = fetch_all(query, [article_id, limit])

    if not rows:
        raise HTTPException(status_code=404, detail="Demand evaluation data not found")

    return rows