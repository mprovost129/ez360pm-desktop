from pydantic_settings import BaseSettings
from platformdirs import user_data_dir
from pathlib import Path


class Settings(BaseSettings):
    app_name: str = "EZ360PM Desktop"
    org_name: str = "Provost Home Design"
    env: str = "development"

    @property
    def sqlite_path(self) -> Path:
        base = Path(user_data_dir(appname=self.app_name, appauthor=self.org_name))
        base.mkdir(parents=True, exist_ok=True)
        return base / "ez360pm.sqlite3"


settings = Settings()
