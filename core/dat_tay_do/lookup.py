from .client import TayDoClient
from .errors import TayDoPermissionError


class TayDoLookupService:
    """Business layer that enforces DAT Tây Đô access before every operation."""

    def __init__(self, username, client, permission_checker):
        self.username = username
        self.client = client
        self.permission_checker = permission_checker

    def _assert_access(self):
        if not self.permission_checker(self.username, "tay_do"):
            raise TayDoPermissionError()

    def get_courses(self, force=False):
        self._assert_access()
        result = self.client.get_courses(force=force)
        self._assert_access()
        return result

    def search_students(self, course_id, query, force=False):
        self._assert_access()
        result = self.client.search_students(course_id, query, force=force)
        self._assert_access()
        return result


def build_lookup_service(username, client=None, permission_checker=None):
    if client is None:
        client = TayDoClient()
    if permission_checker is None:
        from core.mongodb_manager import db_mongo

        permission_checker = db_mongo.has_dat_permission
    return TayDoLookupService(username, client, permission_checker)
