"""Install and consume the three application read procedures."""
from django.conf import settings
from django.db import OperationalError, connection

ROUTINE_NAMES = ('eb_eligible_shelters', 'eb_registrations', 'eb_current_occupants')
MISSING_ROUTINE = 1305  # MySQL: PROCEDURE ... does not exist


class RoutinesNotInstalled(RuntimeError):
    """The database has the tables but not the read procedures from sql/routines.sql."""

    def __init__(self, name):
        super().__init__(
            f"The database procedure {name} is not installed. From backend/, run "
            "'python manage.py install_routines' (this keeps all table data), then refresh the page.")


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
    if name not in ROUTINE_NAMES:
        raise ValueError('Unknown read procedure.')
    with connection.cursor() as cursor:
        try:
            cursor.callproc(name, arguments)
        except OperationalError as error:
            if error.args and error.args[0] == MISSING_ROUTINE:
                raise RoutinesNotInstalled(name) from error
            raise
        rows = cursor.fetchall()
        # MySQL adds an empty result set after CALL. Drain it before cursor reuse.
        while cursor.nextset():
            pass
    return rows


def missing_routines():
    """Names of the read procedures that are not installed in the current database."""
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT ROUTINE_NAME FROM information_schema.ROUTINES"
            " WHERE ROUTINE_SCHEMA = DATABASE() AND ROUTINE_TYPE = 'PROCEDURE'")
        installed = {row[0].lower() for row in cursor.fetchall()}
    return [name for name in ROUTINE_NAMES if name not in installed]
