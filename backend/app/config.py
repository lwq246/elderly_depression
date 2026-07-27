from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # Chat LLM: openrouter | openai | huggingface
    llm_provider: str = "huggingface"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    whisper_model: str = "whisper-1"
    whisper_language: str = ""
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    use_openrouter: bool = True

    # Hugging Face Inference API (cloud — no local model download)
    # Qwen2.5-14B is often unavailable on the router; 7B is widely supported.
    huggingface_model: str = "Qwen/Qwen2.5-7B-Instruct"
    huggingface_token: str = ""
    huggingface_provider: str = "auto"

    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Locale: en-AU | en-SG
    locale: str = "en-AU"
    max_context_turn_pairs: int = 8

    @property
    def api_key(self) -> str:
        return self.openai_api_key

    @property
    def uses_huggingface(self) -> bool:
        return self.llm_provider.lower() == "huggingface"

    @property
    def uses_openrouter(self) -> bool:
        if self.uses_huggingface:
            return False
        return self.use_openrouter or self.api_key.startswith("sk-or-")

    @property
    def chat_model(self) -> str:
        if self.uses_huggingface:
            return self.huggingface_model
        model = self.openai_model
        if self.uses_openrouter and "/" not in model:
            return f"openai/{model}"
        return model

    @property
    def transcription_model(self) -> str:
        model = self.whisper_model
        uses_or = self.use_openrouter or self.api_key.startswith("sk-or-")
        if uses_or and "/" not in model:
            if model in {"whisper-1", "whisper-large-v3"}:
                return "openai/whisper-large-v3"
            return f"openai/{model}"
        return model

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
