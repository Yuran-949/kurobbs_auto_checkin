import os
import re
from dataclasses import dataclass, field
from typing import List, Optional


class SettingsError(Exception):
    """Raised when required settings are missing or invalid."""


def parse_bool(value: str) -> bool:
    return str(value).strip().lower() in {"1", "true", "yes", "on"}


def load_tokens_from_env() -> List[str]:
    raw_values: List[str] = []
    raw_values.extend(re.split(r"[\n,;]+", os.getenv("TOKENS", "")))
    raw_values.append(os.getenv("TOKEN", ""))
    for index in range(2, 10):
        raw_values.append(os.getenv(f"TOKEN{index}", ""))

    tokens: List[str] = []
    seen = set()
    for raw_value in raw_values:
        token = raw_value.strip()
        if token and token not in seen:
            seen.add(token)
            tokens.append(token)
    return tokens


@dataclass
class Settings:
    token: str
    tokens: List[str] = field(default_factory=list)
    debug: bool = False
    bark_device_key: Optional[str] = None
    bark_server_url: Optional[str] = None
    server3_send_key: Optional[str] = None

    @classmethod
    def load(cls) -> "Settings":
        tokens = load_tokens_from_env()
        if not tokens:
            raise SettingsError("TOKEN is required but missing. Set TOKEN, TOKEN2, or TOKENS.")
        return cls(
            token=tokens[0],
            tokens=tokens,
            debug=parse_bool(os.getenv("DEBUG", "")),
            bark_device_key=os.getenv("BARK_DEVICE_KEY"),
            bark_server_url=os.getenv("BARK_SERVER_URL"),
            server3_send_key=os.getenv("SERVER3_SEND_KEY"),
        )

    def sensitive_values(self) -> List[str]:
        """Values that must be masked in logs."""
        values = [
            *self.tokens,
            self.bark_device_key,
            self.bark_server_url,
            self.server3_send_key,
        ]
        return [value for value in values if value]
