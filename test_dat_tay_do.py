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


def test_tay_do_parser_extracts_avatar_from_student_image_column():
    html = """
    <table>
      <tr><th></th><th>Ảnh HV</th><th>Mã học viên</th><th>Họ tên</th><th>Khóa</th></tr>
      <tr><td></td><td><img data-src="../upload/student.jpg" alt="avatar"></td><td>HV1</td><td>Nguyễn Văn A</td><td>B2</td></tr>
    </table>
    """
    records = parse_student_results(html, "http://dat.taydo.store:68/getHvSoNhieu.php")
    assert records[0]["avatar"] == "http://dat.taydo.store:68/upload/student.jpg"


def test_tay_do_avatar_loads_with_private_session_and_rejects_other_hosts():
    from types import SimpleNamespace
    from unittest.mock import MagicMock

    image_data = b"\x89PNG\r\n\x1a\nexample"
    response = MagicMock()
    response.status_code = 200
    response.iter_content.return_value = [image_data]
    response.__enter__.return_value = response
    session = MagicMock()
    session.request.return_value = response
    config = SimpleNamespace(base_url="http://dat.taydo.store:68", connect_timeout=1, read_timeout=1)
    client = TayDoClient(config=config, session=session)

    avatar = client._load_avatar("http://dat.taydo.store:68/upload/student.png")
    assert avatar.startswith("data:image/png;base64,")
    assert client._load_avatar(avatar) == avatar
    assert client._load_avatar("http://example.com/student.png") is None
    assert client._load_avatar("data:image/png;base64,invalid") is None
    session.request.assert_called_once()
    assert session.request.call_args.kwargs["allow_redirects"] is False


def test_tay_do_jpg_data_avatar_is_normalized_and_shown(monkeypatch):
    import base64
    from types import SimpleNamespace
    from unittest.mock import Mock

    from core.dat_tay_do import ui

    image_data = b"\xff\xd8\xffexample"
    encoded = base64.b64encode(image_data).decode("ascii")
    source_avatar = f"data:image/jpg;base64,{encoded}"
    html = f"""
    <table>
      <tr><th>Ảnh HV</th><th>Mã học viên</th><th>Họ tên</th></tr>
      <tr><td><img src="{source_avatar}"></td><td>HV1</td><td>Học viên</td></tr>
    </table>
    """
    record = parse_student_results(html, "http://dat.taydo.store:68/getHvSoNhieu.php")[0]
    assert record["avatar"] == source_avatar
    session = Mock()
    client = TayDoClient(config=SimpleNamespace(base_url="http://dat.taydo.store:68"), session=session)
    record["avatar"] = client._load_avatar(record["avatar"])
    assert record["avatar"] == f"data:image/jpeg;base64,{encoded}"
    session.request.assert_not_called()

    fake_st = SimpleNamespace(markdown=Mock(), button=Mock(return_value=False))
    monkeypatch.setattr(ui, "st", fake_st)
    ui._render_student_list([record])
    cards = [call.args[0] for call in fake_st.markdown.call_args_list if call.kwargs.get("unsafe_allow_html")]
    assert f'src="{record["avatar"]}"' in cards[0]

    render = Mock()
    monkeypatch.setattr(ui.components, "html", render)
    ui._render_record(record)
    assert f'src="{record["avatar"]}"' in render.call_args.args[0]


def test_tay_do_detail_escapes_record_and_handles_missing_targets(monkeypatch):
    from unittest.mock import Mock

    from core.dat_tay_do import ui

    render = Mock()
    monkeypatch.setattr(ui.components, "html", render)
    ui._render_record({
        "full_name": "<script>bad</script>", "avatar": "javascript:alert(1)",
        "metrics": {"km": {"pct": None, "display_val": "120"}},
    })
    output = render.call_args.args[0]
    assert "&lt;script&gt;bad&lt;/script&gt;" in output
    assert "javascript:alert" not in output
    assert "Chưa đủ định mức" in output
    assert "Nguồn chưa cung cấp định mức" not in output
    assert "Dữ liệu DAT Tây Đô" not in output
    assert "Nguồn: port 68" not in output


def test_tay_do_student_cards_escape_data_and_select_report(monkeypatch):
    from types import SimpleNamespace
    from unittest.mock import Mock

    from core.dat_tay_do import ui

    fake_st = SimpleNamespace(
        markdown=Mock(),
        button=Mock(side_effect=[False, True]),
        session_state=SimpleNamespace(tay_do_selected_index=None),
        rerun=Mock(),
    )
    monkeypatch.setattr(ui, "st", fake_st)
    ui._render_student_list([
        {"full_name": "<script>bad</script>", "cccd": "123", "course": "B2", "avatar": "javascript:alert(1)", "metrics": {"km": {"pct": None, "val": 120.5, "display_val": "120.5 km"}}},
        {"full_name": "Student B", "cccd": "456", "course": "C", "metrics": {"km": {"pct": 50}}},
    ])
    cards = [call.args[0] for call in fake_st.markdown.call_args_list if call.kwargs.get("unsafe_allow_html")]
    assert len(cards) == 2
    assert "&lt;script&gt;bad&lt;/script&gt;" in cards[0]
    assert "javascript:" not in cards[0]
    assert "Ch\u01b0a c\u00f3 \u0111\u1ecbnh m\u1ee9c" in cards[0]
    assert ">120.5 km</div>" in cards[0]
    assert ">50%</div>" in cards[1]
    assert fake_st.session_state.tay_do_selected_index == 1
    fake_st.rerun.assert_called_once()
    assert [call.kwargs["key"] for call in fake_st.button.call_args_list] == ["tay_do_select_0", "tay_do_select_1"]


def test_tay_do_ui_list_selection_and_return(monkeypatch):
    from types import SimpleNamespace
    from unittest.mock import MagicMock

    from core.dat_tay_do import ui

    class SessionState(dict):
        __getattr__ = dict.__getitem__
        __setattr__ = dict.__setitem__

    first = {"full_name": "First", "metrics": {}}
    second = {"full_name": "Second", "metrics": {}}
    state = SessionState(tay_do_search_results=[first, second], tay_do_selected_index=None)
    fake_st = MagicMock()
    fake_st.session_state = state
    fake_st.text_input.return_value = ""
    fake_st.selectbox.return_value = "ALL"
    fake_st.button.side_effect = lambda *args, **kwargs: kwargs.get("key") == "tay_do_select_1"
    monkeypatch.setattr(ui, "st", fake_st)
    monkeypatch.setattr(ui, "get_tay_do_config", lambda: SimpleNamespace(enabled=True, password="configured"))
    monkeypatch.setattr(ui, "_get_client", lambda username: object())
    monkeypatch.setattr(ui, "build_lookup_service", lambda username, client: SimpleNamespace(get_courses=lambda: {}))

    ui.render_tay_do_search_ui("user")
    assert state.tay_do_selected_index == 1
    fake_st.rerun.assert_called_once()

    fake_st.reset_mock()
    monkeypatch.setattr(ui.components, "html", MagicMock())
    fake_st.button.side_effect = lambda *args, **kwargs: False
    ui.render_tay_do_search_ui("user")
    ui.components.html.assert_called_once()
    assert any(call.kwargs.get("key") == "tay_do_back_to_list" for call in fake_st.button.call_args_list)

    fake_st.reset_mock()
    fake_st.button.side_effect = lambda *args, **kwargs: kwargs.get("key") == "tay_do_back_to_list"
    ui.render_tay_do_search_ui("user")
    assert state.tay_do_selected_index is None
    fake_st.rerun.assert_called_once()
