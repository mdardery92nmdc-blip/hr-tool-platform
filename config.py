import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def env_bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    value = raw.strip().lower()
    if value in {"1", "true", "yes", "on"}:
        return True
    if value in {"0", "false", "no", "off"}:
        return False
    raise ValueError(f"{name} must be a boolean")


def env_int(name: str, default: int, minimum: int = 0) -> int:
    try:
        value = int(os.getenv(name, str(default)))
    except ValueError as exc:
        raise ValueError(f"{name} must be an integer") from exc
    if value < minimum:
        raise ValueError(f"{name} must be at least {minimum}")
    return value


@dataclass(frozen=True)
class Settings:
    app_env: str = os.getenv("APP_ENV", "development")
    log_level: str = os.getenv("LOG_LEVEL", "INFO").upper()
    max_upload_bytes: int = env_int("MAX_UPLOAD_MB", 25, 1) * 1024 * 1024
    max_pdf_pages: int = env_int("MAX_PDF_PAGES", 1000, 1)
    max_ocr_files: int = env_int("MAX_OCR_FILES", 20, 1)
    ocr_dpi: int = env_int("OCR_DPI", 250, 100)
    temp_dir: Path = Path(
        os.getenv("TEMP_DIR", str(BASE_DIR / "static" / "temp_uploads"))
    )
    mail_username: str = os.getenv("MAIL_USERNAME", "")
    mail_password: str = os.getenv("MAIL_PASSWORD", "")
    mail_from: str = os.getenv("MAIL_FROM", "")
    mail_from_name: str = os.getenv("MAIL_FROM_NAME", "HR Operations")
    mail_server: str = os.getenv("MAIL_SERVER", "")
    mail_port: int = env_int("MAIL_PORT", 587, 1)
    mail_starttls: bool = env_bool("MAIL_STARTTLS", True)
    mail_ssl_tls: bool = env_bool("MAIL_SSL_TLS", False)
    mail_use_credentials: bool = env_bool("MAIL_USE_CREDENTIALS", True)
    mail_validate_certs: bool = env_bool("MAIL_VALIDATE_CERTS", True)
    mail_subject: str = os.getenv("MAIL_SUBJECT", "HR Operations Notification")
    mail_send_delay_seconds: int = env_int("MAIL_SEND_DELAY_SECONDS", 0, 0)

    def validate_mail(self) -> None:
        values = {
            "MAIL_USERNAME": self.mail_username,
            "MAIL_PASSWORD": self.mail_password,
            "MAIL_FROM": self.mail_from,
            "MAIL_SERVER": self.mail_server,
        }
        missing = [key for key, value in values.items() if not value]
        if missing:
            raise RuntimeError("Missing SMTP settings: " + ", ".join(missing))
        if self.mail_starttls and self.mail_ssl_tls:
            raise RuntimeError("MAIL_STARTTLS and MAIL_SSL_TLS cannot both be true")


settings = Settings()
settings.temp_dir.mkdir(parents=True, exist_ok=True)
