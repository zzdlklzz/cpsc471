import { useEffect, useState } from "react";
import { ApiError } from "../api/client";
import { getNotice } from "../api/notices";
import { useAuth } from "../context/authContext";
import { Link, useNavigate, useParams } from "../router";
import { ROUTES } from "../routes";
import type { Notice } from "../types/api";
import { formatDateTime } from "../format";

/** The answer for one notice id: the notice, or an error message. */
interface Loaded {
  id: string;
  notice: Notice | null;
  error: string;
}

export default function NoticeDetailsPage() {
  const { id = "" } = useParams();
  const { user } = useAuth();
  const navigate = useNavigate();
  const [loaded, setLoaded] = useState<Loaded | null>(null);

  useEffect(() => {
    let cancelled = false;
    getNotice(Number(id))
      .then((notice) => {
        if (!cancelled) setLoaded({ id, notice, error: "" });
      })
      .catch((err: unknown) => {
        const error = err instanceof ApiError ? err.message : "Something went wrong.";
        if (!cancelled) setLoaded({ id, notice: null, error });
      });
    return () => {
      cancelled = true;
    };
  }, [id]);

  const current = loaded && loaded.id === id ? loaded : null;
  if (!current) return <p className="muted">Loading notice...</p>;

  const notice = current.notice;
  if (!notice) {
    return (
      <section>
        <p className="error">{current.error}</p>
        <Link to={ROUTES.notices}>Back to notices</Link>
      </section>
    );
  }

  return (
    <section>
      <Link to={ROUTES.notices} className="back-link">&larr; Back to notices</Link>
      <article className={`card notice-detail${notice.event.status === "Active" ? "" : " closed"}`}>
        <p className="eyebrow">{notice.event.event_type} · {notice.event.name}</p>
        <h1>{notice.title}</h1>
        <p className="muted">Published {formatDateTime(notice.published_at)}</p>
        <p className="message">{notice.message}</p>
        <dl className="notice-facts">
          <div>
            <dt>Event</dt>
            <dd>
              {notice.event.name} ({notice.event.event_type}){" "}
              <span className={`badge status-${notice.event.status.toLowerCase()}`}>{notice.event.status}</span>
            </dd>
          </div>
          <div>
            <dt>Affected zones</dt>
            <dd>
              <span className="zone-chips">
                {notice.zones.map((z) => <span key={z.zone_id} className="zone-pill">{z.zone_name}</span>)}
              </span>
              {notice.targets_my_zone && <span className="badge ok">Includes your zone</span>}
            </dd>
          </div>
        </dl>
        {user?.role === "household" &&
          (notice.can_register ? (
            <div className="register-cta">
              <p>Need somewhere to stay? Choose who is leaving and pick a shelter with space for the whole group.</p>
              {/* This only opens Person 2's flow with the event selected. It does not reserve anything. */}
              <button type="button" onClick={() => navigate(ROUTES.shelterRegister(notice.event.event_id))}>
                Register for Shelter
              </button>
            </div>
          ) : (
            <p className="muted">This event is closed, so registration is not available.</p>
          ))}
      </article>
    </section>
  );
}
