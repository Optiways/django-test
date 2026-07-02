from django.contrib.postgres.fields import DateTimeRangeField
from django.db.models import Func


class TsTzRange(Func):
    """Produces a PostgreSQL tstzrange from two DateTimeFields.

    Used in ExclusionConstraint to enforce non-overlapping time windows
    without storing a dedicated range column on the model.
    """

    function = 'TSTZRANGE'
    output_field = DateTimeRangeField()
