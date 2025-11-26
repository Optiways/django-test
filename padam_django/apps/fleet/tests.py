from datetime import timedelta
from django.utils import timezone
from django.test import TestCase

from ..geography.factories import BusStopFactory
from .factories import DriverFactory,BusFactory,BusShiftFactory
from .forms import BusShiftAdminForm

class BusShiftTestCase(TestCase):
  """
  Tets for the BusShift model and its rules.
  """
  
  def setUp(self):
        """
        Objects for all tests:
        - Two buses
        - Two drivers
        - Common base time
        """
        self.bus1 = BusFactory()
        self.bus2 = BusFactory()
        self.driver1 = DriverFactory()
        self.driver2 = DriverFactory()

        self.base_time = timezone.now()
  
  def test_bus_shift_creation(self):
    """
        Test that a BusShift can be created successfully,
        with at least two bus stops and correct departure/arrival.
    """
    bus_shift = BusShiftFactory()
    
    self.assertIsNotNone(bus_shift.pk)
    self.assertGreater(bus_shift.arrival_at, bus_shift.departure_at)
    self.assertEqual(bus_shift.bus_stops.count(),2)
  
  def test_bus_shift_no_overlap_different_bus(self):
    """
        Test non-overlapping shifts with same driver but different buses.
        Also test that overlapping shifts raise ValidationError.
    """
    
    # Shift 1
    stop1 = BusStopFactory(arrival_at=self.base_time)
    stop2 = BusStopFactory(arrival_at=self.base_time + timedelta(hours=2))
    shift1 = BusShiftFactory(
            bus=self.bus1, driver=self.driver1, bus_stops=[stop1, stop2]
    )
    
    # Shift 2 non-overlapping
    stop3 = BusStopFactory(arrival_at=self.base_time + timedelta(hours=3))
    stop4 = BusStopFactory(arrival_at=self.base_time + timedelta(hours=6))
    shift2 = BusShiftFactory(
            bus=self.bus2, driver=self.driver1, bus_stops=[stop3, stop4]
    )
    
    self.assertIsNotNone(shift1.pk)
    self.assertIsNotNone(shift2.pk)
  
    # Shift 3 overlapping with shift 1
    stop5 = BusStopFactory(arrival_at=self.base_time + timedelta(hours=1))
    stop6 = BusStopFactory(arrival_at=self.base_time + timedelta(hours=3))
    
    form_data = {
      'bus': self.bus2,
      'driver': self.driver1,
      'bus_stops': [stop5, stop6],
    }
    
    form = BusShiftAdminForm(data=form_data)
    self.assertFalse(form.is_valid())
  
  def test_bus_shift_no_overlap_different_driver(self):
    """
        Shifts with the same bus but different drivers
        and non-overlapping times are allowed.
    """
    # Shift 1
    stop1 = BusStopFactory(arrival_at=self.base_time)
    stop2 = BusStopFactory(arrival_at=self.base_time + timedelta(hours=2))
    shift1 = BusShiftFactory(
      bus=self.bus1, driver=self.driver1, bus_stops=[stop1, stop2]
    )
    
    # Shift 2 non-overlapping
    stop3 = BusStopFactory(arrival_at=self.base_time + timedelta(hours=3))
    stop4 = BusStopFactory(arrival_at=self.base_time + timedelta(hours=6))
    shift2 = BusShiftFactory(
      bus=self.bus1, driver=self.driver2, bus_stops=[stop3, stop4]
    )
    
    self.assertIsNotNone(shift1.pk)
    self.assertIsNotNone(shift2.pk)
    
    # Shift 3 overlapping with shift 1
    stop5 = BusStopFactory(arrival_at=self.base_time + timedelta(hours=1))
    stop6 = BusStopFactory(arrival_at=self.base_time + timedelta(hours=3))
    
    form_data = {
      'bus': self.bus1,
      'driver': self.driver2,
      'bus_stops': [stop5, stop6],
    }
    
    form = BusShiftAdminForm(data=form_data)
    self.assertFalse(form.is_valid())
  
  def test_bus_shift_has_at_least_two_stops(self):
    """
        BusShift must have at least two stops
    """
    busshift = BusShiftFactory()
    self.assertEqual(busshift.bus_stops.count(),2)
  
  def test_bus_shift_departure_before_arrival(self):
        """
        Departure must be before arrival
        """
        busshift = BusShiftFactory()
        self.assertLess(busshift.departure_at, busshift.arrival_at)