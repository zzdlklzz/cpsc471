import json
from unittest.mock import patch

from django.db import connection, transaction
from django.test import Client, TestCase

from core import testing as t
from core.models import Staff
from registrations.capacity import recalculate_availability
from staff import test_registration_reads as reads


class TransferTests(TestCase):
    def setUp(self):
        reads.RegistrationReadTests.setUp(self)
        with connection.cursor() as cur:
            cur.execute('INSERT INTO MANAGES VALUES (%s,%s)', [Staff.objects.first().pk, self.shelter])
            cur.execute("UPDATE PLACEMENT SET status='Arrived',arrival_time=NOW() WHERE registration_id=%s AND placement_no=2", [self.registration])
        with transaction.atomic():
            recalculate_availability(self.destination)
        self.url = f'/api/staff/registrations/{self.registration}/placements/2/transfer'

    def transfer(self, destination=None):
        return self.client.post(self.url, json.dumps({'destination_shelter_id': self.shelter if destination is None else destination}), content_type='application/json')

    def snapshot(self):
        with connection.cursor() as cur:
            cur.execute('SELECT * FROM PLACEMENT ORDER BY registration_id,placement_no')
            placements = cur.fetchall()
            cur.execute('SELECT * FROM SHELTER ORDER BY shelter_id')
            return placements, cur.fetchall(), self.client.get(self.detail).json()

    def test_success_history_and_separate_arrival(self):
        before = self.client.get(self.detail).json()
        response = self.transfer()
        self.assertEqual(response.status_code, 201, response.content)
        row = response.json()
        self.assertEqual(row['status'], 'Active')
        self.assertEqual(row['contact'], before['contact'])
        self.assertEqual(row['participants'], before['participants'])
        self.assertEqual(row['placements'][0], before['placements'][0])
        self.assertEqual(row['placements'][1]['status'], 'Transferred')
        self.assertEqual(row['placements'][1]['arrival_time'], before['placements'][1]['arrival_time'])
        self.assertIsNotNone(row['placements'][1]['departure_time'])
        self.assertEqual(row['current_placement']['placement_no'], 3)
        self.assertEqual(row['current_placement']['status'], 'Reserved')
        self.assertIsNone(row['current_placement']['arrival_time'])
        self.assertIsNone(row['current_placement']['departure_time'])
        with connection.cursor() as cur:
            cur.execute('SELECT available_spaces FROM SHELTER WHERE shelter_id IN (%s,%s) ORDER BY shelter_id', [self.shelter, self.destination])
            self.assertEqual(cur.fetchall(), ((8,), (10,)))
        snapshot = self.snapshot()
        self.assertEqual(self.transfer().status_code, 409)
        self.assertEqual(self.snapshot(), snapshot)
        base = f'/api/staff/registrations/{self.registration}/placements/3'
        self.assertEqual(self.client.post(base+'/cancel', '{}', content_type='application/json').status_code, 409)
        self.assertEqual(self.client.post(base+'/check-in', '{}', content_type='application/json').status_code, 200)
        self.assertEqual(self.client.post(base+'/check-out', '{}', content_type='application/json').status_code, 200)
        with connection.cursor() as cur:
            cur.execute('SELECT available_spaces FROM SHELTER WHERE shelter_id=%s', [self.shelter])
            self.assertEqual(cur.fetchone(), (10,))

    def test_ineligible_and_stale_destinations_leave_data_intact(self):
        for dest, status in ((self.destination, 409), (999999, 404), (True, 400), ('1', 400), (0, 400)):
            before = self.snapshot()
            self.assertEqual(self.transfer(dest).status_code, status)
            self.assertEqual(self.snapshot(), before)
        for sql in ("UPDATE SHELTER SET operating_status='Closed' WHERE shelter_id=%s",
                    "UPDATE SHELTER SET operating_status='Open',capacity=1,available_spaces=1 WHERE shelter_id=%s",
                    "UPDATE SHELTER SET capacity=10,available_spaces=10 WHERE shelter_id=%s",
                    'DELETE FROM MANAGES WHERE shelter_id=%s'):
            with connection.cursor() as cur:
                cur.execute(sql, [self.shelter])
            if 'capacity=10' in sql:
                continue
            before = self.snapshot()
            self.assertEqual(self.transfer().status_code, 409)
            self.assertEqual(self.snapshot(), before)
        with connection.cursor() as cur:
            cur.execute("UPDATE PLACEMENT SET status='Reserved',arrival_time=NULL WHERE registration_id=%s AND placement_no=2", [self.registration])
        self.assertEqual(self.transfer().status_code, 409)

    def test_rollback_and_guards(self):
        before = self.snapshot()
        def fail_after_both(shelter_id):
            recalculate_availability(shelter_id)
            if shelter_id == self.shelter:
                raise ValueError('Forced destination failure.')
        with patch('staff.placements.recalculate_availability', side_effect=fail_after_both):
            self.assertEqual(self.transfer().status_code, 409)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(self.client.get(self.url).status_code, 405)
        self.assertEqual(Client().post(self.url).status_code, 401)
        csrf = Client(enforce_csrf_checks=True)
        csrf.cookies = self.client.cookies.copy()
        self.assertEqual(csrf.post(self.url, '{}', content_type='application/json').status_code, 403)
        self.client.post('/api/auth/login', json.dumps({'login_email':'holder@example.com','password':t.PASSWORD}), content_type='application/json')
        self.assertEqual(self.transfer().status_code, 403)


class BackendJourneyTests(TestCase):
    def test_auth_notice_reservation_transfer_and_cancellation(self):
        zone = t.make_zone()
        household, member, _ = t.make_household(zone)
        staff = t.make_staff()
        staff_client, household_client = Client(enforce_csrf_checks=True), Client(enforce_csrf_checks=True)

        def write(client, url, data=None, status=200, method='post'):
            client.get('/api/auth/csrf')
            response = getattr(client, method)(url, json.dumps(data or {}), content_type='application/json',
                HTTP_X_CSRFTOKEN=client.cookies['csrftoken'].value)
            self.assertEqual(response.status_code, status, response.content)
            return response.json()

        write(staff_client, '/api/staff/auth/login', {'login_email':'staff@example.com','password':t.PASSWORD})
        write(household_client, '/api/auth/login', {'login_email':'holder@example.com','password':t.PASSWORD})
        self.assertEqual(staff_client.get('/api/auth/me').status_code, 200)
        event = write(staff_client, '/api/staff/events', {'name':'Journey','event_type':'Flood','start_date':'2026-12-01'}, 201)
        eid = event['event_id']
        notice = write(staff_client, '/api/staff/notices', {'event_id':eid,'title':'Evacuate','message':'Go to shelter','zone_ids':[zone.pk]}, 201)
        write(staff_client, f"/api/staff/notices/{notice['notice_id']}", {'message':'Go to a staffed shelter'}, method='patch')
        self.assertEqual(household_client.get('/api/notices', {'scope':'mine'}).status_code, 200)
        self.assertIn('Go to a staffed shelter', household_client.get('/api/notices', {'scope':'mine'}).content.decode())
        self.assertEqual(staff_client.get('/api/staff/events').status_code, 200)
        shelters = []
        for name in ('Source', 'Destination'):
            row = write(staff_client, '/api/staff/shelters', {'name':name,'address':'Demo','capacity':4,'operating_status':'Open','staff_ids':[staff.pk]}, 201)
            shelters.append(row['shelter_id'])
        write(staff_client, f'/api/staff/shelters/{shelters[0]}', {'name':'Source updated'}, method='patch')
        payload = {'event_id':eid,'shelter_id':shelters[0],'member_ids':[member.pk]}
        rid = write(household_client, '/api/registrations/create', payload, 201)['registration_id']
        # Household cancel/reactivate before arrival, then staff cancel/reactivate.
        write(household_client, f'/api/registrations/{rid}/cancel')
        self.assertEqual(write(household_client, '/api/registrations/create', payload, 201)['registration_id'], rid)
        base = f'/api/staff/registrations/{rid}/placements'
        write(staff_client, base+'/2/cancel')
        write(household_client, '/api/registrations/create', payload, 201)
        write(staff_client, f'/api/staff/events/{eid}', {'status':'Closed'}, method='patch')
        write(staff_client, base+'/3/check-in')
        self.assertEqual(staff_client.get('/api/staff/shelters', {'transfer_registration_id':rid}).status_code, 200)
        moved = write(staff_client, base+'/3/transfer', {'destination_shelter_id':shelters[1]}, 201)
        self.assertEqual(moved['current_placement']['status'], 'Reserved')
        household_view = household_client.get(f'/api/registrations/{rid}').json()
        self.assertEqual(household_view['placements'][-1]['status'], 'Reserved')
        self.assertEqual(write(staff_client, base+'/4/check-in')['current_placement']['status'], 'Arrived')
        self.assertIsNone(write(staff_client, base+'/4/check-out')['current_placement'])
        for path in ('/api/staff/registrations', f'/api/staff/registrations/{rid}', f'/api/staff/shelters/{shelters[1]}/placements?view=history'):
            self.assertEqual(staff_client.get(path).status_code, 200)
        with connection.cursor() as cur:
            cur.execute('SELECT available_spaces FROM SHELTER ORDER BY shelter_id')
            self.assertEqual(cur.fetchall(), ((4,), (4,)))
        write(staff_client, '/api/auth/logout')
        self.assertEqual(staff_client.get('/api/staff/events').status_code, 401)
