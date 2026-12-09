import { Link } from "../router";
import { ROUTES } from "../routes";

/** Footer for the public landing and About pages. */
export default function SiteFooter() {
  return (
    <footer className="site-footer">
      <div className="site-footer-inner">
        <div>
          <p className="site-footer-brand">EvacBridge</p>
          <p className="muted small">Safe shelter, one step ahead of the emergency.</p>
        </div>
        <nav aria-label="Footer">
          <Link to={ROUTES.home}>Home</Link>
          <Link to={ROUTES.about}>About</Link>
          <Link to={ROUTES.login}>Log in</Link>
          <Link to={ROUTES.signup}>Create account</Link>
        </nav>
      </div>
      <p className="site-footer-note small">
        CPSC 471 Group 29 proof of concept. Not an operational emergency service: in immediate danger, call 911 and
        follow official instructions.
      </p>
    </footer>
  );
}
