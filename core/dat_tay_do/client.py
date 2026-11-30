import base64
import copy
import logging
import threading
import time
import uuid
from urllib.parse import urlparse

import requests

from .config import get_tay_do_config
from .errors import (
    TayDoAuthenticationError,
    TayDoConfigurationError,
    TayDoConnectionError,
    TayDoProtocolError,
    TayDoTimeoutError,
)
from .parser import parse_ajax_search_page, parse_course_payload, parse_courses, parse_login_form, parse_search_form, parse_student_results


LOGGER = logging.getLogger(__name__)


class TayDoClient:
    """Read-only HTTP client with a private cookie/session per Streamlit user."""

    def __init__(self, config=None, session=None):
        self.config = config or get_tay_do_config()
        self.session = session or requests.Session()
        self.session.headers.update({
            "User-Agent": "KT_DAT/1.0 (read-only DAT integration)",
            "Accept": "text/html,application/xhtml+xml",
        })
        self._lock = threading.RLock()
        self._logged_in = False
        self._search_url = None
        self._search_form = None
        self._courses = {}
        self._courses_at = 0.0
        self._result_cache = {}

    @property
    def session_active(self):
        return self._logged_in

    def _request(self, method, url, **kwargs):
        request_id = uuid.uuid4().hex[:12]
        started = time.perf_counter()
        try:
            response = self.session.request(
                method,
                url,
                timeout=(self.config.connect_timeout, self.config.read_timeout),
                allow_redirects=True,
                **kwargs,
            )
        except requests.Timeout as exc:
            self._log_request(request_id, started, "timeout")
            raise TayDoTimeoutError(request_id=request_id) from exc
        except requests.RequestException as exc:
            self._log_request(request_id, started, "connection_error")
            raise TayDoConnectionError(request_id=request_id) from exc

        self._log_request(request_id, started, str(response.status_code))
        if response.status_code >= 400:
            raise TayDoConnectionError(request_id=request_id)
        return response

    @staticmethod
    def _log_request(request_id, started, code):
        elapsed_ms = round((time.perf_counter() - started) * 1000, 1)
        LOGGER.info(
            "tay_do_request center_id=tay_do request_id=%s elapsed_ms=%s result=%s",
            request_id,
            elapsed_ms,
            code,
        )

    def _ensure_configured(self):
        if not self.config.enabled:
            raise TayDoConfigurationError("DAT Tây Đô đang được vô hiệu hóa bằng feature flag.")
        if not self.config.configured:
            raise TayDoConfigurationError("Thiếu DAT_TAYDO_PASSWORD trong biến môi trường.")
        if self.config.uses_insecure_http and not self.config.allow_insecure_http:
            raise TayDoConfigurationError(
                "DAT Tây Đô đang dùng HTTP. Cần cấu hình proxy HTTPS hoặc bật DAT_TAYDO_ALLOW_INSECURE_HTTP khi preview."
            )

    @staticmethod
    def _is_login_page(html):
        return parse_login_form(html, "http://localhost/") is not None

    def login(self):
        with self._lock:
            self._ensure_configured()
            initial = self._request("GET", self.config.login_url)
            form = parse_login_form(initial.text, initial.url)
            if form is None:
                self._logged_in = True
                self._search_url = initial.url
                self._search_form = parse_search_form(initial.text, initial.url)
                self._courses = parse_courses(initial.text)
                self._courses_at = time.monotonic()
                return True

            payload = dict(form.hidden)
            payload[form.username_field] = self.config.username
            payload[form.password_field] = self.config.password
            if form.submit_field:
                payload[form.submit_field] = form.submit_value

            response = self._request(form.method, form.action, data=payload)
            if self._is_login_page(response.text):
                self._logged_in = False
                raise TayDoAuthenticationError()

            self._logged_in = True
            self._search_url = response.url
            self._search_form = parse_search_form(response.text, response.url)
            self._courses = parse_courses(response.text)
            self._courses_at = time.monotonic()
            return True

    def _get_search_page(self):
        if not self._logged_in:
            self.login()
        response = self._request("GET", self._search_url or self.config.login_url)
        if self._is_login_page(response.text):
            self._logged_in = False
            self.login()
            response = self._request("GET", self._search_url or self.config.login_url)
            if self._is_login_page(response.text):
                self._logged_in = False
                raise TayDoAuthenticationError()
        self._search_url = response.url
        self._search_form = parse_search_form(response.text, response.url)
        return response

    def get_courses(self, force=False):
        with self._lock:
            if not force and self._courses and time.monotonic() - self._courses_at < self.config.cache_ttl_seconds:
                return dict(self._courses)
            response = self._get_search_page()
            self._courses = parse_courses(response.text)
            self._courses_at = time.monotonic()
            return dict(self._courses)

    def search_students(self, course_id, query, force=False):
        with self._lock:
            clean_query = str(query or "").strip()
            if not clean_query:
                return []
            lookup_request_id = uuid.uuid4().hex[:12]
            lookup_started = time.perf_counter()
            cache_key = (str(course_id or ""), clean_query.casefold())
            cached = self._result_cache.get(cache_key)
            if not force and cached and time.monotonic() - cached[0] < self.config.cache_ttl_seconds:
                records = copy.deepcopy(cached[1])
                for record in records:
                    record["_request_id"] = lookup_request_id
                LOGGER.info(
                    "tay_do_lookup center_id=tay_do request_id=%s elapsed_ms=%s result=cache",
                    lookup_request_id,
                    round((time.perf_counter() - lookup_started) * 1000, 1),
                )
                return records

            response = self._get_search_page()
            form = self._search_form or parse_search_form(response.text, response.url)
            ajax_search = parse_ajax_search_page(response.text, response.url) if form is None else None
            headers = None
            if ajax_search:
                search_url, headers = ajax_search
                selected_course = str(course_id or "ALL")
                payload = {"submitGetHV": selected_course, "DsKhoaHoc": selected_course, "MaDK": clean_query}
                payload.update({f"ListKhoaHoc[{key}]": value for key, value in parse_course_payload(response.text).items()})
                result = self._request("POST", search_url, data=payload)
            elif form and form.query_field:
                payload = dict(form.hidden)
                payload[form.query_field] = clean_query
                if form.course_field:
                    payload[form.course_field] = str(course_id or "ALL")
                if form.submit_field:
                    payload[form.submit_field] = form.submit_value
                result = self._request(form.method, form.action, data=payload)
            else:
                raise TayDoProtocolError()
            if self._is_login_page(result.text):
                self._logged_in = False
                raise TayDoAuthenticationError()
            records = parse_student_results(result.text, result.url, fallback_headers=headers)
            for record in records:
                record["avatar"] = self._load_avatar(record.get("avatar"))
                record["_request_id"] = lookup_request_id
            self._result_cache[cache_key] = (time.monotonic(), records)
            LOGGER.info(
                "tay_do_lookup center_id=tay_do request_id=%s elapsed_ms=%s result=%s",
                lookup_request_id,
                round((time.perf_counter() - lookup_started) * 1000, 1),
                "found" if records else "not_found",
            )
            return copy.deepcopy(records)

    def _load_avatar(self, image_url):
        if not image_url:
            return None
        if image_url.startswith(("data:image/png;base64,", "data:image/jpeg;base64,", "data:image/jpg;base64,", "data:image/webp;base64,")):
            if len(image_url) > 2 * 1024 * 1024 * 4 // 3 + 128:
                return None
            try:
                image_data = base64.b64decode(image_url.split(",", 1)[1], validate=True)
            except (ValueError, TypeError):
                return None
        else:
            try:
                source = urlparse(self.config.base_url)
                image = urlparse(image_url)
                if (image.scheme, image.hostname, image.port) != (source.scheme, source.hostname, source.port) or image.username or image.password:
                    return None
                with self.session.request(
                    "GET", image_url, timeout=(self.config.connect_timeout, self.config.read_timeout),
                    allow_redirects=False, stream=True,
                ) as response:
                    if response.status_code != 200:
                        return None
                    image_data = bytearray()
                    for chunk in response.iter_content(65536):
                        image_data.extend(chunk)
                        if len(image_data) > 2 * 1024 * 1024:
                            return None
            except (requests.RequestException, ValueError):
                return None

        if len(image_data) > 2 * 1024 * 1024:
            return None
        if image_data.startswith(b"\x89PNG\r\n\x1a\n"):
            image_type = "png"
        elif image_data.startswith(b"\xff\xd8\xff"):
            image_type = "jpeg"
        elif image_data.startswith(b"RIFF") and image_data[8:12] == b"WEBP":
            image_type = "webp"
        else:
            return None
        return f"data:image/{image_type};base64,{base64.b64encode(image_data).decode('ascii')}"

    def clear_cache(self):
        with self._lock:
            self._courses = {}
            self._courses_at = 0.0
            self._result_cache.clear()
