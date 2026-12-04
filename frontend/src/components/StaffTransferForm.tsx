import { useEffect, useState } from "react";
import { getTransferShelters, returnToLogin, type StaffShelter } from "../api/staff";

interface Props {
  registrationId: number;
  participantCount: number;
  sourceName: string;
  pending: boolean;
  onTransfer: (destinationId: number) => Promise<void>;
  onCancel: () => void;
}

export default function StaffTransferForm({ registrationId, participantCount, sourceName, pending, onTransfer, onCancel }: Props) {
  const [shelters, setShelters] = useState<StaffShelter[]>([]);
  const [destination, setDestination] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [revision, setRevision] = useState(0);
  useEffect(() => {
    let active = true;
    getTransferShelters(registrationId).then(data => { if (active) setShelters(data.shelters); })
      .catch(err => { if (active) { returnToLogin(err); setError(err instanceof Error ? err.message : "Unable to load destinations."); } })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [registrationId, revision]);
  const selected = shelters.find(s => String(s.shelter_id) === destination);
  function refresh() { setLoading(true); setError(""); setDestination(""); setRevision(n => n + 1); }
  return <form className="card staff-transfer" aria-label="Transfer group" onSubmit={e => { e.preventDefault(); if (selected && !loading && !error && !pending) void onTransfer(selected.shelter_id); }}>
    <h3>Transfer group</h3>
    <p>Move all {participantCount} participants from {sourceName}. The destination will be Reserved; record arrival separately.</p>
    {loading ? <p role="status">Loading eligible destinations…</p> : error ? <p role="alert" className="error">{error}</p> : shelters.length ? <>
      <label className="field">Destination shelter<select required value={destination} onChange={e => setDestination(e.target.value)}><option value="">Choose a destination</option>{shelters.map(s => <option key={s.shelter_id} value={s.shelter_id}>{s.name} — {s.available_spaces} spaces available</option>)}</select></label>
      {selected && <p>{selected.address} · Capacity: {selected.capacity} · Reserved: {selected.reserved_count} · Occupied: {selected.occupied_count} · Available: {selected.available_spaces}</p>}
      <p>Only other open, staffed shelters with room for the whole group are listed. Availability is checked again when you confirm.</p>
    </> : <p>No eligible destinations have space for this group.</p>}
    <div className="actions">
      <button disabled={pending || loading || !!error || !selected}>{pending ? "Transferring…" : "Confirm transfer"}</button>
      <button type="button" className="secondary" disabled={pending || loading} onClick={refresh}>{error ? "Retry destinations" : "Refresh destinations"}</button>
      <button type="button" className="secondary" disabled={pending} onClick={onCancel}>Keep current placement</button>
    </div>
  </form>;
}
