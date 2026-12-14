"""
We'll use a connection per request for this initial version. 
Later, if traffic increases, we can add connection reuse and pooling.
The service centralizes database access. 
The API routers won't need to create their own connections.
"""

# This fetches at most 501 rows to detect an overflow and returns no partial result if the limit is exceeded. 
# The byte-size check happens after fetching those rows.

from contextlib import contextmanager

import json
import logging
from datetime import date, datetime
from decimal import Decimal

import databricks.sql

from app.config import settings

logger = logging.getLogger(__name__)

class DatabaseExecutionError(RuntimeError):
    """Raised when a Databricks query cannot be completed."""

class ResultLimitExceeded(RuntimeError):
    """Raised when a query returns more data than the API allows."""

def _json_default(value):
    if isinstance(value, (date, datetime)):
        return value.isoformat()

    if isinstance(value, Decimal):
        return float(value)

    raise TypeError(f"Unsupported result type: {type(value).__name__}")

def fetch_all(query: str) -> list[dict]:
    """
    Execute a validated query and return a bounded list of dictionaries.

    The query must be validated before this function is called.
    """

    connection = None
    cursor = None

    try:
        connection = databricks.sql.connect(
            server_hostname=settings.databricks_server_hostname,
            http_path=settings.databricks_http_path,
            access_token=settings.databricks_access_token,
            http_timeout=settings.database_connection_timeout,
        )

        cursor = connection.cursor()
        cursor.execute(query)

        if cursor.description is None:
            raise DatabaseExecutionError(
                "The statement did not return a result set."
            )

        columns = [column[0] for column in cursor.description]

        records = cursor.fetchmany(
            settings.max_result_rows + 1
        )

        if len(records) > settings.max_result_rows:
            raise ResultLimitExceeded(
                "The query returned more rows than the API allows."
            )

        rows = [
            dict(zip(columns, record))
            for record in records
        ]

        response_size = len(
            json.dumps(
                rows,
                default=_json_default,
                ensure_ascii=False,
            ).encode("utf-8")
        )

        if response_size > settings.max_response_bytes:
            raise ResultLimitExceeded(
                "The query result is too large to return."
            )

        return rows

    except (ResultLimitExceeded, DatabaseExecutionError):
        raise

    except Exception as exc:
        logger.exception("Databricks query execution failed.")
        raise DatabaseExecutionError(
            "Unable to execute the database query."
        ) from exc

    finally:
        if cursor is not None:
            try:
                cursor.close()
            except Exception:
                logger.warning("Could not close Databricks cursor.")

        if connection is not None:
            try:
                connection.close()
            except Exception:
                logger.warning("Could not close Databricks connection.")