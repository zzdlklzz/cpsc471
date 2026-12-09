from django.contrib.auth.hashers import check_password
from django.db import transaction
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from core.auth_helpers import api_error, get_current_user, read_json, set_current_user, staff_required
from core.models import EmergencyEvent, EvacuationNotice, NoticeZone, Staff

from .shelters import save_shelter, validate_shelter
from .queries import event_overview, registration_overview, shelter_identity
from .serializers import event_to_dict, notice_to_dict, validate_event, validate_notice


@require_http_methods(["POST"])
def login(request):
    data = read_json(request)
    if data is None:
        return api_error(400, "Send JSON data.")
    email = data.get("login_email")
    email = email.strip().lower() if isinstance(email, str) else ""
    password = data.get("password")
    if not email or not isinstance(password, str) or not password:
        return api_error(400, "Enter your email and password.")

    staff = Staff.objects.filter(login_email__iexact=email).first()
    if staff is not None and check_password(password, staff.password_hash):
        set_current_user(request, {"role": "staff", "staff_id": staff.staff_id})
        return JsonResponse(get_current_user(request))
    return api_error(401, "The email or password is not correct.")


@staff_required
@require_http_methods(["GET", "POST"])
def events(request):
    if request.method == "POST":
        data = read_json(request)
        if data is None:
            return api_error(400, "Send JSON data.")
        clean, errors = validate_event(data)
        if errors:
            return api_error(400, "Please correct the highlighted fields.", errors)
        event = EmergencyEvent.objects.create(**clean)
        return JsonResponse(event_to_dict(event), status=201)
    status = request.GET.get("status")
    if status is not None and status not in ("Active", "Closed"):
        return api_error(400, "Choose Active or Closed for status.")
    return JsonResponse({"events": event_overview(status)})


@staff_required
@require_http_methods(["PATCH"])
def event_detail(request, event_id):
    event = EmergencyEvent.objects.filter(pk=event_id).first()
    if event is None:
        return api_error(404, "This event was not found.")
    data = read_json(request)
    if data is None:
        return api_error(400, "Send JSON data.")
    clean, errors = validate_event(data, instance=event)
    if errors:
        return api_error(400, "Please correct the highlighted fields.", errors)
    for field, value in clean.items():
        setattr(event, field, value)
    if clean:
        event.save(update_fields=list(clean))
    return JsonResponse(event_to_dict(event))


@staff_required
@require_http_methods(["POST"])
def notices(request):
    data = read_json(request)
    if data is None:
        return api_error(400, "Send JSON data.")
    clean, errors = validate_notice(data)
    if errors:
        return api_error(400, "Please correct the highlighted fields.", errors)
    zone_ids = clean.pop("zone_ids")
    with transaction.atomic():
        notice = EvacuationNotice.objects.create(
            **clean, staff_id=request.current_user["staff_id"],
            published_at=timezone.now().replace(microsecond=0))
        NoticeZone.objects.bulk_create([NoticeZone(notice=notice, zone_id=z) for z in zone_ids])
    return JsonResponse(notice_to_dict(notice), status=201)


@staff_required
@require_http_methods(["PATCH"])
def notice_detail(request, notice_id):
    notice = EvacuationNotice.objects.filter(pk=notice_id).first()
    if notice is None:
        return api_error(404, "This notice was not found.")
    data = read_json(request)
    if data is None:
        return api_error(400, "Send JSON data.")
    clean, errors = validate_notice(data, instance=notice)
    if errors:
        return api_error(400, "Please correct the highlighted fields.", errors)
    zone_ids = clean.pop("zone_ids", None)
    with transaction.atomic():
        for field, value in clean.items():
            setattr(notice, field, value)
        if clean:
            notice.save(update_fields=list(clean))
        if zone_ids is not None:
            NoticeZone.objects.filter(notice=notice).delete()
            NoticeZone.objects.bulk_create([NoticeZone(notice=notice, zone_id=z) for z in zone_ids])
    return JsonResponse(notice_to_dict(notice))


def _read_id_filters(request, names):
    filters = {}
    for name in names:
        raw = request.GET.get(name)
        if raw is not None:
            if len(raw) > 10 or not raw.isascii() or not raw.isdecimal() or not 0 < int(raw) <= 2147483647:
                return None
            filters[name] = int(raw)
    return filters


@staff_required
@require_http_methods(["GET"])
def registrations(request):
    filters = _read_id_filters(request, ("event_id", "registration_id"))
    if filters is None:
        return api_error(400, "Use positive integer IDs for filters.")
    rows = registration_overview(**filters)
    return JsonResponse({"registrations": [{k: v for k, v in row.items() if k != "placements"} for row in rows]})


@staff_required
@require_http_methods(["GET"])
def registration_detail(request, registration_id):
    rows = registration_overview(registration_id=registration_id)
    if not rows:
        return api_error(404, "This registration was not found.")
    return JsonResponse(rows[0])


@staff_required
@require_http_methods(["GET"])
def shelter_placements(request, shelter_id):
    filters = _read_id_filters(request, ("event_id",))
    view = request.GET.get("view", "reservations")
    if filters is None or view not in ("reservations", "occupants", "history"):
        return api_error(400, "Choose a valid view and positive integer event ID.")
    shelter = shelter_identity(shelter_id)
    if shelter is None:
        return api_error(404, "This shelter was not found.")
    occupant_keys = None
    if view == 'occupants':
        from core.routines import call_read
        occupant_keys = {(r[0], r[1]) for r in call_read(
            'eb_current_occupants', [shelter_id, filters.get('event_id')])}
    placements = []
    for row in registration_overview(**filters):
        for placement in row['placements']:
            if placement['shelter']['shelter_id'] != shelter_id:
                continue
            if occupant_keys is not None:
                if (placement['registration_id'], placement['placement_no']) not in occupant_keys:
                    continue
            elif view != 'history':
                expected = 'Reserved' if view == 'reservations' else 'Arrived'
                if placement != row['current_placement'] or placement['status'] != expected:
                    continue
            placements.append({**placement, 'registration_status': row['status'],
                               **{k: row[k] for k in ('household', 'event', 'contact', 'participants', 'participant_count')}})
    return JsonResponse({'shelter': shelter, 'view': view, 'placements': placements})


@staff_required
@require_http_methods(["GET", "POST"])
def shelters(request):
    if request.method == "POST":
        return _write_shelter(request)
    from registrations.capacity import shelter_overview, eligible_shelters
    from core.models import Staff

    filters = _read_id_filters(request, ('transfer_registration_id',))
    if filters is None:
        return api_error(400, "Use a positive integer registration ID.")
    registration_id = filters.get('transfer_registration_id')
    if registration_id is None:
        rows = shelter_overview()
    else:
        registrations = registration_overview(registration_id=registration_id)
        if not registrations:
            return api_error(404, "This registration was not found.")
        registration = registrations[0]
        current = registration['current_placement']
        if not current or current['status'] != 'Arrived' or registration['participant_count'] < 1:
            return api_error(409, "Transfers require a current arrived group.")
        rows = eligible_shelters(registration['participant_count'], current['shelter']['shelter_id'])
    staff = list(Staff.objects.order_by('name', 'staff_id').values('staff_id', 'name'))
    return JsonResponse({'shelters': rows, 'staff': staff})


def _write_shelter(request, shelter_id=None):
    data = read_json(request)
    if data is None:
        return api_error(400, "Send JSON data.")
    clean, errors = validate_shelter(data, partial=shelter_id is not None)
    if errors:
        return api_error(400, "Please correct the highlighted fields.", errors)
    try:
        result = save_shelter(clean, shelter_id)
    except LookupError as exc:
        return api_error(404, str(exc))
    except ValueError as exc:
        return api_error(409, str(exc))
    return JsonResponse(result, status=201 if shelter_id is None else 200)


@staff_required
@require_http_methods(["PATCH"])
def shelter_detail(request, shelter_id):
    return _write_shelter(request, shelter_id)


def _record_placement_action(request, registration_id, placement_no, *, arriving):
    from .placements import record_arrival_or_departure

    data = read_json(request)
    if data is None or data:
        return api_error(400, 'Send an empty JSON object; timestamps are recorded automatically.')
    try:
        result = record_arrival_or_departure(registration_id, placement_no, arriving=arriving)
    except LookupError as exc:
        return api_error(404, str(exc))
    except ValueError as exc:
        return api_error(409, str(exc))
    return JsonResponse(result)


@staff_required
@require_http_methods(['POST'])
def placement_check_in(request, registration_id, placement_no):
    return _record_placement_action(request, registration_id, placement_no, arriving=True)


@staff_required
@require_http_methods(['POST'])
def placement_check_out(request, registration_id, placement_no):
    return _record_placement_action(request, registration_id, placement_no, arriving=False)


@staff_required
@require_http_methods(['POST'])
def placement_cancel(request, registration_id, placement_no):
    from registrations.cancellation import cancel_reservation

    data = read_json(request)
    if data is None or data:
        return api_error(400, 'Send an empty JSON object.')
    try:
        cancel_reservation(registration_id, placement_no, request.current_user)
    except LookupError as exc:
        return api_error(404, str(exc))
    except ValueError as exc:
        return api_error(409, str(exc))
    return JsonResponse(registration_overview(registration_id=registration_id)[0])


@staff_required
@require_http_methods(['POST'])
def placement_transfer(request, registration_id, placement_no):
    from .placements import transfer_group

    data = read_json(request)
    destination_id = data.get('destination_shelter_id') if data is not None else None
    if type(destination_id) is not int or not 0 < destination_id <= 2147483647:
        return api_error(400, 'Choose a positive integer destination shelter ID.')
    try:
        result = transfer_group(registration_id, placement_no, destination_id)
    except LookupError as exc:
        return api_error(404, str(exc))
    except ValueError as exc:
        return api_error(409, str(exc))
    return JsonResponse(result, status=201)
