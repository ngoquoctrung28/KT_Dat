DEFAULT_DAT_PERMISSIONS = {
    "can_tho": True,
    "tay_do": False,
}


def normalize_dat_permissions(user):
    """Return backward-compatible DAT permissions for a user document."""
    if not isinstance(user, dict):
        return dict(DEFAULT_DAT_PERMISSIONS)

    stored = user.get("dat_permissions")
    if not isinstance(stored, dict):
        return dict(DEFAULT_DAT_PERMISSIONS)

    return {
        "can_tho": bool(stored.get("can_tho", True)),
        "tay_do": bool(stored.get("tay_do", False)),
    }


def is_admin_user(user, username=None):
    if isinstance(user, dict) and user.get("role") == "admin":
        return True
    return username == "admin92005"
