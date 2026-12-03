"""Staff arrival/departure writes; reservations already consume capacity."""
from django.db import connection, transaction

from registrations.capacity import recalculate_availability
from .queries import registration_overview


def record_arrival_or_departure(registration_id, placement_no, *, arriving):
    with transaction.atomic():
        rows = registration_overview(registration_id=registration_id)
        if not rows:
            raise LookupError('This registration was not found.')
        registration = rows[0]
        if not any(p['placement_no'] == placement_no for p in registration['placements']):
            raise LookupError('This placement was not found.')
        current = registration['current_placement']
        expected = 'Reserved' if arriving else 'Arrived'
        if not current or current['placement_no'] != placement_no or current['status'] != expected:
            raise ValueError(f'This action requires the current {expected} placement of an Active registration.')
        with connection.cursor() as cursor:
            if arriving:
                cursor.execute("""UPDATE PLACEMENT SET status='Arrived',arrival_time=NOW()
                    WHERE registration_id=%s AND placement_no=%s""", [registration_id, placement_no])
            else:
                cursor.execute("""UPDATE PLACEMENT SET status='Departed',departure_time=NOW()
                    WHERE registration_id=%s AND placement_no=%s""", [registration_id, placement_no])
        recalculate_availability(current['shelter']['shelter_id'])
        return registration_overview(registration_id=registration_id)[0]


def transfer_group(registration_id, placement_no, destination_shelter_id):
    from registrations.capacity import shelter_capacity, is_eligible

    with transaction.atomic():
        rows = registration_overview(registration_id=registration_id)
        if not rows:
            raise LookupError('This registration was not found.')
        registration = rows[0]
        if not any(p['placement_no'] == placement_no for p in registration['placements']):
            raise LookupError('This placement was not found.')
        current = registration['current_placement']
        if not current or current['placement_no'] != placement_no or current['status'] != 'Arrived':
            raise ValueError('Transfer requires the current Arrived placement of an Active registration.')
        source_id = current['shelter']['shelter_id']
        if source_id == destination_shelter_id:
            raise ValueError('Choose a different destination shelter.')
        destination = shelter_capacity(destination_shelter_id)
        if destination is None:
            raise LookupError('This destination shelter was not found.')
        if not is_eligible(destination, registration['participant_count']):
            raise ValueError('The destination must be open, staffed and have space for the entire group.')
        next_no = max(p['placement_no'] for p in registration['placements']) + 1
        with connection.cursor() as cursor:
            cursor.execute("""UPDATE PLACEMENT SET status='Transferred',departure_time=NOW()
                WHERE registration_id=%s AND placement_no=%s""", [registration_id, placement_no])
            cursor.execute("""INSERT INTO PLACEMENT
                (registration_id,placement_no,shelter_id,status,arrival_time,departure_time)
                VALUES (%s,%s,%s,'Reserved',NULL,NULL)""", [registration_id, next_no, destination_shelter_id])
        recalculate_availability(source_id)
        recalculate_availability(destination_shelter_id)
        return registration_overview(registration_id=registration_id)[0]
