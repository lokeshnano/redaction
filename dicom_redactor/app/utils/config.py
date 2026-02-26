import yaml
from pathlib import Path
from typing import Any, Dict, Optional


class Config:
    _config: Optional[Dict] = None

    @classmethod
    def load(cls, config_path: str = "config.yaml") -> Dict:
        if cls._config is not None:
            return cls._config

        path = Path(config_path)

        if not path.exists():
            raise FileNotFoundError(f"Config file not found: {config_path}")

        with open(path, "r") as f:
            cls._config = yaml.safe_load(f)

        return cls._config

    @classmethod
    def get(cls, key: str, default: Any = None) -> Any:
        if cls._config is None:
            cls.load()

        keys = key.split(".")
        value = cls._config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    @classmethod
    def get_section(cls, section: str) -> Dict:
        if cls._config is None:
            cls.load()
        return cls._config.get(section, {})

    @classmethod
    def reload(cls, config_path: str = "config.yaml"):
        cls._config = None
        return cls.load(config_path)
