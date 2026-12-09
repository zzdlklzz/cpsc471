"""Shelter settings writes using the shared capacity calculation."""
from django.db import connection, transaction

from core.models import Staff
from registrations.capacity import recalculate_availability, shelter_capacity


def validate_shelter(data, partial=False):
    clean, errors = {}, {}
    if 'available_spaces' in data:
        errors['available_spaces'] = 'Available spaces are calculated automatically.'
    for field, limit in (('name', 100), ('address', 150)):
        if partial and field not in data:
            continue
        value = data.get(field)
        if not isinstance(value, str) or not value.strip() or len(value.strip()) > limit:
            errors[field] = f'Enter a nonblank string of at most {limit} characters.'
        else:
            clean[field] = value.strip()
    if not partial or 'capacity' in data:
        value = data.get('capacity')
        if type(value) is not int or not 0 < value <= 2147483647:
            errors['capacity'] = 'Enter a positive integer capacity up to 2147483647.'
        else:
            clean['capacity'] = value
    if not partial or 'operating_status' in data:
        value = data.get('operating_status')
        if value not in ('Open', 'Closed'):
            errors['operating_status'] = 'Choose Open or Closed.'
        else:
            clean['operating_status'] = value
    if not partial or 'staff_ids' in data:
        ids = data.get('staff_ids')
        if not isinstance(ids, list) or any(type(i) is not int or not 0 < i <= 2147483647 for i in ids):
            errors['staff_ids'] = 'Send a list of valid staff IDs.'
        else:
            ids = list(dict.fromkeys(ids))
            if Staff.objects.filter(pk__in=ids).count() != len(ids):
                errors['staff_ids'] = 'One or more staff members were not found.'
            else:
                clean['staff_ids'] = ids
    return clean, errors


def save_shelter(clean, shelter_id=None):
    """Return the updated DTO; reject conflicts before any settings writes."""
    with transaction.atomic():
        current = shelter_capacity(shelter_id) if shelter_id is not None else None
        if shelter_id is not None and current is None:
            raise LookupError('This shelter was not found.')
        with connection.cursor() as cursor:
            if current is not None:
                final = {**current, **clean}
                if final['capacity'] < current['reserved_count'] + current['occupied_count']:
                    raise ValueError('Capacity cannot be below the reserved and occupied person count.')
                cursor.execute("SELECT 1 FROM PLACEMENT WHERE shelter_id=%s AND status IN ('Reserved','Arrived') LIMIT 1", [shelter_id])
                has_active = cursor.fetchone() is not None
                staff_ids = clean.get('staff_ids', [s['staff_id'] for s in current['assigned_staff']])
                if has_active and (final['operating_status'] == 'Closed' or not staff_ids):
                    raise ValueError('A shelter with active placements must remain open and staffed.')
                # Keep the row valid under MySQL's spaces <= capacity CHECK during a reduction.
                cursor.execute('UPDATE SHELTER SET name=%s,address=%s,capacity=%s,operating_status=%s,available_spaces=%s WHERE shelter_id=%s',
                               [final['name'], final['address'], final['capacity'], final['operating_status'],
                                final['capacity'] - current['reserved_count'] - current['occupied_count'], shelter_id])
            else:
                cursor.execute('INSERT INTO SHELTER (name,address,capacity,operating_status,available_spaces) VALUES (%s,%s,%s,%s,%s)',
                               [clean['name'], clean['address'], clean['capacity'], clean['operating_status'], clean['capacity']])
                shelter_id = cursor.lastrowid
            if 'staff_ids' in clean:
                cursor.execute('DELETE FROM MANAGES WHERE shelter_id=%s', [shelter_id])
                for staff_id in clean['staff_ids']:
                    cursor.execute('INSERT INTO MANAGES (staff_id,shelter_id) VALUES (%s,%s)', [staff_id, shelter_id])
        recalculate_availability(shelter_id)
        return shelter_capacity(shelter_id)
