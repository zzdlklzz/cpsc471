import Field from "./Field";
import { DEMO_POSTAL_CODES, previewZoneId } from "../demoZones";
import type { FieldErrors, HouseholdInput, Zone } from "../types/api";

interface Props {
  value: HouseholdInput;
  zones: Zone[];
  errors: FieldErrors;
  onChange: (value: HouseholdInput) => void;
}

/** Address inputs with a live preview of the zone the server will assign. */
export default function HouseholdFields({ value, zones, errors, onChange }: Props) {
  const set = (field: keyof HouseholdInput, v: string | number) => onChange({ ...value, [field]: v });
  const zoneId = previewZoneId(value);
  const zone = zones.find((z) => z.zone_id === zoneId);
  const started = value.postal_code.trim().length >= 6 && value.city.trim() !== "";

  return (
    <>
      <Field label="Street" error={errors.street}>
        <input value={value.street} onChange={(e) => set("street", e.target.value)} required maxLength={100}
          autoComplete="street-address" placeholder="e.g. 12 Riverside Drive" />
      </Field>
      <div className="field-row">
        <Field label="City" error={errors.city}>
          <input value={value.city} onChange={(e) => set("city", e.target.value)} required maxLength={60}
            autoComplete="address-level2" placeholder="Fort McMurray" />
        </Field>
        <Field label="Province" error={errors.province}>
          <input value={value.province} onChange={(e) => set("province", e.target.value)} required maxLength={30}
            autoComplete="address-level1" />
        </Field>
        <Field label="Postal code" error={errors.postal_code}>
          <input value={value.postal_code} onChange={(e) => set("postal_code", e.target.value.toUpperCase())}
            required maxLength={10} autoComplete="postal-code" placeholder="T9H 1A1" />
        </Field>
      </div>

      <div className="zone-helper">
        <p className="muted">
          Your zone is assigned automatically. Demo addresses must be in Fort McMurray, Alberta. Pick a demo postal code:
        </p>
        <div className="postal-chips" role="group" aria-label="Demo postal codes">
          {DEMO_POSTAL_CODES.map((p) => (
            <button key={p.code} type="button" className="chip"
              aria-pressed={value.postal_code.replace(/\s/g, "") === p.code.replace(/\s/g, "")}
              onClick={() => onChange({ ...value, city: "Fort McMurray", province: "Alberta", postal_code: p.code })}>
              {p.code} <span className="chip-zone">Zone {p.letter}</span>
            </button>
          ))}
        </div>
        <p className={`zone-preview ${zone ? "ok" : started ? "warn" : ""}`} aria-live="polite">
          {zone ? <>Assigned zone: <strong>{zone.zone_name}</strong></>
            : started ? "This address is not in the demo area, so it will be rejected."
            : "Assigned zone: enter an address to preview."}
        </p>
      </div>
    </>
  );
}
