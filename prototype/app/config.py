import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    data_dir: Path
    max_photo_bytes: int = 10 * 1024 * 1024
    # FastAPI's /docs page loads its scripts from a public CDN, so it stays off
    # unless a developer asks for it.
    api_docs: bool = False

    @property
    def db_path(self) -> Path:
        return self.data_dir / "homie.db"

    @property
    def photo_dir(self) -> Path:
        return self.data_dir / "photos"


def load_settings() -> Settings:
    """Read settings from the environment. Nothing else in the app reads it."""
    return Settings(
        data_dir=Path(os.environ.get("HOMIE_DATA_DIR", "data")).resolve(),
        api_docs=os.environ.get("HOMIE_API_DOCS", "") == "1",
    )
