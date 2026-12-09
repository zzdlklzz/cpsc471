import json
from unittest.mock import patch

from django.db import connection, transaction
from django.test import Client, TestCase

from core import testing as t
from registrations.capacity import recalculate_availability, shelter_capacity
from staff import test_registration_reads as reads
from staff.placements import record_arrival_or_departure


class PlacementActionTests(TestCase):
    def setUp(self):
        reads.RegistrationReadTests.setUp(self)
        with transaction.atomic():
            recalculate_availability(self.destination)

    def url(self, action, placement_no=2, registration_id=None):
        rid = self.registration if registration_id is None else registration_id
        return f'/api/staff/registrations/{rid}/placements/{placement_no}/{action}'

    def act(self, action, placement_no=2, registration_id=None):
        return self.client.post(self.url(action, placement_no, registration_id), '{}', content_type='application/json')

    def snapshot(self):
        with connection.cursor() as cursor:
            cursor.execute('SELECT * FROM PLACEMENT WHERE registration_id=%s ORDER BY placement_no', [self.registration])
            placements = cursor.fetchall()
            cursor.execute('SELECT * FROM REGISTRATION WHERE registration_id=%s', [self.registration])
            registration = cursor.fetchone()
            cursor.execute('SELECT available_spaces FROM SHELTER WHERE shelter_id=%s', [self.destination])
            return placements, registration, cursor.fetchone()

    def test_arrival_departure_and_household_history(self):
        before = self.client.get(self.detail).json()
        self.assertEqual(before['event']['status'], 'Closed')
        registration_before = self.snapshot()[1]
        response = self.act('check-in')
        self.assertEqual(response.status_code, 200)
        arrived = response.json()
        self.assertEqual(arrived['current_placement']['status'], 'Arrived')
        self.assertIsNotNone(arrived['current_placement']['arrival_time'])
        self.assertIsNone(arrived['current_placement']['departure_time'])
        self.assertEqual(arrived['current_placement']['created_at'], before['current_placement']['created_at'])
        self.assertEqual(arrived['placements'][0], before['placements'][0])
        counts = shelter_capacity(self.destination)
        self.assertEqual((counts['reserved_count'], counts['occupied_count'], counts['available_spaces']), (0, 2, 8))
        self.assertEqual(self.snapshot()[2], (8,))
        snapshot = self.snapshot()
        self.assertEqual(self.act('check-in').status_code, 409)
        self.assertEqual(self.snapshot(), snapshot)
        response = self.act('check-out')
        self.assertEqual(response.status_code, 200)
        departed = response.json()
        self.assertIsNone(departed['current_placement'])
        self.assertEqual(departed['placements'][-1]['status'], 'Departed')
        self.assertEqual(departed['placements'][-1]['arrival_time'], arrived['current_placement']['arrival_time'])
        self.assertIsNotNone(departed['placements'][-1]['departure_time'])
        self.assertEqual(departed['participants'], before['participants'])
        self.assertEqual(departed['contact'], before['contact'])
        self.assertEqual(self.snapshot()[1], registration_before)
        self.assertEqual(self.snapshot()[2], (10,))
        snapshot = self.snapshot()
        for action in ('check-in', 'check-out'):
            self.assertEqual(self.act(action).status_code, 409)
            self.assertEqual(self.snapshot(), snapshot)
        self.client.post('/api/auth/login', json.dumps({'login_email': 'holder@example.com', 'password': t.PASSWORD}), content_type='application/json')
        response = self.client.get(f'/api/registrations/{self.registration}')
        self.assertEqual(response.status_code, 200)
        household = response.json()
        self.assertEqual(household['registration']['status'], 'Active')
        self.assertEqual(household['placements'][-1]['status'], 'Departed')
        self.assertEqual(household['placements'][-1]['departure_time'], departed['placements'][-1]['departure_time'])

    def test_wrong_state_stale_missing_and_cancelled_registration(self):
        snapshot = self.snapshot()
        for action, number, rid, status in (
            ('check-out', 2, self.registration, 409),
            ('check-in', 1, self.registration, 409),
            ('check-out', 1, self.registration, 409),
            ('check-in', 99, self.registration, 404),
            ('check-out', 2, 999999, 404),
            ('check-in', 2, self.empty, 404),
        ):
            self.assertEqual(self.act(action, number, rid).status_code, status)
            self.assertEqual(self.snapshot(), snapshot)
        with connection.cursor() as cursor:
            cursor.execute("UPDATE REGISTRATION SET status='Cancelled' WHERE registration_id=%s", [self.registration])
        snapshot = self.snapshot()
        self.assertEqual(self.act('check-in').status_code, 409)
        self.assertEqual(self.snapshot(), snapshot)

    def test_recalculation_failure_rolls_back_both_actions(self):
        for arriving in (True, False):
            if not arriving:
                self.assertEqual(self.act('check-in').status_code, 200)
            snapshot = self.snapshot()
            def fail_after_recalculation(shelter_id):
                recalculate_availability(shelter_id)
                raise ValueError('Forced failure after capacity write.')
            with patch('staff.placements.recalculate_availability', side_effect=fail_after_recalculation):
                with self.assertRaises(ValueError):
                    record_arrival_or_departure(self.registration, 2, arriving=arriving)
            self.assertEqual(self.snapshot(), snapshot)

    def test_auth_csrf_methods_and_server_owned_times(self):
        for action in ('check-in', 'check-out'):
            url = self.url(action)
            self.assertEqual(self.client.get(url).status_code, 405)
            self.assertEqual(Client().post(url).status_code, 401)
            csrf_client = Client(enforce_csrf_checks=True)
            csrf_client.cookies = self.client.cookies.copy()
            self.assertEqual(csrf_client.post(url).status_code, 403)
            snapshot = self.snapshot()
            for body in ('[]', '{', '{"arrival_time":"2000-01-01"}'):
                self.assertEqual(self.client.post(url, body, content_type='application/json').status_code, 400)
                self.assertEqual(self.snapshot(), snapshot)
        self.client.post('/api/auth/login', json.dumps({'login_email': 'holder@example.com', 'password': t.PASSWORD}), content_type='application/json')
        for action in ('check-in', 'check-out'):
            self.assertEqual(self.act(action).status_code, 403)
