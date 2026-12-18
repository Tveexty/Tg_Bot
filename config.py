from __future__ import annotations

import hashlib
import hmac
import os
import re
from dataclasses import dataclass
from datetime import date, datetime, time
from pathlib import Path
from typing import Literal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

_WEBHOOK_SECRET_RE = re.compile(r"^[A-Za-z0-9_-]{1,256}$")

# Администраторы по умолчанию (дополняются значениями из переменной окружения ADMIN_IDS)
DEFAULT_ADMIN_IDS: frozenset[int] = frozenset({9213284184, 9211827631})


def _parse_allowed_hosts(raw: str) -> frozenset[str]:
    hosts: set[str] = set()
    for part in re.split(r"[,;\s]+", raw or ""):
        cleaned = part.strip().lower().removeprefix("https://").removeprefix("http://").rstrip("/")
        if cleaned and ":" not in cleaned:
            hosts.add(cleaned)
    return frozenset(hosts)


def _parse_admin_ids(raw: str) -> frozenset[int]:
    ids: set[int] = set()
    for part in re.split(r"[,;\s]+", raw):
        cleaned = part.strip()
        if not cleaned:
            continue
        try:
            ids.add(int(cleaned))
        except ValueError as exc:
            raise ValueError(
                f"Некорректный ADMIN_IDS в .env: '{cleaned}' не является целым числом."
            ) from exc
    return frozenset(ids)


def _parse_hhmm(raw: str, env_name: str) -> time:
    try:
        parts = raw.strip().split(":")
        if len(parts) != 2:
            raise ValueError
        return time(hour=int(parts[0]), minute=int(parts[1]))
    except ValueError as exc:
        raise ValueError(
            f"Некорректное время {env_name}='{raw}' в .env. Ожидается формат HH:MM."
        ) from exc


def _parse_int(raw: str, env_name: str, minimum: int = 0) -> int:
    try:
        value = int(raw.strip())
    except ValueError as exc:
        raise ValueError(
            f"Некорректное значение {env_name}='{raw}' в .env. Ожидается целое число."
        ) from exc
    if value < minimum:
        raise ValueError(f"Значение {env_name} должно быть >= {minimum}.")
    return value


def _parse_optional_port(raw: str | None, env_name: str = "PORT") -> int | None:
    if raw is None or not raw.strip():
        return None
    port = _parse_int(raw, env_name, minimum=1)
    if port > 65535:
        raise ValueError(f"Значение {env_name} должно быть в диапазоне 1..65535.")
    return port


def _parse_optional_bool(raw: str | None, env_name: str) -> bool | None:
    if raw is None or not raw.strip():
        return None
    normalized = raw.strip().lower()
    if normalized in ("1", "true", "yes", "on"):
        return True
    if normalized in ("0", "false", "no", "off"):
        return False
    raise ValueError(
        f"Некорректное значение {env_name}='{raw}'. Используйте true/false или 1/0."
    )


def _parse_bot_mode(raw: str) -> Literal["auto", "webhook", "polling"]:
    normalized = raw.strip().lower() or "auto"
    if normalized not in ("auto", "webhook", "polling"):
        raise ValueError(
            f"Некорректный BOT_MODE='{raw}'. Допустимые значения: auto, webhook, polling."
        )
    return normalized  # type: ignore[return-value]


_RUNTIME_PUBLIC_BASE_URL: str | None = None


def set_runtime_public_base_url(url: str | None) -> None:
    """Устанавливает публичный HTTPS базовый URL в рантайме (из SQLite, /seturl или заголовка Host)."""
    global _RUNTIME_PUBLIC_BASE_URL
    normalized = _normalize_public_url(url)
    _RUNTIME_PUBLIC_BASE_URL = (
        normalized if (normalized and normalized.startswith("https://")) else None
    )


def get_runtime_public_base_url() -> str | None:
    return _RUNTIME_PUBLIC_BASE_URL


_BARE_DOMAIN_RE = re.compile(
    r"^[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?)+$"
)


def _normalize_public_url(raw: str | None) -> str | None:
    if not raw:
        return None
    cleaned = raw.strip().strip('"').strip("'").rstrip("/")
    if not cleaned:
        return None
    if cleaned.startswith(("https://", "http://")):
        return cleaned
    # Если пользователь указал голый домен (например mybot.apps.bot-hosting.cloud),
    # автоматически добавляем https://
    if _BARE_DOMAIN_RE.match(cleaned):
        return f"https://{cleaned}"
    raise ValueError(
        f"Некорректный URL '{cleaned}'. Укажите адрес вида https://your-bot.apps.bot-hosting.cloud."
    )


def _normalize_webhook_base_url(raw: str | None) -> str | None:
    return _normalize_public_url(raw)


def _normalize_webhook_path(raw: str) -> str:
    cleaned = raw.strip() or "/webhook"
    if not cleaned.startswith("/"):
        cleaned = f"/{cleaned}"
    return cleaned


def _resolve_webhook_secret(raw_secret: str | None, bot_token: str) -> str:
    cleaned = (raw_secret or "").strip()
    if cleaned:
        if not _WEBHOOK_SECRET_RE.match(cleaned):
            raise ValueError(
                "WEBHOOK_SECRET должен содержать 1–256 символов (латиница, цифры, '_' и '-')."
            )
        return cleaned
    if not bot_token:
        return ""
    return hmac.new(
        bot_token.encode("utf-8"),
        b"tg-attendance-bot-webhook-secret",
        hashlib.sha256,
    ).hexdigest()[:48]


def _load_timezone(tz_name: str) -> ZoneInfo:
    try:
        return ZoneInfo(tz_name)
    except ZoneInfoNotFoundError as exc:
        raise ValueError(
            f"Часовой пояс '{tz_name}' не найден. Установите пакет 'tzdata' "
            f"(pip install tzdata) и проверьте TIMEZONE в .env."
        ) from exc


@dataclass(frozen=True, slots=True)
class Settings:
    bot_token: str
    admin_ids: frozenset[int]
    work_start: time
    work_end: time
    timezone_name: str
    tz: ZoneInfo
    db_path: Path
    lunch_free_minutes: int
    reminder_grace_minutes: int
    reminder_check_interval_seconds: int
    bot_mode: Literal["auto", "webhook", "polling"] = "auto"
    host: str = "0.0.0.0"
    port: int | None = None
    webhook_base_url: str | None = None
    webhook_path: str = "/webhook"
    webhook_secret: str = ""
    http_port_explicit: bool = False
    health_server_enabled: bool | None = None
    webapp_url_override: str | None = None
    standard_work_hours: float = 9.0
    admin_web_password: str = ""
    gemini_api_key: str = ""
    allowed_public_hosts: frozenset[str] = frozenset()
    bot_username: str = "CroweTime_bot"
    company_name: str = "Crowe"
    portal_api_key: str = ""
    extra_departments_json: str = ""

    def now(self) -> datetime:
        return datetime.now(self.tz)

    def today(self) -> date:
        return self.now().date()

    def today_str(self) -> str:
        return self.today().isoformat()

    def work_start_dt(self, target_date: date | str) -> datetime:
        d = date.fromisoformat(target_date) if isinstance(target_date, str) else target_date
        return datetime.combine(d, self.work_start, tzinfo=self.tz)

    def work_end_dt(self, target_date: date | str) -> datetime:
        d = date.fromisoformat(target_date) if isinstance(target_date, str) else target_date
        return datetime.combine(d, self.work_end, tzinfo=self.tz)

    def is_admin_id(self, telegram_id: int) -> bool:
        return telegram_id in self.admin_ids

    @property
    def standard_work_minutes(self) -> int:
        return max(60, int(round(self.standard_work_hours * 60)))

    @property
    def work_start_str(self) -> str:
        return self.work_start.strftime("%H:%M")

    @property
    def work_end_str(self) -> str:
        return self.work_end.strftime("%H:%M")

    @property
    def resolved_mode(self) -> Literal["webhook", "polling"]:
        if self.bot_mode == "auto":
            return "webhook" if self.webhook_base_url else "polling"
        return self.bot_mode

    @property
    def effective_public_base_url(self) -> str | None:
        return self.webhook_base_url or _RUNTIME_PUBLIC_BASE_URL

    @property
    def webhook_url(self) -> str | None:
        if not self.webhook_base_url:
            return None
        return f"{self.webhook_base_url}{self.webhook_path}"

    @property
    def webapp_url(self) -> str | None:
        if self.webapp_url_override:
            return self.webapp_url_override
        base = self.effective_public_base_url
        if base:
            return f"{base}/app"
        return None

    @property
    def telegram_webapp_url(self) -> str | None:
        url = self.webapp_url
        if url and url.startswith("https://"):
            return url
        return None

    @property
    def admin_panel_url(self) -> str | None:
        base = self.effective_public_base_url
        if base:
            return f"{base}/admin"
        if self.webapp_url_override:
            ov = self.webapp_url_override.rstrip("/")
            if ov.endswith("/app"):
                ov = ov[:-4]
            return f"{ov}/admin"
        return None

    @property
    def telegram_admin_panel_url(self) -> str | None:
        url = self.admin_panel_url
        if url and url.startswith("https://"):
            return url
        return None

    @property
    def invite_page_url(self) -> str | None:
        base = self.effective_public_base_url
        if base:
            return f"{base}/invite"
        if self.webapp_url_override:
            ov = self.webapp_url_override.rstrip("/")
            if ov.endswith("/app"):
                ov = ov[:-4]
            return f"{ov}/invite"
        return None

    @property
    def bot_register_link(self) -> str:
        return f"https://t.me/{self.bot_username}?start=register"

    def make_admin_web_token(self, telegram_id: int, ttl_seconds: int = 86400) -> str:
        expires_at = int(datetime.now(self.tz).timestamp()) + max(300, int(ttl_seconds))
        payload = f"{telegram_id}.{expires_at}"
        sig = hmac.new(
            self.bot_token.encode("utf-8"),
            f"admin-panel:{payload}".encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()[:32]
        return f"{payload}.{sig}"

    def verify_admin_web_token(self, token: str | None) -> int | None:
        if not token:
            return None
        parts = token.strip().split(".")
        if len(parts) != 3:
            return None
        raw_tg_id, raw_exp, provided_sig = parts
        try:
            tg_id = int(raw_tg_id)
            expires_at = int(raw_exp)
        except ValueError:
            return None
        if expires_at < int(datetime.now(self.tz).timestamp()):
            return None
        expected_sig = hmac.new(
            self.bot_token.encode("utf-8"),
            f"admin-panel:{raw_tg_id}.{raw_exp}".encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()[:32]
        if not hmac.compare_digest(expected_sig, provided_sig):
            return None
        return tg_id

    def build_admin_magic_link(self, telegram_id: int, ttl_seconds: int = 86400) -> str | None:
        base = self.telegram_admin_panel_url or self.admin_panel_url
        if not base:
            return None
        token = self.make_admin_web_token(telegram_id, ttl_seconds=ttl_seconds)
        return f"{base}?token={token}"

    @property
    def should_run_http_server(self) -> bool:
        if self.resolved_mode == "webhook":
            return True
        if self.health_server_enabled is not None:
            return self.health_server_enabled
        if self.webapp_url is not None:
            return True
        # На Bot-Hosting.net (SERVER_PORT) и Render (PORT) всегда поднимаем HTTP-сервер,
        # чтобы Mini App (/app) и Веб-Админка (/admin) отвечали сразу после активации домена.
        return self.port is not None or self.http_port_explicit

    @property
    def effective_port(self) -> int:
        return self.port if self.port is not None else 10000


def load_settings(*, require_token: bool = True) -> Settings:
    raw_token = os.getenv("BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN") or ""
    bot_token = raw_token.strip().strip('"').strip("'")
    if require_token and (not bot_token or "replace_with_your_bot_token" in bot_token):
        raise ValueError(
            "Переменная BOT_TOKEN не задана. "
            "Укажите реальный токен от @BotFather в .env или во вкладке Environment "
            "(Bot-Hosting.net / Render)."
        )

    admin_ids = DEFAULT_ADMIN_IDS | _parse_admin_ids(os.getenv("ADMIN_IDS", ""))
    work_start = _parse_hhmm(os.getenv("WORK_START", "09:00"), "WORK_START")
    work_end = _parse_hhmm(os.getenv("WORK_END", "18:00"), "WORK_END")
    timezone_name = os.getenv("TIMEZONE", "Europe/Chisinau").strip() or "Europe/Chisinau"
    tz = _load_timezone(timezone_name)

    raw_db_path = os.getenv("DB_PATH", "attendance.db").strip() or "attendance.db"
    db_path = Path(raw_db_path)
    if not db_path.is_absolute():
        db_path = BASE_DIR / db_path

    lunch_free_minutes = _parse_int(
        os.getenv("LUNCH_FREE_MINUTES", "30"), "LUNCH_FREE_MINUTES", minimum=0
    )
    reminder_grace_minutes = _parse_int(
        os.getenv("REMINDER_GRACE_MINUTES", "5"), "REMINDER_GRACE_MINUTES", minimum=0
    )
    reminder_check_interval = _parse_int(
        os.getenv("REMINDER_CHECK_INTERVAL_SECONDS", "60"),
        "REMINDER_CHECK_INTERVAL_SECONDS",
        minimum=5,
    )

    bot_mode = _parse_bot_mode(os.getenv("BOT_MODE", "auto"))
    host = os.getenv("HOST", "0.0.0.0").strip() or "0.0.0.0"

    # PORT — стандарт Render / PaaS (требует открытый HTTP-порт);
    # SERVER_PORT — системная переменная Bot-Hosting.net (Pterodactyl).
    paas_port = _parse_optional_port(os.getenv("PORT"), "PORT")
    server_port = _parse_optional_port(os.getenv("SERVER_PORT"), "SERVER_PORT")
    port = paas_port if paas_port is not None else server_port
    http_port_explicit = paas_port is not None
    health_server_enabled = _parse_optional_bool(
        os.getenv("ENABLE_HEALTH_SERVER"), "ENABLE_HEALTH_SERVER"
    )

    webhook_base_url = _normalize_webhook_base_url(
        os.getenv("WEBHOOK_BASE_URL")
        or os.getenv("BASE_URL")
        or os.getenv("RENDER_EXTERNAL_URL")
        or os.getenv("RENDER_EXTERNAL_HOSTNAME")
        or os.getenv("APP_URL")
        or os.getenv("PUBLIC_URL")
        or os.getenv("SITE_URL")
        or os.getenv("DOMAIN")
        or os.getenv("RAILWAY_PUBLIC_DOMAIN")
        or os.getenv("KOYEB_PUBLIC_DOMAIN")
    )
    webapp_url_override = _normalize_public_url(os.getenv("WEBAPP_URL"))
    webhook_path = _normalize_webhook_path(os.getenv("WEBHOOK_PATH", "/webhook"))
    webhook_secret = _resolve_webhook_secret(os.getenv("WEBHOOK_SECRET"), bot_token)

    raw_hours = (os.getenv("WORK_DAY_HOURS") or "9").strip().replace(",", ".")
    try:
        standard_work_hours = float(raw_hours)
    except ValueError as exc:
        raise ValueError(f"WORK_DAY_HOURS должно быть числом (например, 9), получено: '{raw_hours}'") from exc
    if not (1.0 <= standard_work_hours <= 24.0):
        raise ValueError("WORK_DAY_HOURS должно быть в диапазоне от 1 до 24.")
    admin_web_password = (os.getenv("ADMIN_WEB_PASSWORD") or "").strip()
    raw_gemini_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or ""
    gemini_api_key = raw_gemini_key.strip().strip('"').strip("'")
    allowed_public_hosts = _parse_allowed_hosts(os.getenv("ALLOWED_PUBLIC_HOSTS", ""))
    bot_username = (os.getenv("BOT_USERNAME") or "CroweTime_bot").strip().lstrip("@") or "CroweTime_bot"
    company_name = (os.getenv("COMPANY_NAME") or "Crowe").strip() or "Crowe"
    portal_api_key = (os.getenv("PORTAL_API_KEY") or "").strip().strip('"').strip("'")
    extra_departments_json = (os.getenv("EXTRA_DEPARTMENTS_JSON") or "").strip()

    if bot_mode == "webhook" and not webhook_base_url:
        raise ValueError(
            "Для BOT_MODE=webhook требуется WEBHOOK_BASE_URL, BASE_URL или RENDER_EXTERNAL_URL."
        )

    return Settings(
        bot_token=bot_token,
        admin_ids=admin_ids,
        work_start=work_start,
        work_end=work_end,
        timezone_name=timezone_name,
        tz=tz,
        db_path=db_path,
        lunch_free_minutes=lunch_free_minutes,
        reminder_grace_minutes=reminder_grace_minutes,
        reminder_check_interval_seconds=reminder_check_interval,
        bot_mode=bot_mode,
        host=host,
        port=port,
        webhook_base_url=webhook_base_url,
        webhook_path=webhook_path,
        webhook_secret=webhook_secret,
        http_port_explicit=http_port_explicit,
        health_server_enabled=health_server_enabled,
        webapp_url_override=webapp_url_override,
        standard_work_hours=standard_work_hours,
        admin_web_password=admin_web_password,
        gemini_api_key=gemini_api_key,
        allowed_public_hosts=allowed_public_hosts,
        bot_username=bot_username,
        company_name=company_name,
        portal_api_key=portal_api_key,
        extra_departments_json=extra_departments_json,
    )


def parse_iso_dt(value: str, tz: ZoneInfo) -> datetime:
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        return dt.replace(tzinfo=tz)
    return dt.astimezone(tz)


def format_hm(value: str | datetime | None, tz: ZoneInfo) -> str:
    if value is None:
        return "—"
    dt = parse_iso_dt(value, tz) if isinstance(value, str) else value.astimezone(tz)
    return dt.strftime("%H:%M")


def calc_minutes(start: datetime, end: datetime) -> int:
    seconds = (end - start).total_seconds()
    if seconds <= 0:
        return 0
    return int(round(seconds / 60))


def format_duration(minutes: int) -> str:
    minutes = max(0, int(minutes))
    hours, mins = divmod(minutes, 60)
    if hours and mins:
        return f"{hours} ч {mins} мин"
    if hours:
        return f"{hours} ч 00 мин"
    return f"{mins} мин"
