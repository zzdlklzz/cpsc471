import json

from django.db import connection
from django.test import TestCase

from core import testing as t
from core.routines import call_read
from staff import test_registration_reads as reads


class ReadProcedureTests(TestCase):
    setUp = reads.RegistrationReadTests.setUp

    def test_eligibility_counts_and_exclusions(self):
        t.make_staff('second@example.com')
        with connection.cursor() as cur:
            cur.execute('INSERT INTO MANAGES SELECT staff_id,%s FROM STAFF', [self.destination])
        rows = call_read('eb_eligible_shelters', [8, None])
        self.assertEqual(len(rows), 1)
        self.assertEqual((rows[0][0], int(rows[0][5]), int(rows[0][6])), (self.destination, 2, 0))
        for args in ([9, None], [0, None], [8, self.destination]):
            self.assertEqual(call_read('eb_eligible_shelters', args), ())
        with connection.cursor() as cur:
            cur.execute("UPDATE SHELTER SET operating_status='Closed' WHERE shelter_id=%s", [self.destination])
        self.assertEqual(call_read('eb_eligible_shelters', [1, None]), ())

    def test_household_event_scope_and_reads_leave_data_unchanged(self):
        other, _, _ = t.make_household(self.zone, 'other@example.com')
        with connection.cursor() as cur:
            cur.execute('INSERT INTO REGISTRATION(household_id,event_id) VALUES (%s,%s)', [other.pk, self.event.pk])
            cur.execute('SELECT * FROM REGISTRATION ORDER BY registration_id')
            before = cur.fetchall()
        rows = call_read('eb_registrations', [self.household.pk, self.event.pk, None])
        self.assertEqual([r[0] for r in rows], [self.registration])
        self.assertEqual(call_read('eb_registrations', [other.pk, None, self.registration]), ())
        self.assertEqual(call_read('eb_registrations', [self.household.pk, 999999, None]), ())
        self.client.post('/api/auth/login', json.dumps({
            'login_email': 'holder@example.com', 'password': t.PASSWORD}),
            content_type='application/json')
        response = self.client.get('/api/registrations', {'household_id': other.pk})
        self.assertEqual(response.status_code, 200)
        self.assertEqual({r['registration_id'] for r in response.json()['registrations']},
                         {self.registration, self.empty})
        self.assertEqual(self.client.get('/api/shelters', {'group_size': 2147483648}).status_code, 400)
        with connection.cursor() as cur:
            cur.execute('SELECT * FROM REGISTRATION ORDER BY registration_id')
            self.assertEqual(cur.fetchall(), before)

    def test_occupants_are_people_in_latest_arrived_placement_only(self):
        self.assertEqual(call_read('eb_current_occupants', [self.destination, None]), ())
        with connection.cursor() as cur:
            cur.execute("UPDATE PLACEMENT SET status='Arrived' WHERE registration_id=%s AND placement_no=2", [self.registration])
        rows = call_read('eb_current_occupants', [self.destination, self.event.pk])
        self.assertEqual([r[2] for r in rows], [self.member.pk, self.second.pk])
        self.assertEqual(call_read('eb_current_occupants', [self.destination, self.other_event.pk]), ())
        with connection.cursor() as cur:
            cur.execute("INSERT INTO PLACEMENT(registration_id,placement_no,shelter_id,status) VALUES (%s,3,%s,'Reserved')", [self.registration, self.shelter])
        self.assertEqual(call_read('eb_current_occupants', [self.destination, None]), ())
