# Pydantic will validate the structure and types of API responses.

from datetime import date
from pydantic import BaseModel, Field, field_validator

def _stringify_id(value):
    return str(value) if value is not None else value

class CustomerSegmentResponse(BaseModel):
    customer_id: str
    segment_id: int
    recency: int
    frequency: int
    monetary: float

class ProductRecommendation(BaseModel):
    article_id: str
    prod_name: str | None = None
    product_type_name: str | None = None
    recommendation_score: float
    recommendation_rank: int

    _coerce_article_id = field_validator("article_id", mode="before")(_stringify_id)
    
class RecommendationResponse(BaseModel):
    customer_id: str
    recommendations: list[ProductRecommendation]

class DemandEvaluationResponse(BaseModel):
    article_id: str
    forecast_date: date
    actual_units: int
    predicted_units: float
    model_name: str

    _coerce_article_id = field_validator("article_id", mode="before")(_stringify_id)