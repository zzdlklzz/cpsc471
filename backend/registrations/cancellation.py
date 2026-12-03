"""Shared pre-check-in cancellation for authenticated household/staff actors."""
from django.db import connection, transaction

from .capacity import recalculate_availability


def cancel_reservation(registration_id, expected_placement_no, actor):
    """Actor comes from an auth guard; None placement selects latest for household API."""
    role = actor.get('role')
    if role not in ('household', 'staff'):
        raise PermissionError('You do not have access to this action.')
    with transaction.atomic():
        with connection.cursor() as cursor:
            cursor.execute('SELECT household_id,status FROM REGISTRATION WHERE registration_id=%s', [registration_id])
            registration = cursor.fetchone()
            if registration is None or (role == 'household' and registration[0] != actor['household_id']):
                raise LookupError('This registration was not found.')
            cursor.execute('''SELECT placement_no,shelter_id,status,arrival_time,departure_time
                FROM PLACEMENT WHERE registration_id=%s ORDER BY placement_no''', [registration_id])
            placements = cursor.fetchall()
            if expected_placement_no is not None and not any(p[0] == expected_placement_no for p in placements):
                raise LookupError('This placement was not found.')
            if registration[1] != 'Active' or not placements:
                raise ValueError('Cancellation requires an Active registration with a reserved placement.')
            latest = placements[-1]
            if expected_placement_no is not None and latest[0] != expected_placement_no:
                raise ValueError('This placement is no longer current.')
            if any(p[3] is not None or p[2] in ('Arrived', 'Departed', 'Transferred') for p in placements):
                raise ValueError('A registration cannot be cancelled after check-in.')
            if latest[2] != 'Reserved' or latest[4] is not None:
                raise ValueError('This placement is no longer reserved.')
            if role == 'household':
                cursor.execute("UPDATE REGISTRATION SET status='Cancelled',submitter_id=%s WHERE registration_id=%s",
                               [actor['member_id'], registration_id])
            else:
                cursor.execute("UPDATE REGISTRATION SET status='Cancelled' WHERE registration_id=%s", [registration_id])
            cursor.execute("UPDATE PLACEMENT SET status='Cancelled' WHERE registration_id=%s AND placement_no=%s",
                           [registration_id, latest[0]])
        recalculate_availability(latest[1])
