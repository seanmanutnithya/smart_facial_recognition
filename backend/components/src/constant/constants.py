"""Application-wide constant values."""

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7

# Minimum cosine similarity to count as a recognised match (1 - distance).
# 0.70 means the two embeddings must be at least 70% similar.
SIMILARITY_THRESHOLD = 0.70

# Minimum quality score to accept a face embedding.
QUALITY_THRESHOLD = 0.50

ALLOWED_ATTENDANCE_STATUSES = {"present", "late", "absent", "excused"}
