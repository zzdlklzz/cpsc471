import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { getStaffShelters, saveShelter, returnToLogin } from "../api/staff";
import type { StaffShelter, ShelterInput, StaffOption, ShelterOverview } from "../api/staff";
import Field from "../components/Field";
import { useFormErrors } from "../useFormErrors";

function ShelterEditor({ shelter, staff, onSaved, onCancel }: {
  shelter?: StaffShelter; staff: StaffOption[]; onSaved: () => void; onCancel: () => void;
}) {
  const [name, setName] = useState(shelter?.name ?? "");
  const [address, setAddress] = useState(shelter?.address ?? "");
  const [capacity, setCapacity] = useState(shelter ? String(shelter.capacity) : "");
  const [status, setStatus] = useState<ShelterInput["operating_status"]>(shelter?.operating_status ?? "Open");
  const [staffIds, setStaffIds] = useState<number[]>(shelter?.assigned_staff.map(s => s.staff_id) ?? []);
  const [busy, setBusy] = useState(false);
  const errors = useFormErrors();
  async function submit(e: FormEvent) {
    e.preventDefault();
    if (busy) return;
    errors.clear(); setBusy(true);
    const assignmentsChanged = !shelter || staffIds.length !== shelter.assigned_staff.length ||
      shelter.assigned_staff.some(s => !staffIds.includes(s.staff_id));
    try {
      await saveShelter({ name, address, capacity: Number(capacity), operating_status: status,
        ...(assignmentsChanged ? { staff_ids: staffIds } : {}) }, shelter?.shelter_id);
      onSaved();
    } catch (error) { returnToLogin(error); errors.show(error); }
    finally { setBusy(false); }
  }
  return <section className="card">
    <h2>{shelter ? `Edit shelter: ${shelter.name}` : "Create shelter"}</h2>
    <form onSubmit={submit}>
      <fieldset disabled={busy} className="editor-fields">
        <Field label="Shelter name" error={errors.fields.name}><input required maxLength={100} value={name} onChange={e => setName(e.target.value)} /></Field>
        <Field label="Address" error={errors.fields.address}><input required maxLength={150} value={address} onChange={e => setAddress(e.target.value)} /></Field>
        <Field label="Capacity (people)" error={errors.fields.capacity}><input type="number" required min={1} max={2147483647} step={1} value={capacity} onChange={e => setCapacity(e.target.value)} /></Field>
        <Field label="Operating status" error={errors.fields.operating_status}><select value={status} onChange={e => setStatus(e.target.value as ShelterInput["operating_status"])}><option>Open</option><option>Closed</option></select></Field>
        <fieldset className="zone-options"><legend>Assigned staff</legend>
          {staff.map(s => <label key={s.staff_id}><input type="checkbox" checked={staffIds.includes(s.staff_id)} onChange={e => setStaffIds(e.target.checked ? [...staffIds, s.staff_id] : staffIds.filter(id => id !== s.staff_id))} />{s.name}</label>)}
          {staff.length === 0 && <p>No staff options are available.</p>}
          {errors.fields.staff_ids && <p className="field-error" role="alert">{errors.fields.staff_ids}</p>}
        </fieldset>
        <p className="muted">Reservations and occupants both use capacity. Shelters with active placements must remain open and staffed. New bookings require an open, staffed shelter.</p>
        {errors.message && <p className="error" role="alert">{errors.message}</p>}
        <div className="actions"><button type="submit">{busy ? "Saving…" : "Save shelter"}</button><button type="button" className="secondary" onClick={onCancel}>Cancel</button></div>
      </fieldset>
    </form>
  </section>;
}

export default function StaffSheltersPage() {
  const [data, setData] = useState<(ShelterOverview & { revision: number }) | null>(null);
  const [revision, setRevision] = useState(0);
  const [failedRevision, setFailedRevision] = useState<number | null>(null);
  const [editor, setEditor] = useState<{ shelter?: StaffShelter } | null>(null);
  const [saved, setSaved] = useState(false);
  const { message, show, clear } = useFormErrors();
  useEffect(() => {
    let active = true;
    getStaffShelters().then(result => { if (active) setData({ ...result, revision }); })
      .catch(error => { if (active) { returnToLogin(error); show(error); setFailedRevision(revision); } });
    return () => { active = false; };
  }, [revision, show]);
  const ready = data?.revision === revision;
  const failed = failedRevision === revision;
  function refresh() { clear(); setRevision(r => r + 1); }
  function open(shelter?: StaffShelter) { setSaved(false); setEditor({ shelter }); }
  return <section>
    <h1>Shelters</h1>
    <p>Manage shelter settings and staff assignments. Counts include people across all events.</p>
    {saved && <p role="status">Shelter saved successfully.</p>}
    {message && <p className="error" role="alert">{message}</p>}
    {failed && <button onClick={refresh}>Retry loading</button>}
    {!ready && !failed && <p role="status">Loading shelters…</p>}
    {ready && <>
      {editor ? <ShelterEditor shelter={editor.shelter} staff={data.staff} onSaved={() => { setEditor(null); setSaved(true); refresh(); }} onCancel={() => setEditor(null)} /> :
        <div className="actions"><button onClick={() => open()}>Create shelter</button><button className="secondary" onClick={refresh}>Refresh shelters</button></div>}
      {data.shelters.length === 0 && <p>No shelters have been created yet.</p>}
      {data.shelters.map(s => <article className="card" key={s.shelter_id}>
        <h2>{s.name}<span className="badge">{s.operating_status}</span></h2>
        <p>{s.address}</p>
        <dl className="shelter-counts">
          <div><dt>Capacity</dt><dd>{s.capacity}</dd></div>
          <div><dt>Reserved</dt><dd>{s.reserved_count}</dd></div>
          <div><dt>Occupied</dt><dd>{s.occupied_count}</dd></div>
          <div><dt>Available</dt><dd>{s.available_spaces}</dd></div>
        </dl>
        <p>Assigned staff: {s.assigned_staff.map(person => person.name).join(", ") || "None"}</p>
        {(s.operating_status === "Closed" || !s.assigned_staff.length) && <p className="muted">Not available for new bookings: {s.operating_status === "Closed" ? "shelter is closed" : "no staff assigned"}.</p>}
        {!editor && <button className="secondary" onClick={() => open(s)}>Edit shelter: {s.name}</button>}
      </article>)}
    </>}
  </section>;
}
