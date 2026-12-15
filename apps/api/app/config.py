"""应用配置。"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # LLM
    llm_provider: str = "deepseek"
    llm_api_key: str = ""
    llm_model: str = "deepseek-chat"
    llm_temperature: float = 0.7

    # DB
    database_url: str = "sqlite:///./app.db"

    # CORS
    cors_origins: str = "http://localhost:3000"

    # B站
    bilibili_search_enabled: bool = True

    @property
    def cors_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def litellm_model(self) -> str:
        """映射为 LiteLLM 能识别的 model 字符串。"""
        return {
            "deepseek": f"deepseek/{self.llm_model}",
            "zhipu": f"zhipu/{self.llm_model}",
            "openai": f"openai/{self.llm_model}",
        }.get(self.llm_provider, self.llm_model)


settings = Settings()
