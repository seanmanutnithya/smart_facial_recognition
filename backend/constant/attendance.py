ROLE_ADMIN = "admin"
ROLE_TEACHER = "teacher"

STATUSES = ("present", "late", "absent", "excused")

# Values of "result" returned by POST /attendance/scan
R_RECOGNIZED = "recognized"
R_UNKNOWN = "unknown"
R_NO_FACE = "no_face"
R_LOW_QUALITY = "low_quality"
R_NOT_IN_GROUP = "not_in_session_group"
R_ALREADY = "already_checked_in"
R_TOO_EARLY = "too_early"
R_SESSION_CLOSED = "session_closed"
