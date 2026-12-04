import { useEffect, useRef, useState } from "react";
import StaffTransferForm from "../components/StaffTransferForm";
import { api } from "../api/client";
import { filterRegistrations } from "../api/staffRegistrationFilters";
import { getStaffEvents, type EventOverview, returnToLogin } from "../api/staff";

type Person = { member_id: number; first_name: string; last_name: string; phone_number: string | null; email?: string };
type Placement = { registration_id: number; placement_no: number; status: string; created_at: string; arrival_time: string | null; departure_time: string | null; shelter: { shelter_id: number; name: string; address: string } };
type Registration = { submitted_at: string; registration_id: number; status: string; household: { household_id: number }; event: { name: string }; contact: Person | null; participants: Person[]; participant_count: number; current_placement: Placement | null; placements?: Placement[] };
type ShelterResult = { shelter: Placement["shelter"]; placements: (Placement & Registration)[] };

export default function StaffAccommodationPage() {
  const [pending, setPending] = useState(false);
  const submitting = useRef(false);
  const [actionError, setActionError] = useState("");
  const [success, setSuccess] = useState("");
  const [confirmation, setConfirmation] = useState<"cancel" | "check-out" | "transfer" | null>(null);
  const [events, setEvents] = useState<EventOverview[]>([]);
  const [eventsError, setEventsError] = useState("");
  const [eventsLoading, setEventsLoading] = useState(true);
  const [eventsRetry, setEventsRetry] = useState(0);
  const [status, setStatus] = useState("");
  const [placementStatus, setPlacementStatus] = useState("");
  const [sort, setSort] = useState("newest");
  const [applied, setApplied] = useState({ status: "", placement: "", sort: "newest" });
  useEffect(() => {
    let active = true;
    getStaffEvents().then(data => { if (active) setEvents(data); })
      .catch(err => { if (active) { returnToLogin(err); setEventsError(err instanceof Error ? err.message : "Unable to load events."); } })
      .finally(() => { if (active) setEventsLoading(false); });
    return () => { active = false; };
  }, [eventsRetry]);
  const [event, setEvent] = useState("");
  const [registration, setRegistration] = useState("");
  const [query, setQuery] = useState("");
  const [selection, setSelection] = useState<{ kind: "registration" | "shelter"; id: number } | null>(null);
  const [view, setView] = useState("reservations");
  const [rows, setRows] = useState<Registration[]>([]);
  const [detail, setDetail] = useState<Registration | null>(null);
  const [shelter, setShelter] = useState<ShelterResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [retry, setRetry] = useState(0);
  useEffect(() => {
    let active = true;
    const path = selection?.kind === "registration" ? `/staff/registrations/${selection.id}` : selection?.kind === "shelter" ? `/staff/shelters/${selection.id}/placements?view=${view}${new URLSearchParams(query).get("event_id") ? `&event_id=${new URLSearchParams(query).get("event_id")}` : ""}` : `/staff/registrations?${query}`;
    api<{ registrations: Registration[] } | Registration | ShelterResult>(path).then(data => {
      if (!active) return;
      if ("registrations" in data) setRows(data.registrations);
      else if ("shelter" in data) setShelter(data);
      else setDetail(data);
    }).catch(err => { if (active) { returnToLogin(err); setError(err instanceof Error ? err.message : "Unable to load accommodation."); } }).finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [selection, view, query, retry]);
  const visibleRows = filterRegistrations(rows, applied.status, applied.placement, applied.sort);
  function reset() { setConfirmation(null); setActionError(""); setSuccess(""); setLoading(true); setError(""); setDetail(null); setShelter(null); }
  function open(kind: "registration" | "shelter", id: number) { reset(); setSelection({ kind, id }); setView("reservations"); }
  async function act(action: "check-in" | "cancel" | "check-out" | "transfer", destinationId?: number) {
    if (submitting.current || !detail?.current_placement) return;
    submitting.current = true;
    setPending(true);
    setActionError("");
    setSuccess("");
    const current = detail.current_placement;
    try {
      await api<Registration>(`/staff/registrations/${detail.registration_id}/placements/${current.placement_no}/${action}`, "POST", action === "transfer" ? { destination_shelter_id: destinationId } : {});
      reset();
      setSuccess(action === "check-in" ? "Arrival recorded." : action === "cancel" ? "Reservation cancelled." : action === "transfer" ? "Transfer recorded. The destination is reserved; check in on arrival." : "Departure recorded.");
      setRetry(n => n + 1);
    } catch (err) {
      returnToLogin(err);
      setActionError(err instanceof Error ? err.message : "Unable to update placement.");
      if (action !== "transfer") setConfirmation(null);
    } finally {
      submitting.current = false;
      setPending(false);
    }
  }
  const current = detail?.status === "Active" ? detail.current_placement : null;
  const canCancel = current?.status === "Reserved" && !current.departure_time && detail?.placements !== undefined &&
    !detail.placements.some(p => p.arrival_time !== null || ["Arrived", "Departed", "Transferred"].includes(p.status));
  function placement(p: Placement) { return <li key={`${p.registration_id}-${p.placement_no}`}>Placement {p.placement_no}: {p.status} — <button type="button" onClick={() => open("shelter", p.shelter.shelter_id)}>{p.shelter.name}</button><p>{p.shelter.address} · Created: {p.created_at} · Arrival: {p.arrival_time ?? "Not recorded"} · Departure: {p.departure_time ?? "Not recorded"}</p></li>; }
  function people(r: Registration) { return <><p>Contact: {r.contact ? `${r.contact.first_name} ${r.contact.last_name} · ${r.contact.phone_number ?? "No phone"} · ${r.contact.email ?? "No email"}` : "No contact recorded"}</p><p>Participants: {r.participant_count}</p><ul>{r.participants.map(p => <li key={p.member_id}>{p.first_name} {p.last_name} · {p.phone_number ?? "No phone"}</li>)}</ul></>; }
  return <section className="accommodation"><h1>Accommodation</h1><p>Manage arrivals, transfers, pre-check-in cancellations and departures. View registrations and placement history.</p>
    <fieldset className="editor-fields" disabled={pending} aria-busy={pending}>
    <form className="card filters" onSubmit={e => { e.preventDefault(); reset(); setApplied({ status, placement: placementStatus, sort }); setSelection(null); setQuery(new URLSearchParams({ ...(event ? { event_id: event } : {}), ...(registration ? { registration_id: registration } : {}) }).toString()); setRetry(n => n + 1); }}>
      <label>Event<select value={event} disabled={eventsLoading || !!eventsError} onChange={e => setEvent(e.target.value)}><option value="">{eventsLoading ? "Loading events…" : "All events"}</option>{events.map(item => <option key={item.event_id} value={item.event_id}>{item.name} ({item.status})</option>)}</select></label>
      <label>Registration status<select value={status} onChange={e => setStatus(e.target.value)}><option value="">All statuses</option><option>Active</option><option>Cancelled</option></select></label>
      <label>Current placement<select value={placementStatus} onChange={e => setPlacementStatus(e.target.value)}><option value="">All placements</option><option>Reserved</option><option>Arrived</option><option value="none">No current placement</option></select></label>
      <label>Sort by<select value={sort} onChange={e => setSort(e.target.value)}><option value="newest">Newest submitted</option><option value="oldest">Oldest submitted</option><option value="id-asc">Registration ID ascending</option><option value="id-desc">Registration ID descending</option></select></label>
      <label>Registration ID <input type="number" min="1" step="1" value={registration} onChange={e => setRegistration(e.target.value)} /></label><button>Find registrations</button>
    </form>
    {eventsError && <div role="alert"><p>Event options: {eventsError}</p><button onClick={() => { setEventsError(""); setEventsLoading(true); setEventsRetry(n => n + 1); }}>Retry events</button></div>}
    {selection && <button className="secondary" onClick={() => { reset(); setSelection(null); }}>Back to registrations</button>}
    {selection?.kind === "shelter" && <label className="field placement-view">Placement view <select value={view} onChange={e => { reset(); setView(e.target.value); }}><option value="reservations">Reservations</option><option value="occupants">Occupants</option><option value="history">History</option></select></label>}
    {success && <p role="status">{success}</p>}
    {loading ? <p role="status">Loading accommodation…</p> : error ? <div role="alert"><p>{error}</p><button onClick={() => { reset(); setRetry(n => n + 1); }}>Retry loading</button></div> : <>
      {!selection && (visibleRows.length ? <ul>{visibleRows.map(r => <li key={r.registration_id}><button onClick={() => open("registration", r.registration_id)}>Registration {r.registration_id}</button> — Household {r.household.household_id} · {r.event.name} · {r.status} · Submitted {r.submitted_at.replace("T", " ")} · {r.participant_count} participants · {r.current_placement ? `${r.current_placement.shelter.name}: ${r.current_placement.status}` : "No current placement"}</li>)}</ul> : <p>No registrations match these filters.</p>)}
      {detail && <><h2>Registration {detail.registration_id}</h2><p>Household {detail.household.household_id} · {detail.event.name} · {detail.status}</p>{people(detail)}<h3>Current placement</h3>{detail.current_placement ? <ul>{placement(detail.current_placement)}</ul> : <p>No current placement.</p>}<div className="actions">
        {current?.status === "Reserved" && <button onClick={() => act("check-in")}>{pending ? "Saving…" : "Check in"}</button>}
        {canCancel && <button className="secondary" onClick={() => setConfirmation("cancel")}>Cancel reservation</button>}
        {current?.status === "Arrived" && <button onClick={() => setConfirmation("check-out")}>{pending ? "Saving…" : "Check out"}</button>}
        {current?.status === "Arrived" && <button className="secondary" onClick={() => { setActionError(""); setConfirmation("transfer"); }}>Transfer group</button>}
        <button className="secondary" onClick={() => { reset(); setRetry(n => n + 1); }}>Refresh details</button>
      </div>
      {confirmation && confirmation !== "transfer" && <div className="card" role="group" aria-label="Confirm placement action"><p>{confirmation === "cancel" ? "Cancel this reservation for all participants? The household can explicitly reactivate it later." : "Record departure for all participants and release their spaces?"}</p><div className="actions"><button onClick={() => act(confirmation)}>{pending ? "Saving…" : confirmation === "cancel" ? "Confirm cancellation" : "Confirm checkout"}</button><button className="secondary" onClick={() => setConfirmation(null)}>Keep current placement</button></div></div>}
      {confirmation === "transfer" && current?.status === "Arrived" && <StaffTransferForm
        key={`${detail.registration_id}-${current.placement_no}`}
        registrationId={detail.registration_id} participantCount={detail.participant_count}
        sourceName={current.shelter.name} pending={pending}
        onTransfer={destinationId => act("transfer", destinationId)} onCancel={() => setConfirmation(null)} />}
      {actionError && <p role="alert" className="error">{actionError} Refresh details to see the latest placement before trying again.</p>}
      <h3>Placement history</h3>{detail.placements?.length ? <ul>{detail.placements.map(placement)}</ul> : <p>No placement history.</p>}</>}
      {shelter && <><h2>{shelter.shelter.name}</h2><p>{shelter.shelter.address}</p>{shelter.placements.length ? <ul>{shelter.placements.map(p => <li key={`${p.registration_id}-${p.placement_no}`}><button onClick={() => open("registration", p.registration_id)}>Registration {p.registration_id}</button> · Placement {p.placement_no} · {p.status} · {p.event.name}{people(p)}<p>Arrival: {p.arrival_time ?? "Not recorded"} · Departure: {p.departure_time ?? "Not recorded"}</p></li>)}</ul> : <p>No placements in this view.</p>}</>}
    </>}
    </fieldset>
  </section>;
}
