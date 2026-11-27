from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite:///./print_models.db"
    faculty_number: str = "00"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def max_copies(self) -> int:
        digits = "".join(character for character in self.faculty_number if character.isdigit())
        return 50 + int(digits[-2:] or "00")


settings = Settings()
