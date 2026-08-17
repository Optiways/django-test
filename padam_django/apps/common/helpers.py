from django.utils import timezone

def normalize_datetime(dt):
    """Tronque une datetime aux minutes près et s'assure qu'elle est aware (UTC)."""
    if dt is None:
        return None

    if timezone.is_naive(dt):
        dt = timezone.make_aware(dt, timezone.utc)

    return dt.replace(second=0, microsecond=0)