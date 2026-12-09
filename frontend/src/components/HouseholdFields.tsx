import Field from "./Field";
import type { FieldErrors, HouseholdInput, Zone } from "../types/api";

interface Props {
  value: HouseholdInput;
  zones: Zone[];
  errors: FieldErrors;
  onChange: (value: HouseholdInput) => void;
}

/** Address and zone inputs. Used by the sign-up form and the Edit Household form. */
export default function HouseholdFields({ value, errors, onChange }: Props) {
  const set = (field: keyof HouseholdInput, v: string | number) => onChange({ ...value, [field]: v });
  return (
    <>
      <Field label="Street" error={errors.street}>
        <input value={value.street} onChange={(e) => set("street", e.target.value)} required maxLength={100} />
      </Field>
      <Field label="City" error={errors.city}>
        <input value={value.city} onChange={(e) => set("city", e.target.value)} required maxLength={60} />
      </Field>
      <Field label="Province" error={errors.province}>
        <input value={value.province} onChange={(e) => set("province", e.target.value)} required maxLength={30} />
      </Field>
      <Field label="Postal code" error={errors.postal_code}>
        <input value={value.postal_code} onChange={(e) => set("postal_code", e.target.value)} required maxLength={10} />
      </Field>
      <p className="muted">Your zone is assigned automatically. Demo addresses must be in Fort McMurray, Alberta, using postal code T9H 1A1 or T9H 2B2 (Zone A), T9K 3C3 (B), T9J 4D4 (C), T9K 5E5 (D), or T9H 6F6 (E).</p>
    </>
  );
}
