import json
from django.db import connection
from django.test import TestCase
from core import testing as t


class RegistrationLifecycleTests(TestCase):
    def test_booking_edit_cancel_reactivate(self):
        household, member, _ = t.make_household(t.make_zone())
        event = t.make_event()
        staff = t.make_staff()
        self.client.post('/api/auth/login', json.dumps({'login_email':'holder@example.com','password':t.PASSWORD}), content_type='application/json')
        with connection.cursor() as cur:
            cur.execute("INSERT INTO SHELTER(name,address,capacity,available_spaces) VALUES ('Test','Address',10,10)")
            shelter = cur.lastrowid
            cur.execute('INSERT INTO MANAGES(staff_id,shelter_id) VALUES (%s,%s)',[staff.pk,shelter])
        payload={'event_id':event.pk,'shelter_id':shelter,'member_ids':[member.pk]}
        def book():
            return self.client.post('/api/registrations/create',json.dumps(payload),content_type='application/json')
        response=book()
        self.assertEqual(response.status_code,201,response.content)
        registration=response.json()['registration_id']
        self.assertEqual(book().status_code,409)
        response=self.client.patch(f'/api/registrations/{registration}/participants',json.dumps({'member_ids':[member.pk]}),content_type='application/json')
        self.assertEqual(response.status_code,200,response.content)
        self.assertEqual(self.client.post(f'/api/registrations/{registration}/cancel').status_code,200)
        self.assertEqual(self.client.post(f'/api/registrations/{registration}/cancel').status_code,409)
        response=book()
        self.assertEqual(response.status_code,201,response.content)
        self.assertEqual(response.json()['registration_id'],registration)
        detail=self.client.get(f'/api/registrations/{registration}').json()
        self.assertEqual(detail['registration']['status'],'Active')
        self.assertEqual([p['status'] for p in detail['placements']],['Cancelled','Reserved'])
        with connection.cursor() as cur:
            cur.execute('SELECT available_spaces FROM SHELTER WHERE shelter_id=%s',[shelter])
            self.assertEqual(cur.fetchone()[0],9)
