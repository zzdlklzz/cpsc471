import { useEffect, useState } from "react";
import { getZones } from "../api/auth";
import { getEvents, getNotices } from "../api/notices";
import type { NoticeFilters } from "../api/notices";
import { Link } from "../router";
import { ROUTES } from "../routes";
import type { EventSummary, Notice, Zone } from "../types/api";
import { useFormErrors } from "../useFormErrors";
import { formatDateTime } from "../format";

/** The notices that belong to one set of filters. */
interface Loaded {
  key: string;
  rows: Notice[];
}

export default function NoticesPage() {
  const [filters, setFilters] = useState<NoticeFilters>({ scope: "mine", eventId: "", zoneId: "" });
  const [loaded, setLoaded] = useState<Loaded | null>(null);
  const [events, setEvents] = useState<EventSummary[]>([]);
  const [zones, setZones] = useState<Zone[]>([]);
  const errors = useFormErrors();
  const { show: showError } = errors;

  useEffect(() => {
    getEvents().then(setEvents).catch(showError);
    getZones().then(setZones).catch(showError);
  }, [showError]);

  const { scope, eventId, zoneId } = filters;
  const key = `${scope}|${eventId}|${zoneId}`;

  useEffect(() => {
    let cancelled = false; // ignore a slow answer if the filters changed again
    getNotices({ scope, eventId, zoneId })
      .then((rows) => {
        if (!cancelled) setLoaded({ key: `${scope}|${eventId}|${zoneId}`, rows });
      })
      .catch((err: unknown) => {
        if (!cancelled) {
          showError(err);
          setLoaded({ key: `${scope}|${eventId}|${zoneId}`, rows: [] });
        }
      });
    return () => {
      cancelled = true;
    };
  }, [scope, eventId, zoneId, showError]);

  // Show the list only when it belongs to the filters on screen.
  const notices = loaded && loaded.key === key ? loaded.rows : null;

  return (
    <section>
      <div className="page-head">
        <h1>Notices</h1>
        <p className="muted">Evacuation instructions from staff. A notice does not reserve a shelter space; open it to register.</p>
      </div>
      <div className="card filters">
        <label>
          Show
          <select value={scope} onChange={(e) => setFilters({ ...filters, scope: e.target.value as "mine" | "all", zoneId: "" })}>
            <option value="mine">Notices for my zone</option>
            <option value="all">All notices</option>
          </select>
        </label>
        <label>
          Event
          <select value={eventId} onChange={(e) => setFilters({ ...filters, eventId: e.target.value })}>
            <option value="">All events</option>
            {events.map((ev) => (
              <option key={ev.event_id} value={ev.event_id}>
                {ev.name} ({ev.status})
              </option>
            ))}
          </select>
        </label>
        <label>
          Zone
          <select value={zoneId} onChange={(e) => setFilters({ ...filters, zoneId: e.target.value, scope: e.target.value ? "all" : scope })}>
            <option value="">{scope === "mine" ? "My zone" : "All zones"}</option>
            {zones.map((z) => (
              <option key={z.zone_id} value={z.zone_id}>
                {z.zone_name}
              </option>
            ))}
          </select>
        </label>
      </div>

      {errors.message && <p className="error">{errors.message}</p>}
      {notices === null && <p className="muted">Loading notices...</p>}
      {notices !== null && notices.length === 0 && !errors.message && <p className="muted">No notices match these filters.</p>}

      {notices !== null && notices.length > 0 && (
        <p className="muted small" aria-live="polite">{notices.length} notice{notices.length === 1 ? "" : "s"}</p>
      )}
      {notices?.map((n) => (
        <Link key={n.notice_id} to={ROUTES.noticeDetails(n.notice_id)}
          className={`card notice-row${n.targets_my_zone ? " mine" : ""}${n.event.status === "Active" ? "" : " closed"}`}>
          <div className="card-head">
            <h2>{n.title}</h2>
            <span className="notice-badges">
              {n.targets_my_zone && <span className="badge ok">Your zone</span>}
              <span className={`badge status-${n.event.status.toLowerCase()}`}>{n.event.status}</span>
            </span>
          </div>
          <p className="notice-meta">
            <span>{formatDateTime(n.published_at)}</span>
            <span>{n.event.name}</span>
          </p>
          <p className="notice-excerpt">{n.message}</p>
          <span className="zone-chips">
            {n.zones.map((z) => <span key={z.zone_id} className="zone-pill">{z.zone_name}</span>)}
          </span>
        </Link>
      ))}
    </section>
  );
}
