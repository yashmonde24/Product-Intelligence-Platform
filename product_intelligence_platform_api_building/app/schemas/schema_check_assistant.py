# Pydantic checks the user's input before the request reaches Gemini. 
# It also defines a consistent response format for Streamlit.
from typing import Any

from pydantic import BaseModel, Field

from typing import Any, Literal

class ConversationTurn(BaseModel):
    role: Literal["user", "assistant"]

    content: str = Field(
        ...,
        min_length=1,
        max_length=1500,
    )

class AssistantRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=5,
        max_length=500,
    )

    history: list[ConversationTurn] = Field(
        default_factory=list,
        max_length=6,
    )

class AssistantResponse(BaseModel):
    question: str
    sql: str
    answer: str
    rows: list[dict[str, Any]]
    row_count: int
    message: str