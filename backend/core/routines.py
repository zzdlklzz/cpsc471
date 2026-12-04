"""Install and consume the three application read procedures."""
from django.conf import settings
from django.db import connection


def install_routines():
    if connection.in_atomic_block:
        raise RuntimeError("Install routines outside application transactions.")
    # This file deliberately contains single-statement routines, no BEGIN/END bodies.
    sql = (settings.BASE_DIR / 'sql' / 'routines.sql').read_text()
    sql = '\n'.join(line for line in sql.splitlines() if not line.lstrip().startswith('--'))
    with connection.cursor() as cursor:
        for statement in sql.split(';'):
            if statement.strip():
                cursor.execute(statement)


def call_read(name, arguments):
    if name not in {'eb_eligible_shelters', 'eb_registrations', 'eb_current_occupants'}:
        raise ValueError('Unknown read procedure.')
    with connection.cursor() as cursor:
        cursor.callproc(name, arguments)
        rows = cursor.fetchall()
        # MySQL adds an empty result set after CALL. Drain it before cursor reuse.
        while cursor.nextset():
            pass
    return rows
