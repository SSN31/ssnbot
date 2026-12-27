"""Environment configuration for SSNBOT."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

DOTENV_PATH = Path(__file__).resolve().parent / ".env"

DEFAULT_STAFF_ROLE_NAMES = "staff,moderator,mod,admin,administrator,helper,owner"

THREAD_ENV_VARS = {
    "ban_settings": "BAN_SETTINGS_THREAD_ID",
    "rlc_fix": "FIX_THREAD_ID",
    "controls": "CONTROLS_THREAD_ID",
}


def load_dotenv(path: Path = DOTENV_PATH, environ: dict[str, str] | None = None) -> None:
    environ = os.environ if environ is None else environ
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in environ:
            environ[key] = value


def _parse_id(value: str, name: str) -> int:
    try:
        return int(value.strip())
    except ValueError as exc:
        raise ValueError(f"{name} must be a numeric Discord ID, got {value!r}") from exc


def _parse_id_set(value: str, name: str) -> frozenset[int]:
    return frozenset(_parse_id(part, name) for part in value.split(",") if part.strip())


def _parse_seconds(value: str, name: str, default: float) -> float:
    if not value.strip():
        return default
    try:
        seconds = float(value)
    except ValueError as exc:
        raise ValueError(f"{name} must be a number of seconds, got {value!r}") from exc
    if seconds < 0:
        raise ValueError(f"{name} cannot be negative")
    return seconds


def _parse_bool(value: str) -> bool:
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    token: str
    faq_channel_id: int | None
    thread_ids: dict[str, int]
    support_channel_ids: frozenset[int]
    staff_role_ids: frozenset[int]
    staff_role_names: frozenset[str]
    user_cooldown_seconds: float
    category_cooldown_seconds: float
    dry_run: bool

    @classmethod
    def from_env(cls, environ: dict[str, str] | None = None) -> Settings:
        environ = os.environ if environ is None else environ

        token = environ.get("DISCORD_TOKEN", "").strip()
        if not token:
            raise ValueError("DISCORD_TOKEN is required")

        faq_raw = environ.get("FAQ_CHANNEL_ID", "").strip()
        faq_channel_id = _parse_id(faq_raw, "FAQ_CHANNEL_ID") if faq_raw else None

        thread_ids: dict[str, int] = {}
        for key, var in THREAD_ENV_VARS.items():
            raw = environ.get(var, "").strip()
            if raw:
                thread_ids[key] = _parse_id(raw, var)

        role_names = environ.get("STAFF_ROLE_NAMES", DEFAULT_STAFF_ROLE_NAMES)

        return cls(
            token=token,
            faq_channel_id=faq_channel_id,
            thread_ids=thread_ids,
            support_channel_ids=_parse_id_set(environ.get("SUPPORT_CHANNEL_IDS", ""), "SUPPORT_CHANNEL_IDS"),
            staff_role_ids=_parse_id_set(environ.get("STAFF_ROLE_IDS", ""), "STAFF_ROLE_IDS"),
            staff_role_names=frozenset(name.strip().lower() for name in role_names.split(",") if name.strip()),
            user_cooldown_seconds=_parse_seconds(environ.get("USER_COOLDOWN_SECONDS", ""), "USER_COOLDOWN_SECONDS", 600),
            category_cooldown_seconds=_parse_seconds(
                environ.get("CATEGORY_COOLDOWN_SECONDS", ""), "CATEGORY_COOLDOWN_SECONDS", 30
            ),
            dry_run=_parse_bool(environ.get("DRY_RUN", "")),
        )
