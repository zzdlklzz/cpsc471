/**
 * Client-side preview of the automatic zone assignment.
 * Must match backend/accounts/zones.py; the server remains the authority.
 */
export const DEMO_POSTAL_CODES: { code: string; zoneId: number; letter: string }[] = [
  { code: "T9H 1A1", zoneId: 1, letter: "A" },
  { code: "T9H 2B2", zoneId: 1, letter: "A" },
  { code: "T9K 3C3", zoneId: 2, letter: "B" },
  { code: "T9J 4D4", zoneId: 3, letter: "C" },
  { code: "T9K 5E5", zoneId: 4, letter: "D" },
  { code: "T9H 6F6", zoneId: 5, letter: "E" },
];

const squash = (value: string) => value.split(/\s+/).join("").toLowerCase();

/** The zone id the server would assign, or null if the address is unsupported. */
export function previewZoneId(address: { city: string; province: string; postal_code: string }): number | null {
  if (squash(address.city) !== "fortmcmurray" || squash(address.province) !== "alberta") return null;
  const postal = squash(address.postal_code);
  return DEMO_POSTAL_CODES.find((p) => squash(p.code) === postal)?.zoneId ?? null;
}
