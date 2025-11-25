from datetime import timedelta
from django.utils import timezone

from django.test import TestCase
from .factories import DriverFactory,BusFactory,BusShiftFactory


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

        self.departure = timezone.now()
        self.arrival = self.departure + timedelta(hours=2)
  
  def test_bus_shift_creation(self):
    # Test that a BusShift can be created successfully
    # Also check that arrival_time is after departure_time
    # and that two bus stops are assigned by default
    bus_shift = BusShiftFactory()
    
    self.assertIsNotNone(bus_shift.pk)
    self.assertGreater(bus_shift.arrival_time, bus_shift.departure_time)
    self.assertEqual(bus_shift.bus_stop.count(),2)
  
  def test_bus_shift_no_overlap_different_bus(self):
    # Test that shifts with the same driver but different buses
    # and non-overlapping times are allowed   
    
    shift1 = BusShiftFactory(bus=self.bus1,driver=self.driver1,departure_time=self.departure,arrival_time=self.arrival)
    # Shift2 is on a different bus, starting after shift1 ends
    shift2 = BusShiftFactory(bus=self.bus2,driver=self.driver1,departure_time=self.arrival + timedelta(hours=1),arrival_time=self.arrival + timedelta(hours=4))
    
    self.assertIsNotNone(shift1.pk)
    self.assertIsNotNone(shift2.pk)
  
  def test_bus_shift_no_overlap_different_driver(self):
    # Test that shifts with the same bus but different drivers
    # and non-overlapping times are allowed
    
    shift1 = BusShiftFactory(bus=self.bus1,driver=self.driver1,departure_time=self.departure,arrival_time=self.arrival)
    # Shift2 uses the same bus but a different driver, Starting after shift1 ends
    shift2 = BusShiftFactory(bus=self.bus1,driver=self.driver2,departure_time=self.arrival + timedelta(hours=1),arrival_time=self.arrival + timedelta(hours=6))
    
    self.assertIsNotNone(shift1.pk)
    self.assertIsNotNone(shift2.pk)
  
  def test_bus_shift_has_at_least_two_stops(self):
    # BusShift must have at least two BusStop
    busshift = BusShiftFactory()
    self.assertEqual(busshift.bus_stop.count(),2)