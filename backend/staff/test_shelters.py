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
        self.assertEqual(self.client.put(url).status_code, 405)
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



class ShelterWriteTests(TestCase):
    setUp = reads.RegistrationReadTests.setUp

    def write(self, data, sid=None):
        import json
        url = '/api/staff/shelters'
        method = self.client.post if sid is None else self.client.patch
        return method(url if sid is None else f'{url}/{sid}', json.dumps(data), content_type='application/json')

    def payload(self):
        from core.models import Staff
        return dict(name=' New shelter ', address=' Demo address ', capacity=12,
                    operating_status='Open', staff_ids=list(Staff.objects.values_list('pk', flat=True)))

    def test_create_update_assignments_and_empty_shelter(self):
        from core import testing as t
        data = self.payload()
        data['staff_ids'] *= 2
        response = self.write(data)
        self.assertEqual(response.status_code, 201)
        row = response.json()
        self.assertEqual((row['name'], row['address'], row['available_spaces']), ('New shelter', 'Demo address', 12))
        self.assertEqual(len(row['assigned_staff']), 1)
        sid = row['shelter_id']
        second = t.make_staff('replacement@example.com')
        response = self.write({'staff_ids': [second.pk, second.pk], 'capacity': 3}, sid)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['available_spaces'], 3)
        response = self.write({'name': 'Renamed'}, sid)
        self.assertEqual([s['staff_id'] for s in response.json()['assigned_staff']], [second.pk])
        response = self.write({'operating_status': 'Closed', 'staff_ids': []}, sid)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['assigned_staff'], [])
        self.assertEqual(self.write({'operating_status': 'Open'}, sid).status_code, 200)
        self.assertEqual(self.write({}, 999999).status_code, 404)

    def test_validation_and_conflicts(self):
        baseline = shelter_capacity(self.shelter)
        for values in ({'name': ' '}, {'name': 'x'*101}, {'address': 'x'*151},
                       {'capacity': 0}, {'capacity': True}, {'capacity': 1.5}, {'capacity': 2147483648},
                       {'operating_status': 'Pending'}, {'staff_ids': [999999]}, {'staff_ids': [True]},
                       {'staff_ids': None}, {'available_spaces': 999}):
            with self.subTest(values=values):
                self.assertEqual(self.write(values, self.shelter).status_code, 400)
                self.assertEqual(shelter_capacity(self.shelter), baseline)
                self.assertEqual(self.write({**self.payload(), **values}).status_code, 400)
        self.assertEqual(self.write({'staff_ids': self.payload()['staff_ids']}, self.destination).status_code, 200)
        for status in ('Reserved', 'Arrived'):
            with connection.cursor() as cur:
                cur.execute('UPDATE PLACEMENT SET status=%s WHERE registration_id=%s AND placement_no=2', [status, self.registration])
            before = shelter_capacity(self.destination)
            for changes in ({'capacity': 1}, {'operating_status': 'Closed'}, {'staff_ids': []},
                            {'capacity': 20, 'operating_status': 'Closed', 'staff_ids': []}):
                self.assertEqual(self.write(changes, self.destination).status_code, 409)
                self.assertEqual(shelter_capacity(self.destination), before)
        response = self.write({'capacity': 2}, self.destination)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['available_spaces'], 0)
        with connection.cursor() as cur:
            cur.execute('SELECT capacity,available_spaces FROM SHELTER WHERE shelter_id=%s', [self.destination])
            self.assertEqual(cur.fetchone(), (2, 0))
            cur.execute('DELETE FROM REGISTRATION_MEMBER WHERE registration_id=%s', [self.registration])
        self.assertEqual(self.write({'operating_status': 'Closed'}, self.destination).status_code, 409)
        self.assertEqual(self.write({'staff_ids': []}, self.destination).status_code, 409)

    def test_rollback_and_access(self):
        import json
        from unittest.mock import patch
        from core import testing as t
        from staff.shelters import save_shelter
        before = shelter_capacity(self.shelter)
        with patch('staff.shelters.recalculate_availability', side_effect=RuntimeError('forced failure')):
            with self.assertRaises(RuntimeError):
                save_shelter(self.payload())
            with self.assertRaises(RuntimeError):
                save_shelter({'name': 'Changed', 'staff_ids': self.payload()['staff_ids']}, self.shelter)
        self.assertEqual(shelter_capacity(self.shelter), before)
        with connection.cursor() as cur:
            cur.execute('SELECT COUNT(*) FROM SHELTER')
            self.assertEqual(cur.fetchone()[0], 2)
        for url, method in (('/api/staff/shelters', 'post'), (f'/api/staff/shelters/{self.shelter}', 'patch')):
            self.assertEqual(getattr(Client(), method)(url, '{}', content_type='application/json').status_code, 401)
            self.assertEqual(getattr(Client(enforce_csrf_checks=True), method)(url, '{}', content_type='application/json').status_code, 403)
        self.assertEqual(self.client.delete(f'/api/staff/shelters/{self.shelter}').status_code, 405)
        self.client.post('/api/auth/login', json.dumps({'login_email': 'holder@example.com', 'password': t.PASSWORD}), content_type='application/json')
        self.assertEqual(self.write(self.payload()).status_code, 403)
        self.assertEqual(self.write({'capacity': 20}, self.shelter).status_code, 403)
