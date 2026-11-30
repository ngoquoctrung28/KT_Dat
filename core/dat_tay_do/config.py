import os
from dataclasses import dataclass
from urllib.parse import urljoin, urlparse


def _read_setting(name, default=None):
    value = os.getenv(name)
    if value not in (None, ""):
        return value

    try:
        import streamlit as st

        secrets = st.secrets
        if name in secrets:
            return secrets[name]
        section = secrets.get("dat_tay_do", {})
        if isinstance(section, dict) and name in section:
            return section[name]
    except Exception:
        pass
    return default


def _read_bool(name, default=False):
    value = _read_setting(name)
    if value is None:
        return default
    return str(value).strip().lower() in {"1", "true", "yes", "on"}


def _read_float(name, default):
    try:
        value = float(_read_setting(name, default))
        return value if value > 0 else default
    except (TypeError, ValueError):
        return default


@dataclass(frozen=True)
class TayDoConfig:
    enabled: bool
    base_url: str
    username: str
    password: str
    login_path: str
    connect_timeout: float
    read_timeout: float
    cache_ttl_seconds: int
    allow_insecure_http: bool

    @property
    def login_url(self):
        return urljoin(f"{self.base_url}/", self.login_path.lstrip("/"))

    @property
    def configured(self):
        return bool(self.base_url and self.username and self.password)

    @property
    def uses_insecure_http(self):
        return urlparse(self.base_url).scheme.lower() == "http"


def get_tay_do_config():
    base_url = str(_read_setting("DAT_TAYDO_BASE_URL", "http://dat.taydo.store:68")).strip().rstrip("/")
    password = str(_read_setting("DAT_TAYDO_PASSWORD", ""))
    return TayDoConfig(
        enabled=_read_bool("ENABLE_DAT_TAY_DO", False),
        base_url=base_url,
        username=str(_read_setting("DAT_TAYDO_USERNAME", "minhthu")).strip(),
        password=password,
        login_path=str(_read_setting("DAT_TAYDO_LOGIN_PATH", "/phienhoc.php")).strip(),
        connect_timeout=_read_float("DAT_TAYDO_CONNECT_TIMEOUT", 5.0),
        read_timeout=_read_float("DAT_TAYDO_READ_TIMEOUT", 15.0),
        cache_ttl_seconds=int(_read_float("DAT_TAYDO_CACHE_TTL", 60.0)),
        allow_insecure_http=_read_bool("DAT_TAYDO_ALLOW_INSECURE_HTTP", False),
    )
