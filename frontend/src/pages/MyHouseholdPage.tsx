import { useEffect, useRef, useState } from "react";
import type { FormEvent } from "react";
import { getZones } from "../api/auth";
import * as householdApi from "../api/household";
import CredentialFields from "../components/CredentialFields";
import HouseholdFields from "../components/HouseholdFields";
import MemberFields from "../components/MemberFields";
import { useAuth } from "../context/authContext";
import { ageFrom, formatDate, initials } from "../format";
import type { Credentials, Household, HouseholdInput, Member, MemberInput, Zone } from "../types/api";
import { useFormErrors } from "../useFormErrors";

// Which form panel is open. Only one at a time.
type Panel =
  | { kind: "none" }
  | { kind: "editHousehold" }
  | { kind: "addMember" }
  | { kind: "editMember"; member: Member }
  | { kind: "enableAccount"; member: Member };

const EMPTY_MEMBER: MemberInput = { first_name: "", last_name: "", date_of_birth: "", phone_number: "" };

export default function MyHouseholdPage() {
  const { user } = useAuth();
  const [household, setHousehold] = useState<Household | null>(null);
  const [zones, setZones] = useState<Zone[]>([]);
  const [panel, setPanel] = useState<Panel>({ kind: "none" });
  const [householdForm, setHouseholdForm] = useState<HouseholdInput>({ street: "", city: "", province: "", postal_code: "", zone_id: 0 });
  const [memberForm, setMemberForm] = useState<MemberInput>(EMPTY_MEMBER);
  const [credsForm, setCredsForm] = useState<Credentials>({ login_email: "", password: "" });
  const [busy, setBusy] = useState(false);
  const pageErrors = useFormErrors();
  const { show: showPageError } = pageErrors;
  const formErrors = useFormErrors();
  const [flash, setFlash] = useState("");
  const panelRef = useRef<HTMLDivElement>(null);

  // Bring the open form into view and focus its first input.
  useEffect(() => {
    if (panel.kind === "none" || !panelRef.current) return;
    panelRef.current.scrollIntoView({ behavior: "smooth", block: "nearest" });
    panelRef.current.querySelector<HTMLInputElement>("input")?.focus({ preventScroll: true });
  }, [panel]);

  // Success messages disappear after a few seconds.
  useEffect(() => {
    if (!flash) return;
    const timer = window.setTimeout(() => setFlash(""), 4000);
    return () => window.clearTimeout(timer);
  }, [flash]);

  useEffect(() => {
    householdApi.getHousehold().then(setHousehold).catch(showPageError);
    getZones().then(setZones).catch(showPageError);
  }, [showPageError]);

  function open(next: Panel) {
    formErrors.clear();
    pageErrors.clear();
    setFlash("");
    if (next.kind === "editHousehold" && household) {
      setHouseholdForm({ street: household.street, city: household.city, province: household.province, postal_code: household.postal_code, zone_id: household.zone.zone_id });
    }
    if (next.kind === "addMember") setMemberForm(EMPTY_MEMBER);
    if (next.kind === "editMember") {
      const m = next.member;
      setMemberForm({ first_name: m.first_name, last_name: m.last_name, date_of_birth: m.date_of_birth, phone_number: m.phone_number ?? "" });
    }
    if (next.kind === "enableAccount") setCredsForm({ login_email: "", password: "" });
    setPanel(next);
  }

  /** Runs one save action. Every action returns the updated household. */
  async function save(action: () => Promise<Household>, success: string) {
    setBusy(true);
    formErrors.clear();
    try {
      setHousehold(await action());
      setPanel({ kind: "none" });
      setFlash(success);
    } catch (err) {
      formErrors.show(err);
    } finally {
      setBusy(false);
    }
  }

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    const name = (m: { first_name: string; last_name: string }) => `${m.first_name} ${m.last_name}`;
    if (panel.kind === "editHousehold") void save(() => householdApi.updateHousehold(householdForm), "Household address saved.");
    if (panel.kind === "addMember") void save(() => householdApi.addMember(memberForm), `${name(memberForm)} was added.`);
    if (panel.kind === "editMember") void save(() => householdApi.updateMember(panel.member.member_id, memberForm), `${name(memberForm)} was updated.`);
    if (panel.kind === "enableAccount") void save(() => householdApi.enableMemberAccount(panel.member.member_id, credsForm), `${name(panel.member)} can now log in.`);
  }

  async function handleRemove(member: Member) {
    if (!window.confirm(`Remove ${member.first_name} ${member.last_name} from the household?`)) return;
    pageErrors.clear();
    setFlash("");
    try {
      setHousehold(await householdApi.removeMember(member.member_id));
      setPanel({ kind: "none" });
      setFlash(`${member.first_name} ${member.last_name} was removed.`);
    } catch (err) {
      pageErrors.show(err);
    }
  }

  if (!household) {
    return <p className={pageErrors.message ? "error" : "muted"}>{pageErrors.message || "Loading your household..."}</p>;
  }

  const panelTitle =
    panel.kind === "editHousehold" ? "Edit household"
    : panel.kind === "addMember" ? "Add member"
    : panel.kind === "editMember" ? `Edit ${panel.member.first_name} ${panel.member.last_name}`
    : panel.kind === "enableAccount" ? `Give ${panel.member.first_name} ${panel.member.last_name} a login`
    : "";

  const holders = household.members.filter((m) => m.is_account_holder).length;

  return (
    <section className="household-page">
      <div className="page-head">
        <h1>My Household</h1>
        <p className="muted">Keep your address and members up to date so staff can find room for everyone.</p>
      </div>
      {pageErrors.message && <p className="error" role="alert">{pageErrors.message}</p>}
      {flash && <p className="flash" role="status">{flash}</p>}

      <dl className="stat-row">
        <div className="stat"><dt>Members</dt><dd>{household.members.length}</dd></div>
        <div className="stat"><dt>With a login</dt><dd>{holders}</dd></div>
        <div className="stat zone-stat"><dt>Home zone</dt><dd>{household.zone.zone_name}</dd></div>
      </dl>

      <div className="card">
        <div className="card-head">
          <h2>Address</h2>
          <button type="button" className="secondary" onClick={() => open({ kind: "editHousehold" })}>
            Edit household
          </button>
        </div>
        <address className="address-block">
          {household.street}<br />
          {household.city}, {household.province} {household.postal_code}
        </address>
        <p>
          <strong>Home zone:</strong> <span className="zone-pill">{household.zone.zone_name}</span>
        </p>
        <p className="muted small">The zone is set from your address and decides which notices appear under “Notices for my zone”.</p>
      </div>

      <div className="card">
        <div className="card-head">
          <h2>Members</h2>
          <button type="button" className="secondary" onClick={() => open({ kind: "addMember" })}>
            Add member
          </button>
        </div>
        <table className="member-table">
          <thead>
            <tr>
              <th>Name</th>
              <th>Date of birth</th>
              <th>Phone</th>
              <th>Login</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {household.members.map((m) => {
              const age = ageFrom(m.date_of_birth);
              return (
              <tr key={m.member_id}>
                <td data-label="Name">
                  <span className="member-name">
                    <span className="avatar" aria-hidden="true">{initials(m.first_name, m.last_name)}</span>
                    <span>
                      {m.first_name} {m.last_name}
                      {m.member_id === user?.member_id && <span className="badge">You</span>}
                    </span>
                  </span>
                </td>
                <td data-label="Date of birth">
                  <span>
                    {formatDate(m.date_of_birth)}
                    {age !== null && <span className="muted small"> · {age} yrs</span>}
                  </span>
                </td>
                <td data-label="Phone">{m.phone_number ?? <span className="muted">-</span>}</td>
                <td data-label="Login">
                  {m.is_account_holder
                    ? <span className="badge ok" title={m.login_email ?? undefined}>Account holder</span>
                    : <span className="muted">No login</span>}
                </td>
                <td data-label="Actions">
                  <div className="actions row-actions">
                  <button type="button" className="link" onClick={() => open({ kind: "editMember", member: m })}>
                    Edit
                  </button>
                  {!m.is_account_holder && (
                    <button type="button" className="link" onClick={() => open({ kind: "enableAccount", member: m })}>
                      Enable login
                    </button>
                  )}
                  {m.member_id !== user?.member_id && (
                    <button type="button" className="link danger" onClick={() => handleRemove(m)}>
                      Remove
                    </button>
                  )}
                  </div>
                </td>
              </tr>
              );
            })}
          </tbody>
        </table>
        <p className="muted small">
          Members who are part of a registration, the last account holder and you cannot be removed.
        </p>
      </div>

      {panel.kind !== "none" && (
        <div className="card panel-card" ref={panelRef}>
          <h2>{panelTitle}</h2>
          {panel.kind === "enableAccount" && (
            <p className="muted">They will be able to log in and manage this household and its registrations.</p>
          )}
          <form onSubmit={handleSubmit}>
            {panel.kind === "editHousehold" && (
              <HouseholdFields value={householdForm} zones={zones} errors={formErrors.fields} onChange={setHouseholdForm} />
            )}
            {(panel.kind === "addMember" || panel.kind === "editMember") && (
              <MemberFields value={memberForm} errors={formErrors.fields} onChange={setMemberForm} />
            )}
            {panel.kind === "enableAccount" && (
              <CredentialFields value={credsForm} errors={formErrors.fields} onChange={setCredsForm} newPassword />
            )}
            {formErrors.message && <p className="error" role="alert">{formErrors.message}</p>}
            <div className="actions">
              <button type="submit" disabled={busy}>
                {busy ? "Saving..." : "Save"}
              </button>
              <button type="button" className="secondary" onClick={() => setPanel({ kind: "none" })}>
                Cancel
              </button>
            </div>
          </form>
        </div>
      )}
    </section>
  );
}
