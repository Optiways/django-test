import django.contrib.postgres.constraints
import django.contrib.postgres.fields
import django.db.models.deletion
import padam_django.apps.transport.expressions
from django.contrib.postgres.operations import BtreeGistExtension
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('fleet', '0002_auto_20211109_1456'),
        ('geography', '0001_initial'),
    ]

    operations = [
        # Required by PostgreSQL to support GiST operator classes on scalar
        # types (int, FK) used alongside range types in ExclusionConstraints.
        BtreeGistExtension(),
        migrations.CreateModel(
            name='BusShift',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('departure_time', models.DateTimeField(verbose_name='Departure time')),
                ('arrival_time', models.DateTimeField(verbose_name='Arrival time')),
                ('bus', models.ForeignKey(
                    on_delete=django.db.models.deletion.PROTECT,
                    related_name='shifts',
                    to='fleet.bus',
                    verbose_name='Bus',
                )),
                ('driver', models.ForeignKey(
                    on_delete=django.db.models.deletion.PROTECT,
                    related_name='shifts',
                    to='fleet.driver',
                    verbose_name='Driver',
                )),
            ],
            options={
                'verbose_name': 'Bus Shift',
                'verbose_name_plural': 'Bus Shifts',
            },
        ),
        migrations.CreateModel(
            name='BusStop',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('arrival_time', models.DateTimeField(verbose_name='Arrival time')),
                ('order', models.PositiveIntegerField(verbose_name='Order')),
                ('place', models.ForeignKey(
                    on_delete=django.db.models.deletion.PROTECT,
                    related_name='bus_stops',
                    to='geography.place',
                    verbose_name='Place',
                )),
                ('shift', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='stops',
                    to='transport.busshift',
                    verbose_name='Shift',
                )),
            ],
            options={
                'verbose_name': 'Bus Stop',
                'verbose_name_plural': 'Bus Stops',
                'ordering': ['order'],
            },
        ),
        migrations.AddConstraint(
            model_name='busshift',
            constraint=django.contrib.postgres.constraints.ExclusionConstraint(
                name='no_overlapping_bus_shifts',
                expressions=[
                    (
                        padam_django.apps.transport.expressions.TsTzRange(
                            'departure_time', 'arrival_time',
                            django.contrib.postgres.fields.RangeBoundary(),
                        ),
                        '&&',
                    ),
                    ('bus', '='),
                ],
            ),
        ),
        migrations.AddConstraint(
            model_name='busshift',
            constraint=django.contrib.postgres.constraints.ExclusionConstraint(
                name='no_overlapping_driver_shifts',
                expressions=[
                    (
                        padam_django.apps.transport.expressions.TsTzRange(
                            'departure_time', 'arrival_time',
                            django.contrib.postgres.fields.RangeBoundary(),
                        ),
                        '&&',
                    ),
                    ('driver', '='),
                ],
            ),
        ),
        migrations.AddConstraint(
            model_name='busstop',
            constraint=models.UniqueConstraint(
                fields=['shift', 'order'],
                name='unique_busstop_shift_order',
            ),
        ),
    ]
