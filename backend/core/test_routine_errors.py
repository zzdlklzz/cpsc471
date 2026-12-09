"""My Shelter must explain a missing read procedure instead of failing with a bare 500."""
import json
from unittest import mock

from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import OperationalError
from django.db.backends.utils import CursorWrapper
from django.test import TestCase

from core import testing as t
from core.routines import RoutinesNotInstalled, call_read, missing_routines


def _missing_procedure(self, name, args=()):
    raise OperationalError(1305, f"PROCEDURE test.{name} does not exist")


class MissingRoutineTests(TestCase):
    def setUp(self):
        zone = t.make_zone()
        t.make_household(zone)
        self.client.post('/api/auth/login', json.dumps({
            'login_email': 'holder@example.com', 'password': t.PASSWORD}), content_type='application/json')

    def test_installed_routines_serve_my_shelter(self):
        self.assertEqual(missing_routines(), [])
        response = self.client.get('/api/registrations')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'registrations': []})

    def test_missing_routine_is_reported_as_json_with_the_fix(self):
        with mock.patch.object(CursorWrapper, 'callproc', _missing_procedure):
            with self.assertRaises(RoutinesNotInstalled):
                call_read('eb_registrations', [1, None, None])
            response = self.client.get('/api/registrations')
        self.assertEqual(response.status_code, 503)
        message = response.json()['error']
        self.assertIn('eb_registrations', message)
        self.assertIn('install_routines', message)

    def test_other_database_errors_are_not_hidden(self):
        def broken(self, name, args=()):
            raise OperationalError(2013, 'Lost connection to MySQL server during query')
        with mock.patch.object(CursorWrapper, 'callproc', broken):
            with self.assertRaises(OperationalError) as caught:
                call_read('eb_registrations', [1, None, None])
        self.assertNotIsInstance(caught.exception, RoutinesNotInstalled)

    def test_check_schema_names_missing_routines(self):
        with mock.patch('core.management.commands.check_schema.missing_routines',
                        return_value=['eb_registrations']):
            with self.assertRaisesMessage(CommandError, 'install_routines'):
                call_command('check_schema', stdout=mock.MagicMock())
