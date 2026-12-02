from django.db import connection, transaction
from staff import test_registration_reads as reads
from django.test import TestCase, Client
from registrations.capacity import shelter_capacity, recalculate_availability


class ShelterCapacityTests(TestCase):
    setUp = reads.RegistrationReadTests.setUp
    def test_capacity_and_rollback(self):
        row = shelter_capacity(self.destination)
        self.assertEqual((row['reserved_count'], row['occupied_count'], row['available_spaces']), (2, 0, 8))
        with self.assertRaises(RuntimeError):
            with transaction.atomic():
                self.assertEqual(recalculate_availability(self.destination), 8)
                raise RuntimeError('rollback')
        with connection.cursor() as cur:
            cur.execute('SELECT available_spaces FROM SHELTER WHERE shelter_id=%s', [self.destination])
            self.assertEqual(cur.fetchone()[0], 10)
            cur.execute("UPDATE REGISTRATION SET status='Cancelled' WHERE registration_id=%s", [self.registration])
        self.assertEqual(shelter_capacity(self.destination)['reserved_count'], 2)

    def test_shelter_overview_and_candidates(self):
        from core.models import Staff
        url = '/api/staff/shelters'
        result = self.client.get(url)
        self.assertEqual(result.status_code, 200)
        self.assertEqual(len(result.json()['shelters']), 2)
        self.assertEqual(set(result.json()['staff'][0]), {'staff_id', 'name'})
        self.assertEqual(self.client.get(url, {'transfer_registration_id': self.registration}).status_code, 409)
        with connection.cursor() as cur:
            cur.execute("UPDATE PLACEMENT SET status='Arrived',arrival_time=NOW() WHERE registration_id=%s AND placement_no=2", [self.registration])
            for staff in Staff.objects.all():
                cur.execute('INSERT INTO MANAGES VALUES (%s,%s)', [staff.pk, self.shelter])
        result = self.client.get(url, {'transfer_registration_id': self.registration})
        self.assertEqual([s['shelter_id'] for s in result.json()['shelters']], [self.shelter])
        with connection.cursor() as cur:
            cur.execute("UPDATE SHELTER SET operating_status='Closed' WHERE shelter_id=%s", [self.shelter])
        self.assertEqual(self.client.get(url, {'transfer_registration_id': self.registration}).json()['shelters'], [])
        for raw in ('', '0', 'abc', '2147483648'):
            self.assertEqual(self.client.get(url, {'transfer_registration_id': raw}).status_code, 400)
        self.assertEqual(self.client.get(url, {'transfer_registration_id': 999999}).status_code, 404)
        self.assertEqual(self.client.post(url).status_code, 405)
        self.assertEqual(Client().get(url).status_code, 401)
        from core import testing as t
        import json
        self.client.post('/api/auth/login', json.dumps({'login_email':'holder@example.com','password':t.PASSWORD}), content_type='application/json')
        self.assertEqual(self.client.get(url).status_code, 403)

    def test_all_events_multiple_staff_and_eligibility(self):
        from core import testing as t
        from core.models import Staff
        from registrations.capacity import eligible_shelters
        second_staff = t.make_staff('second@example.com')
        with connection.cursor() as cur:
            for staff in Staff.objects.all():
                cur.execute('INSERT INTO MANAGES VALUES (%s,%s)', [staff.pk,self.destination])
            cur.execute('INSERT INTO REGISTRATION_MEMBER VALUES (%s,%s)',[self.empty,self.member.pk])
            cur.execute("INSERT INTO PLACEMENT(registration_id,placement_no,shelter_id,status) VALUES (%s,1,%s,'Arrived')",[self.empty,self.destination])
        row=shelter_capacity(self.destination)
        self.assertEqual((row['reserved_count'],row['occupied_count'],row['available_spaces']),(2,1,7))
        self.assertEqual(len(row['assigned_staff']),2)
        self.assertEqual([s['shelter_id'] for s in eligible_shelters(7)],[self.destination])
        self.assertEqual(eligible_shelters(8),[])
        with transaction.atomic():
            self.assertEqual(recalculate_availability(self.destination),7)

