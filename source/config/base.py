from pydantic_settings import BaseSettings, SettingsConfigDict


class BaseConfig(BaseSettings):
    S3_ENDPOINT_URL: str
    S3_BUCKET_NAME: str
    S3_ACCESS_KEY: str
    S3_SECRET_KEY: str
    S3_ACCESS_KEY_PUBLIC: str
    S3_SECRET_KEY_PUBLIC: str
    MONGODB_CLIENT: str
    MONGODB_DATABASE: str
    MONGODB_USER_COLLECTION: str
    MONGODB_REPORT_COLLECTION: str
    MONGODB_CONNECTIONS_COLLECTION: str
    MONGODB_REPORT_VIEW: str
    URL_WEBHOOK: str
    CHANNEL_ID: str
    AVATAR_URL: str
    URL_REPORT_INGEST: str
    POSTGRE_NAME: str
    POSTGRE_HOST: str
    POSTGRE_PORT: int
    POSTGRE_USERNAME: str
    POSTGRE_PASSWORD: str
    POSTGRE_DATABASE: str
    POSTGRE_SCHEMA: str
    S3_ACCESS_KEY_DATALAKE: str
    S3_SECRET_KEY_DATALAKE: str
    S3_ENDPOINT_URL_DATALAKE: str

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")
