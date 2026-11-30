import pytest

from core.dat_permissions import normalize_dat_permissions
from core.dat_tay_do.client import TayDoClient
from core.dat_tay_do.config import TayDoConfig
from core.dat_tay_do.errors import TayDoConfigurationError, TayDoPermissionError
from core.dat_tay_do.lookup import TayDoLookupService
from core.dat_tay_do.parser import parse_courses, parse_login_form, parse_search_form, parse_student_results


LOGIN_HTML = """
<form action="" method="POST">
  <input type="text" name="txtTaiKhoan">
  <input type="password" name="txtMatKhau">
  <button name="txtSubmit">Đăng Nhập</button>
</form>
"""


SEARCH_HTML = """
<form action="/search.php" method="POST">
  <input type="hidden" name="csrf" value="token">
  <input name="MaDK">
  <select name="DsKhoaHoc">
    <option value="ALL">Tất cả</option>
    <option value="B2">B2</option>
  </select>
  <button name="submitGetHV">Tra cứu</button>
</form>
<table>
  <tr><th>Mã học viên</th><th>Họ và tên</th><th>CCCD</th><th>Khóa học</th><th>KM</th><th>Tổng giờ</th><th>Lái đêm</th></tr>
  <tr><td>HV1</td><td>Nguyễn Văn A</td><td>123</td><td>B2</td><td>120.5</td><td>10h30</td><td>2h00</td></tr>
</table>
"""


def test_legacy_permissions_keep_can_tho_and_disable_tay_do():
    assert normalize_dat_permissions({}) == {"can_tho": True, "tay_do": False}
    assert normalize_dat_permissions({"dat_permissions": {"can_tho": False, "tay_do": True}}) == {
        "can_tho": False,
        "tay_do": True,
    }


def test_login_and_search_forms_are_discovered():
    login = parse_login_form(LOGIN_HTML, "http://dat.taydo.store:68/index.php")
    search = parse_search_form(SEARCH_HTML, "http://dat.taydo.store:68/index.php")
    assert login.username_field == "txtTaiKhoan"
    assert login.password_field == "txtMatKhau"
    assert login.submit_field == "txtSubmit"
    assert login.submit_value == ""
    assert search.query_field == "MaDK"
    assert search.course_field == "DsKhoaHoc"


@pytest.mark.parametrize("value", ["", "login"])
def test_login_submit_uses_button_value_instead_of_visible_text(value):
    html = LOGIN_HTML.replace('<button name="txtSubmit">', f'<button name="txtSubmit" value="{value}">')
    form = parse_login_form(html, "http://dat.taydo.store:68/index.php")
    assert form.submit_value == value


def test_courses_and_results_are_normalized_without_fake_missing_values():
    assert parse_courses(SEARCH_HTML) == {"B2": "B2"}
    records = parse_student_results(SEARCH_HTML, "http://dat.taydo.store:68/search.php")
    assert len(records) == 1
    assert records[0]["full_name"] == "Nguyễn Văn A"
    assert records[0]["metrics"]["hours"]["val"] == 10.5
    assert records[0]["metrics"]["night"]["display_val"] == "2h00"
    assert records[0]["metrics"]["km"]["target"] is None


class FakeClient:
    def get_courses(self, force=False):
        return {"B2": "B2"}

    def search_students(self, course_id, query, force=False):
        return [{"course": course_id, "full_name": query}]


def test_lookup_service_blocks_unprivileged_user_before_network_call():
    service = TayDoLookupService("user", FakeClient(), lambda username, center: False)
    with pytest.raises(TayDoPermissionError):
        service.get_courses()
    with pytest.raises(TayDoPermissionError):
        service.search_students("B2", "Nguyen Van A")


def test_lookup_service_allows_privileged_user():
    service = TayDoLookupService("user", FakeClient(), lambda username, center: True)
    assert service.get_courses() == {"B2": "B2"}
    assert service.search_students("B2", "Nguyen Van A")[0]["course"] == "B2"


def test_lookup_service_rechecks_permission_after_source_response():
    state = {"allowed": True}

    def permission_checker(username, center):
        allowed = state["allowed"]
        state["allowed"] = False
        return allowed

    service = TayDoLookupService("user", FakeClient(), permission_checker)
    with pytest.raises(TayDoPermissionError):
        service.get_courses()


class FakeResponse:
    def __init__(self, text, url):
        self.text = text
        self.url = url
        self.status_code = 200


class FakeSession:
    def __init__(self):
        self.headers = {}
        self.calls = []

    def request(self, method, url, **kwargs):
        self.calls.append((method, url, kwargs))
        if method == "GET" and url.endswith("/phienhoc.php"):
            return FakeResponse(LOGIN_HTML, url + "/index.php")
        if method == "POST":
            return FakeResponse(SEARCH_HTML, url)
        return FakeResponse(SEARCH_HTML, url)


def test_client_uses_private_session_and_discovers_real_form_fields():
    config = TayDoConfig(
        enabled=True,
        base_url="http://dat.taydo.store:68",
        username="minhthu",
        password="provided-outside-source",
        login_path="/phienhoc.php",
        connect_timeout=1,
        read_timeout=1,
        cache_ttl_seconds=60,
        allow_insecure_http=True,
    )
    session = FakeSession()
    client = TayDoClient(config=config, session=session)
    assert client.get_courses() == {"B2": "B2"}
    records = client.search_students("B2", "Nguyen Van A")
    assert records[0]["full_name"] == "Nguyễn Văn A"
    assert records[0]["_center_id"] == "tay_do"
    assert len(records[0]["_request_id"]) == 12
    assert any(
        call[0].upper() == "POST"
        and call[2].get("data", {}).get("txtSubmit") == ""
        for call in session.calls
    )
    assert any(
        call[0].upper() == "POST"
        and call[2].get("data", {}).get("MaDK") == "Nguyen Van A"
        for call in session.calls
    )


def test_disabled_feature_flag_makes_no_source_request():
    config = TayDoConfig(
        enabled=False,
        base_url="http://dat.taydo.store:68",
        username="minhthu",
        password="provided-outside-source",
        login_path="/phienhoc.php",
        connect_timeout=1,
        read_timeout=1,
        cache_ttl_seconds=60,
        allow_insecure_http=True,
    )
    session = FakeSession()
    client = TayDoClient(config=config, session=session)
    with pytest.raises(TayDoConfigurationError):
        client.get_courses()
    assert session.calls == []


def test_tay_do_ajax_page_and_result_columns():
    from core.dat_tay_do.parser import parse_ajax_search_page, parse_course_payload

    page = """
    <script src="js/loadPhienSQL.js"></script>
    <select id="DsKhoaHoc" name="DsKhoaHoc"><option value="B2">B2</option></select>
    <textarea id="MaHocVien" name="MaHocVien"></textarea>
    <button id="submitGetHV"></button>
    <table id="testTable"><tr><th></th><th>\u1ea2nh HV</th><th>M\u00e3 hoc vien</th><th>CCCD</th><th>Kh\u00f3a</th><th>T\u00ean h\u1ecdc vi\u00ean</th><th>N\u0103m Sinh</th><th>T\u1ed5ng KM</th><th>T\u1ed5ng Gi\u1edd</th><th>\u0110\u00eam</th><th>ST\u0110</th></tr></table>
    <script>const ListKhoaHoc = {'B2': "B2|CODE|2026-01-01"};</script>
    """
    endpoint, headers = parse_ajax_search_page(page, "http://dat.taydo.store:68/phienhoc.php")
    assert endpoint.endswith("/getHvSoNhieu.php")
    assert headers[4] == "Kh\u00f3a"
    assert parse_course_payload(page)["B2"].startswith("B2|")

    result = """
    <table><tr><td></td><td></td><td>HV1</td><td>123</td><td>B2</td><td>Nguy\u1ec5n V\u0103n A</td><td>1990</td><td>120.5</td><td>10h30</td><td>2h00</td><td>0</td></tr></table>
    """
    records = parse_student_results(result, endpoint, fallback_headers=headers)
    assert records[0]["course"] == "B2"
    assert records[0]["metrics"]["night"]["val"] == 2
