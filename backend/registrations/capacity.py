"""Shared participant-based capacity reads and transactional recalculation."""
from django.db import connection


def shelter_overview(*, group_size=None, exclude_shelter_id=None):
    """Return all settings with live counts; never modify stored availability."""
    with connection.cursor() as cursor:
        if group_size is None:
            cursor.execute("""SELECT s.shelter_id,s.name,s.address,s.capacity,s.operating_status,
                COALESCE(c.reserved_count,0),COALESCE(c.occupied_count,0)
                FROM SHELTER s LEFT JOIN (
                    SELECT p.shelter_id,
                        SUM(p.status='Reserved') AS reserved_count,
                        SUM(p.status='Arrived') AS occupied_count
                    FROM PLACEMENT p JOIN REGISTRATION_MEMBER rm
                        ON rm.registration_id=p.registration_id
                    WHERE p.status IN ('Reserved','Arrived') GROUP BY p.shelter_id
                ) c ON c.shelter_id=s.shelter_id ORDER BY s.name,s.shelter_id""")
            rows = cursor.fetchall()
        else:
            from core.routines import call_read
            rows = call_read('eb_eligible_shelters', [group_size, exclude_shelter_id])
        shelters = []
        for row in rows:
            item = dict(zip(('shelter_id','name','address','capacity','operating_status',
                             'reserved_count','occupied_count'),row))
            item['reserved_count'] = int(item['reserved_count'])
            item['occupied_count'] = int(item['occupied_count'])
            item['available_spaces'] = item['capacity'] - item['reserved_count'] - item['occupied_count']
            item['assigned_staff'] = []
            shelters.append(item)
        by_id = {s['shelter_id']: s for s in shelters}
        cursor.execute('SELECT m.shelter_id,s.staff_id,s.name FROM MANAGES m JOIN STAFF s ON s.staff_id=m.staff_id ORDER BY s.name,s.staff_id')
        for shelter_id, staff_id, name in cursor.fetchall():
            if shelter_id not in by_id:
                continue
            by_id[shelter_id]['assigned_staff'].append({'staff_id':staff_id,'name':name})
    return shelters


def shelter_capacity(shelter_id):
    return next((s for s in shelter_overview() if s['shelter_id'] == shelter_id), None)


def is_eligible(shelter, group_size):
    return (group_size > 0 and shelter['operating_status'] == 'Open'
            and bool(shelter['assigned_staff']) and shelter['available_spaces'] >= group_size)


def eligible_shelters(group_size, exclude_shelter_id=None):
    return shelter_overview(group_size=group_size, exclude_shelter_id=exclude_shelter_id)


def recalculate_availability(shelter_id):
    """Caller owns the transaction; an error must roll back its related writes."""
    if not connection.in_atomic_block:
        raise RuntimeError('Availability recalculation requires a transaction.')
    shelter = shelter_capacity(shelter_id)
    if shelter is None:
        raise ValueError('Shelter does not exist.')
    if not 0 <= shelter['available_spaces'] <= shelter['capacity']:
        raise ValueError('Shelter capacity is inconsistent.')
    with connection.cursor() as cursor:
        cursor.execute('UPDATE SHELTER SET available_spaces=%s WHERE shelter_id=%s',
                       [shelter['available_spaces'], shelter_id])
    return shelter['available_spaces']
