import json
import re
import unicodedata
from dataclasses import dataclass, field
from urllib.parse import urljoin

from bs4 import BeautifulSoup


def normalize_text(value):
    if value is None:
        return ""
    text = unicodedata.normalize("NFC", str(value))
    return " ".join(text.lower().split())


def _slug(value):
    text = normalize_text(value)
    text = unicodedata.normalize("NFD", text)
    return "".join(char for char in text if unicodedata.category(char) != "Mn").replace("đ", "d")


def _field_name(element):
    return (element.get("name") or element.get("id") or "").strip() if element else ""


def _form_action(form, page_url):
    return urljoin(page_url, form.get("action") or page_url)


def _hidden_values(form):
    values = {}
    for element in form.find_all("input"):
        name = element.get("name")
        if name and element.get("type", "text").lower() == "hidden":
            values[name] = element.get("value", "")
    return values


@dataclass(frozen=True)
class LoginForm:
    action: str
    method: str
    hidden: dict = field(default_factory=dict)
    username_field: str = ""
    password_field: str = ""
    submit_field: str = ""
    submit_value: str = ""


@dataclass(frozen=True)
class SearchForm:
    action: str
    method: str
    hidden: dict = field(default_factory=dict)
    query_field: str = ""
    course_field: str = ""
    submit_field: str = ""
    submit_value: str = ""


def parse_login_form(html, page_url):
    soup = BeautifulSoup(html or "", "html.parser")
    for form in soup.find_all("form"):
        password = next((item for item in form.find_all("input") if item.get("type", "").lower() == "password"), None)
        if password is None:
            continue
        username = next(
            (
                item for item in form.find_all("input")
                if item.get("type", "text").lower() not in {"password", "hidden", "submit"}
                and (_slug(_field_name(item)) in {"username", "user", "login", "txttaikhoan", "taikhoan"}
                     or item.get("type", "text").lower() == "text")
            ),
            None,
        )
        if username is None:
            continue
        submit = next(
            (
                item for item in form.find_all(["input", "button"])
                if item.name == "button" or item.get("type", "").lower() in {"submit", "button"}
            ),
            None,
        )
        return LoginForm(
            action=_form_action(form, page_url),
            method=(form.get("method") or "post").lower(),
            hidden=_hidden_values(form),
            username_field=_field_name(username),
            password_field=_field_name(password),
            submit_field=_field_name(submit),
            submit_value=submit.get("value", "") if submit else "",
        )
    return None


def _looks_like_course(name):
    value = _slug(name)
    return any(token in value for token in ("khoa", "course", "lop", "class", "hang"))


def parse_courses(html):
    soup = BeautifulSoup(html or "", "html.parser")
    courses = {}
    selects = soup.find_all("select")
    candidate_selects = [item for item in selects if _looks_like_course(_field_name(item))]
    if not candidate_selects:
        candidate_selects = [item for item in selects if len(item.find_all("option")) > 1]

    for select in candidate_selects:
        for option in select.find_all("option"):
            value = (option.get("value") or "").strip()
            label = option.get_text(" ", strip=True)
            if value and label and value.upper() != "ALL":
                courses[value] = label

    for script in soup.find_all("script"):
        script_text = script.string or script.get_text()
        match = re.search(r"(?:ListKhoaHoc|courses?)\s*=\s*(\{.*?\})\s*;", script_text or "", re.DOTALL | re.IGNORECASE)
        if not match:
            continue
        raw_object = match.group(1).replace("'", '"')
        try:
            parsed = json.loads(raw_object)
        except (TypeError, ValueError):
            parsed = dict(re.findall(r"[\"']([^\"']+)[\"']\s*:\s*[\"']([^\"']*)[\"']", match.group(1)))
        if isinstance(parsed, dict):
            for value, label in parsed.items():
                if value and label and str(value).upper() != "ALL":
                    courses.setdefault(str(value), str(label).split("|", 1)[0].strip())
    return courses


def parse_course_payload(html):
    soup = BeautifulSoup(html or "", "html.parser")
    for script in soup.find_all("script"):
        script_text = script.string or script.get_text()
        match = re.search(r"(?:ListKhoaHoc|courses?)\s*=\s*(\{.*?\})\s*;", script_text or "", re.DOTALL | re.IGNORECASE)
        if not match:
            continue
        raw_object = match.group(1)
        try:
            parsed = json.loads(raw_object.replace("'", '"'))
        except (TypeError, ValueError):
            parsed = dict(re.findall(r"[\"']([^\"']+)[\"']\s*:\s*[\"']([^\"']*)[\"']", raw_object))
        if isinstance(parsed, dict):
            return {str(value): str(label).strip() for value, label in parsed.items()}
    return parse_courses(html)


def _looks_like_query(name):
    value = _slug(name)
    return any(token in value for token in (
        "madk", "mahocvien", "hocvien", "student", "search", "keyword", "ten", "name", "cccd", "cmnd"
    ))


def parse_search_form(html, page_url):
    soup = BeautifulSoup(html or "", "html.parser")
    for form in soup.find_all("form"):
        inputs = form.find_all(["input", "textarea"])
        selects = form.find_all("select")
        query = next(
            (
                item for item in inputs
                if item.get("type", "text").lower() not in {"hidden", "submit", "button", "password"}
                and _looks_like_query(_field_name(item))
            ),
            None,
        )
        course = next((item for item in selects if _looks_like_course(_field_name(item))), None)
        if query is None and course is None:
            continue
        submit = next(
            (
                item for item in form.find_all(["input", "button"])
                if item.name == "button" or item.get("type", "").lower() in {"submit", "button"}
            ),
            None,
        )
        return SearchForm(
            action=_form_action(form, page_url),
            method=(form.get("method") or "post").lower(),
            hidden=_hidden_values(form),
            query_field=_field_name(query),
            course_field=_field_name(course),
            submit_field=_field_name(submit),
            submit_value=(submit.get("value") or submit.get_text(strip=True)) if submit else "",
        )
    return None


def parse_ajax_search_page(html, page_url):
    soup = BeautifulSoup(html or "", "html.parser")
    script = soup.find("script", src=re.compile(r"(?:^|/)loadPhienSQL\.js(?:\?.*)?$", re.IGNORECASE))
    table = soup.find("table", id="testTable")
    if not (script and table and soup.find(id="DsKhoaHoc") and soup.find(id="MaHocVien") and soup.find(id="submitGetHV")):
        return None
    headers = [cell.get_text(" ", strip=True) for cell in table.find_all("th")]
    if not headers:
        return None
    return urljoin(page_url, "getHvSoNhieu.php"), headers


def _parse_number(value):
    text = (value or "").replace("\xa0", " ").strip()
    if not text:
        return None
    duration = re.search(r"(\d+(?:[.,]\d+)?)\s*h\s*(\d{1,2})?", text, re.IGNORECASE)
    if duration:
        hours = float(duration.group(1).replace(",", "."))
        minutes = int(duration.group(2) or 0)
        return hours + minutes / 60
    number = re.search(r"[-+]?\d+(?:[.,]\d+)?", text)
    if not number:
        return None
    try:
        return float(number.group(0).replace(",", "."))
    except ValueError:
        return None


def _find_header_index(headers, aliases):
    best_index = None
    best_score = 0
    for index, header in enumerate(headers):
        normalized = _slug(header)
        for alias in aliases:
            if normalized == alias:
                score = 1000 + len(alias)
            elif normalized.startswith(alias):
                score = 500 + len(alias)
            elif alias in normalized:
                score = len(alias)
            else:
                continue
            if score > best_score:
                best_index = index
                best_score = score
    return best_index


def _metric(raw, unit, label):
    raw_text = (raw or "").strip()
    value = _parse_number(raw_text) if raw_text else None
    if value is None:
        return {
            "val": None,
            "target": None,
            "pct": None,
            "display_val": "Không có dữ liệu",
            "display_target": "Chưa cung cấp",
            "raw": raw_text,
            "unit": unit,
            "label": label,
        }
    return {
        "val": value,
        "target": None,
        "pct": None,
        "display_val": raw_text,
        "display_target": "Chưa cung cấp",
        "raw": raw_text,
        "unit": unit,
        "label": label,
    }


def _record_from_row(headers, cells, source_url):
    name_index = _find_header_index(headers, ("ho ten", "ho va ten", "full name", "student name", "hoc vien", "ten"))
    id_index = _find_header_index(headers, ("ma hoc vien", "ma hv", "student code", "mahv", "id hoc vien"))
    cccd_index = _find_header_index(headers, ("cccd", "cmnd", "id card", "dinh danh"))
    course_index = _find_header_index(headers, ("khoa hoc", "khoa", "course", "hang gplx", "hang"))
    km_index = _find_header_index(headers, ("km", "quang duong", "distance"))
    hours_index = _find_header_index(headers, ("tong gio", "thoi gian", "hours", "duration", "gio"))
    night_index = _find_header_index(headers, ("ban dem", "lai dem", "dem", "night"))

    if name_index is None and id_index is None:
        return None

    def value_at(index):
        return cells[index] if index is not None and index < len(cells) else ""

    full_name = value_at(name_index) or "Không có dữ liệu"
    course = value_at(course_index) or "Không có dữ liệu"
    student_code = value_at(id_index)
    cccd = value_at(cccd_index)
    return {
        "id": student_code or cccd or full_name,
        "student_code": student_code or "Không có dữ liệu",
        "full_name": full_name,
        "cccd": cccd or "Không có dữ liệu",
        "course": course,
        "short_course": course.split()[-1] if course and course != "Không có dữ liệu" else "Không có dữ liệu",
        "avatar": None,
        "metrics": {
            "km": _metric(value_at(km_index), "km", "Tổng KM"),
            "hours": _metric(value_at(hours_index), "giờ", "Tổng giờ"),
            "night": _metric(value_at(night_index), "giờ", "Lái đêm"),
        },
        "_source": "DAT Tây Đô - port 68",
        "_center_id": "tay_do",
        "_source_url": source_url,
    }


def parse_student_results(html, source_url="", fallback_headers=None):
    soup = BeautifulSoup(html or "", "html.parser")
    records = []
    tables = soup.find_all("table")
    if not tables and fallback_headers:
        tables = [soup]
    for table in tables:
        rows = table.find_all("tr")
        if not rows:
            continue
        header_row = next((row for row in rows if row.find("th")), None)
        if header_row is None and fallback_headers:
            headers = fallback_headers
        else:
            header_row = header_row or rows[0]
            headers = [cell.get_text(" ", strip=True) for cell in header_row.find_all(["th", "td"])]
        if not headers:
            continue
        for row in rows:
            if row is header_row:
                continue
            cells = [cell.get_text(" ", strip=True) for cell in row.find_all("td")]
            if not cells or len(cells) < len(headers):
                continue
            record = _record_from_row(headers, cells, source_url)
            if record:
                image_index = _find_header_index(headers, ("anh hv", "anh hoc vien", "avatar", "photo", "image"))
                image_cells = row.find_all("td")
                image_cell = image_cells[image_index] if image_index is not None and image_index < len(image_cells) else row
                image = image_cell.find("img")
                if image:
                    image_source = image.get("data-src") or image.get("data-original") or image.get("src")
                    if image_source:
                        record["avatar"] = urljoin(source_url, image_source.strip())
                records.append(record)
    return records
