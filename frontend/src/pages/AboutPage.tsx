import networkImage from "../assets/illustrations/shelter-network.svg";
import Icon from "../components/Icon";
import type { IconName } from "../components/Icon";
import SiteFooter from "../components/SiteFooter";
import { useAuth } from "../context/authContext";
import { Link } from "../router";
import { ROUTES } from "../routes";

const PROBLEMS: { icon: IconName; title: string; text: string }[] = [
  { icon: "bell", title: "Alerts and beds live apart", text: "An evacuation order tells people to leave, but not where there is room. Families end up driving between full shelters." },
  { icon: "users", title: "Groups get split up", text: "When spaces are handed out one person at a time, a family can be placed in different buildings, or turned away halfway." },
  { icon: "gauge", title: "Capacity drifts", text: "Paper lists and phone calls fall behind. A shelter can promise the same space twice, or look full when it is not." },
];

const FEATURES: { icon: IconName; title: string; text: string }[] = [
  { icon: "home", title: "Household profiles", text: "One shared address and roster. Any member can be given their own login." },
  { icon: "pin", title: "Automatic zones", text: "Your evacuation zone comes from your address, so the right notices reach you first." },
  { icon: "bell", title: "Targeted notices", text: "Staff publish one notice to several zones and correct it if the situation changes." },
  { icon: "shelter", title: "Capacity-aware booking", text: "Only open, staffed shelters with room for the whole group are offered." },
  { icon: "route", title: "Transfers and check-out", text: "Staff move a group to another shelter or record departure, and spaces are released." },
  { icon: "history", title: "Complete stay history", text: "Every reservation, cancellation, arrival and transfer is kept for follow-up." },
];

const JOURNEY: { when: string; title: string; text: string }[] = [
  { when: "Before", title: "Get ready", text: "Households create an account, add everyone who lives with them and confirm their zone. Staff set up shelters and teams." },
  { when: "During", title: "Move people to safety", text: "Staff open an event and publish notices. Households choose who is leaving and reserve a shelter with room for all of them." },
  { when: "At the shelter", title: "Track every stay", text: "Staff check groups in, transfer them if a shelter must close, and check them out. Capacity updates on every step." },
  { when: "After", title: "Close the event", text: "Closing an event stops new bookings while existing stays finish. The full history remains available." },
];

/** Public page that explains what EvacBridge does and why. */
export default function AboutPage() {
  const { user } = useAuth();
  const home = !user ? ROUTES.signup : user.role === "staff" ? ROUTES.staffHome : ROUTES.household;

  return (
    <div className="landing about">
      <section className="about-hero" aria-labelledby="about-title">
        <div className="about-hero-inner">
          <div>
            <p className="eyebrow">About EvacBridge</p>
            <h1 id="about-title">Connecting people who need shelter with the places that have room.</h1>
            <p className="hero-lead">
              EvacBridge is an evacuation and emergency shelter management platform. It links three things that are
              usually handled separately during a disaster: the notices that tell people to leave, the households that
              need somewhere to go, and the shelters with space to take them.
            </p>
          </div>
          <img src={networkImage} width="560" height="320" className="about-art"
            alt="Diagram: households receive notices and send reservations through EvacBridge; shelters receive placements and report live capacity; staff manage the hub." />
        </div>
      </section>

      <section className="landing-section" aria-labelledby="why-title">
        <div className="section-head">
          <p className="eyebrow">Why it exists</p>
          <h2 id="why-title">Evacuations break down in the gaps</h2>
          <p className="muted">
            Leaving home in a wildfire or flood is stressful enough. EvacBridge closes the gaps between being told to
            leave and having a confirmed place to stay.
          </p>
        </div>
        <div className="problem-grid">
          {PROBLEMS.map((item) => (
            <article key={item.title} className="problem-card">
              <span className="promise-icon"><Icon name={item.icon} /></span>
              <h3>{item.title}</h3>
              <p>{item.text}</p>
            </article>
          ))}
        </div>
      </section>

      <section className="landing-section" aria-labelledby="journey-title">
        <div className="section-head">
          <p className="eyebrow">How it helps</p>
          <h2 id="journey-title">Support through the whole evacuation</h2>
        </div>
        <ol className="timeline">
          {JOURNEY.map((stage) => (
            <li key={stage.when}>
              <span className="timeline-when">{stage.when}</span>
              <h3>{stage.title}</h3>
              <p>{stage.text}</p>
            </li>
          ))}
        </ol>
      </section>

      <section className="landing-section" aria-labelledby="features-title">
        <div className="section-head">
          <p className="eyebrow">Main features</p>
          <h2 id="features-title">Everything needed to go from alert to arrival</h2>
        </div>
        <div className="feature-grid">
          {FEATURES.map((item) => (
            <div key={item.title} className="promise">
              <span className="promise-icon"><Icon name={item.icon} /></span>
              <div>
                <h3>{item.title}</h3>
                <p>{item.text}</p>
              </div>
            </div>
          ))}
        </div>
      </section>

      <section className="landing-section" aria-labelledby="project-title">
        <div className="project-card">
          <div>
            <p className="eyebrow">About the project</p>
            <h2 id="project-title">A working proof of concept</h2>
            <p>
              EvacBridge was built by Group 29 for CPSC 471 (Database Management Systems). It uses a React and
              TypeScript interface, a Django API and a MySQL database. Stored procedures handle shelter search,
              registration lookups and occupant lists, and every capacity change runs in a single transaction.
            </p>
            <p className="muted small">
              This is a demonstration system, not an operational emergency service. In immediate danger, call 911 and
              follow instructions from local authorities.
            </p>
          </div>
          <dl className="project-facts">
            <div><dt>Users</dt><dd>Households &amp; staff</dd></div>
            <div><dt>Stack</dt><dd>React · Django · MySQL</dd></div>
            <div><dt>Database</dt><dd>13 relations, 3 procedures</dd></div>
          </dl>
        </div>
      </section>

      <section className="cta-band" aria-labelledby="about-cta-title">
        <div>
          <h2 id="about-cta-title">{user ? "Back to work" : "Ready when you need it."}</h2>
          <p>{user ? "Return to your EvacBridge dashboard." : "Create a household account in a couple of minutes."}</p>
        </div>
        <div className="hero-actions">
          <Link to={home} className="btn btn-light">{user ? "Go to my dashboard" : "Create household account"}</Link>
          {!user && <Link to={ROUTES.login} className="btn btn-ghost">Log in</Link>}
        </div>
      </section>

      <SiteFooter />
    </div>
  );
}
