import json
from unittest.mock import patch

from django.db import connection, transaction
from django.test import Client, TestCase

from core import testing as t
from registrations.capacity import recalculate_availability
from registrations.cancellation import cancel_reservation
from staff import test_registration_reads as reads


class CancellationTests(TestCase):
    def setUp(self):
        reads.RegistrationReadTests.setUp(self)
        with connection.cursor() as cursor:
            cursor.execute("UPDATE PLACEMENT SET status='Cancelled',arrival_time=NULL,departure_time=NULL WHERE registration_id=%s AND placement_no=1", [self.registration])
        with transaction.atomic():
            recalculate_availability(self.destination)
        self.url = f'/api/staff/registrations/{self.registration}/placements/2/cancel'
        self.household_url = f'/api/registrations/{self.registration}/cancel'

    def cancel(self):
        return self.client.post(self.url, '{}', content_type='application/json')

    def snapshot(self):
        with connection.cursor() as cursor:
            cursor.execute('SELECT * FROM REGISTRATION WHERE registration_id=%s', [self.registration])
            registration = cursor.fetchone()
            cursor.execute('SELECT * FROM PLACEMENT WHERE registration_id=%s ORDER BY placement_no', [self.registration])
            placements = cursor.fetchall()
            cursor.execute('SELECT available_spaces FROM SHELTER WHERE shelter_id=%s', [self.destination])
            return registration, placements, cursor.fetchone()

    def login_household(self, email='holder@example.com'):
        self.client.post('/api/auth/login', json.dumps({'login_email': email, 'password': t.PASSWORD}), content_type='application/json')

    def test_staff_cancellation_and_household_reactivation(self):
        before = self.client.get(self.detail).json()
        response = self.cancel()
        self.assertEqual(response.status_code, 200)
        row = response.json()
        self.assertEqual(row['status'], 'Cancelled')
        self.assertIsNone(row['current_placement'])
        self.assertEqual(row['contact'], before['contact'])
        self.assertEqual(row['participants'], before['participants'])
        self.assertEqual(row['placements'][0], before['placements'][0])
        self.assertEqual(row['placements'][1], {**before['placements'][1], 'status': 'Cancelled'})
        self.assertEqual(self.snapshot()[2], (10,))
        snapshot = self.snapshot()
        self.assertEqual(self.cancel().status_code, 409)
        self.assertEqual(self.snapshot(), snapshot)
        self.login_household()
        self.assertEqual(self.client.post(self.household_url).status_code, 409)
        with connection.cursor() as cursor:
            cursor.execute("UPDATE EMERGENCY_EVENT SET status='Active' WHERE event_id=%s", [self.event.pk])
            from core.models import Staff
            cursor.execute('INSERT INTO MANAGES VALUES (%s,%s)', [Staff.objects.first().pk, self.destination])
        response = self.client.post('/api/registrations/create', json.dumps({
            'event_id': self.event.pk, 'shelter_id': self.destination,
            'member_ids': [self.member.pk, self.second.pk]}), content_type='application/json')
        self.assertEqual(response.status_code, 201, response.content)
        self.assertEqual(response.json()['registration_id'], self.registration)
        row = self.client.get(f'/api/registrations/{self.registration}').json()
        self.assertEqual([(p['placement_no'], p['status']) for p in row['placements']], [(1, 'Cancelled'), (2, 'Cancelled'), (3, 'Reserved')])
        self.assertEqual(self.snapshot()[2], (8,))

    def test_household_contact_ownership_and_access(self):
        t.make_account(self.second, 'second@example.com')
        self.login_household('second@example.com')
        self.assertEqual(self.cancel().status_code, 403)
        self.assertEqual(self.client.post(self.household_url).status_code, 200)
        with connection.cursor() as cursor:
            cursor.execute('SELECT submitter_id FROM REGISTRATION WHERE registration_id=%s', [self.registration])
            self.assertEqual(cursor.fetchone()[0], self.second.pk)
        self.assertEqual(self.snapshot()[2], (10,))
        t.make_household(self.zone, email='other@example.com')
        self.login_household('other@example.com')
        snapshot = self.snapshot()
        self.assertEqual(self.client.post(self.household_url).status_code, 404)
        self.assertEqual(self.snapshot(), snapshot)
        self.assertEqual(Client().post(self.url).status_code, 401)

    def test_stale_and_post_arrival_rejection_for_both_roles(self):
        snapshot = self.snapshot()
        self.assertEqual(self.client.post(self.url.replace('/2/', '/1/'), '{}', content_type='application/json').status_code, 409)
        self.assertEqual(self.client.post(self.url.replace('/2/', '/99/'), '{}', content_type='application/json').status_code, 404)
        self.assertEqual(self.snapshot(), snapshot)
        with connection.cursor() as cursor:
            cursor.execute("UPDATE PLACEMENT SET status='Transferred',arrival_time='2026-08-02 10:00:00',departure_time='2026-08-03 10:00:00' WHERE registration_id=%s AND placement_no=1", [self.registration])
        snapshot = self.snapshot()
        self.assertEqual(self.cancel().status_code, 409)
        self.login_household()
        self.assertEqual(self.client.post(self.household_url).status_code, 409)
        self.assertEqual(self.snapshot(), snapshot)

    def test_rollback_and_request_guards(self):
        snapshot = self.snapshot()
        def fail_after_write(shelter_id):
            recalculate_availability(shelter_id)
            raise ValueError('Forced failure after recalculation.')
        with patch('registrations.cancellation.recalculate_availability', side_effect=fail_after_write):
            self.assertEqual(self.cancel().status_code, 409)
        self.assertEqual(self.snapshot(), snapshot)
        with self.assertRaises(PermissionError):
            cancel_reservation(self.registration, 2, {'role': 'unknown'})
        self.assertEqual(self.client.get(self.url).status_code, 405)
        for body in ('[]', '{', '{"submitter_id":1}'):
            self.assertEqual(self.client.post(self.url, body, content_type='application/json').status_code, 400)
        csrf = Client(enforce_csrf_checks=True)
        csrf.cookies = self.client.cookies.copy()
        self.assertEqual(csrf.post(self.url, '{}', content_type='application/json').status_code, 403)
        self.assertEqual(self.snapshot(), snapshot)
