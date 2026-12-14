from datetime import date, datetime
from decimal import Decimal
from app.rate_limiter import limiter
from fastapi import APIRouter, HTTPException, Request, Depends
from app.security import verify_api_key
from app.schemas.schema_check_assistant import (AssistantRequest, AssistantResponse,)
from app.services.gemini_service import GeminiSQLService
from app.services.schema_context import SCHEMA_CONTEXT
from app.services.sql_validator import (
    SQLValidationError,
    validate_and_limit_sql,
)
from app.services.database import (
    fetch_all,
    DatabaseExecutionError,
    ResultLimitExceeded,
)
import logging

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/assistant",
    tags=["AI Data Assistant"],
    dependencies=[Depends(verify_api_key)], # This protects every endpoint registered on this router
)

gemini_service = GeminiSQLService()

def serialize_value(value):
    """Convert database values into JSON-compatible values."""

    if isinstance(value, (date, datetime)):
        return value.isoformat()

    if isinstance(value, Decimal):
        return float(value)

    return value

def serialize_rows(rows: list[dict]) -> list[dict]:
    return [
        {
            key: serialize_value(value)
            for key, value in row.items()
        }
        for row in rows
    ]

@router.post(
    "/ask",
    response_model=AssistantResponse,
)
# This limit allows ten assistant requests per minute per client IP address. 
# It applies to the AI endpoint, not other API endpoints.
@limiter.limit("10/minute")
def ask_assistant(request: Request,  assistant_request: AssistantRequest,) -> AssistantResponse:
    try:
        # 1. Generate SQL
        generated_sql = gemini_service.generate_sql(
            question=assistant_request.question,
            schema_context=SCHEMA_CONTEXT,
            history=[
                turn.model_dump()
                for turn in assistant_request.history
            ],
        )

        # 2. Validate SQL
        validated_sql = validate_and_limit_sql(
            generated_sql
        )

        # 3. Execute validated SQL
        rows = fetch_all(validated_sql)

        # 4. Convert database values to JSON-compatible values
        clean_rows = serialize_rows(rows)

    except ResultLimitExceeded as error:
        raise HTTPException(
            status_code=413,
            detail=str(error),
        ) from error

    except DatabaseExecutionError as error:
        raise HTTPException(
            status_code=502,
            detail="The database query could not be completed.",
        ) from error

    except SQLValidationError as error:
        raise HTTPException(
            status_code=400,
            detail=f"Generated SQL was rejected: {error}",
        ) from error

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        ) from error

    # This records the traceback on the backend without exposing internal details to the user.
    except Exception:
        logger.exception("AI assistant request failed.")

        raise HTTPException(
            status_code=500,
            detail="The assistant could not process this question.",
        )

    
    # 5. Generate a business explanation.
    # A failed explanation should not discard successful query results.
    try:
        answer = gemini_service.generate_business_explanation(
            question=assistant_request.question,
            sql=validated_sql,
            rows=clean_rows,
        )
    except Exception:
        logger.exception("Business explanation generation failed.")
        answer = (
            "The query completed successfully. "
            "The business explanation service was unavailable."
        )

    return AssistantResponse(
        question=assistant_request.question,
        sql=validated_sql,
        answer=answer,
        rows=clean_rows,
        row_count=len(clean_rows),
        message="Query completed successfully.",
    )