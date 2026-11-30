class TayDoError(Exception):
    code = "tay_do_error"
    user_message = "Không thể xử lý yêu cầu DAT Tây Đô."

    def __init__(self, message=None, request_id=None):
        super().__init__(message or self.user_message)
        self.request_id = request_id
        self.detail = message or self.user_message


class TayDoConfigurationError(TayDoError):
    code = "configuration_error"
    user_message = "DAT Tây Đô chưa được cấu hình đầy đủ."


class TayDoAuthenticationError(TayDoError):
    code = "authentication_error"
    user_message = "Không đăng nhập được vào DAT Tây Đô."


class TayDoPermissionError(TayDoError):
    code = "permission_denied"
    user_message = "Bạn không được cấp quyền truy cập DAT Tây Đô."


class TayDoTimeoutError(TayDoError):
    code = "timeout"
    user_message = "DAT Tây Đô phản hồi quá thời gian cho phép."


class TayDoConnectionError(TayDoError):
    code = "connection_error"
    user_message = "Không thể kết nối máy chủ DAT Tây Đô."


class TayDoProtocolError(TayDoError):
    code = "protocol_error"
    user_message = "Cấu trúc phản hồi DAT Tây Đô không đúng định dạng mong đợi."
