# from pydantic_settings import BaseSettings, SettingsConfigDict

# class Settings(BaseSettings):

#     # Databricks configuration
#     databricks_server_hostname: str
#     databricks_http_path: str
#     databricks_access_token: str

#     # Gemini configuration
#     gemini_api_key: str
#     gemini_model: str

#     model_config = SettingsConfigDict(
#         env_file=".env",
#         env_file_encoding="utf-8",
#         extra="ignore"
#     )

# settings = Settings()
# These settings give us a central place to adjust limits without changing application logic.
# New 
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Databricks configuration
    databricks_server_hostname: str
    databricks_http_path: str
    databricks_access_token: str

    # Gemini configuration
    gemini_api_key: str
    gemini_model: str

    # hardening db protection 
    database_connection_timeout: int = 15
    database_query_timeout: int = 30
    max_result_rows: int = 500
    max_response_bytes: int = 1_000_000

    # shared api_key
    api_secret_key : str

    # Server request timeout ceiling (seconds)
    request_timeout_seconds: float = 60.0

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()