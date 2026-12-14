# Customer Segmentation Endpoint

from fastapi import APIRouter, HTTPException

from app.services.database import fetch_all
from app.schemas.response import CustomerSegmentResponse

router = APIRouter(
    prefix="/customers",
    tags=["Customers"]
)

@router.get("/{customer_id}/segment", response_model=CustomerSegmentResponse)
def get_customer_segment(customer_id: str):

    query = """
        SELECT
            customer_id,
            segment_id,
            recency,
            frequency,
            monetary
        FROM product_intelligence_platform.gold.customer_segments
        WHERE customer_id = ?
        LIMIT 1
    """

    rows = fetch_all(query, [customer_id])

    if not rows:
        raise HTTPException(status_code=404, detail="Customer segment not found")
    
    return rows[0] # return dict with selected column with its value