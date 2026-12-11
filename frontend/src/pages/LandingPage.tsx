import heroImage from "../assets/illustrations/evacuation-hero.svg";
import Icon from "../components/Icon";
import type { IconName } from "../components/Icon";
import SiteFooter from "../components/SiteFooter";
import { Link } from "../router";
import { ROUTES } from "../routes";

const STEPS: { icon: IconName; title: string; text: string }[] = [
  { icon: "bell", title: "Get the notice", text: "Staff publish evacuation orders and alerts to the zones at risk. Your household sees the ones for your address first." },
  { icon: "users", title: "Choose who is leaving", text: "Pick the members of your household who need a bed. Nobody is booked automatically just because a notice went out." },
  { icon: "shelter", title: "Reserve a shelter", text: "Only open, staffed shelters with room for your whole group are offered, so you never arrive to a full building." },
  { icon: "clipboard", title: "Check in and stay tracked", text: "Staff record arrival, transfers and departure. Your household can follow every move in My Shelter." },
];

const PROMISES: { icon: IconName; title: string; text: string }[] = [
  { icon: "gauge", title: "No overbooking", text: "Reservations and arrivals share one live capacity count, so a space is never promised twice." },
  { icon: "users", title: "Families stay together", text: "Spaces are reserved for the whole group at one shelter, never split across buildings." },
  { icon: "lock", title: "Your details stay private", text: "Households only see their own records. Staff see what they need to run the shelter." },
  { icon: "history", title: "Every move is recorded", text: "Cancellations, transfers and departures keep their history instead of overwriting it." },
];

/** Public landing page shown to visitors who are not logged in. */
export default function LandingPage() {
  return (
    <div className="landing">
      <section className="hero" aria-labelledby="hero-title">
        <div className="hero-inner">
          <div className="hero-copy">
            <p className="hero-eyebrow"><span className="pulse" aria-hidden="true" />Emergency evacuation &amp; shelter coordination</p>
            <h1 id="hero-title">Find safe shelter fast, when every minute counts.</h1>
            <p className="hero-lead">
              EvacBridge connects evacuation notices to real shelter space. Households reserve beds for the people who
              are leaving, and staff keep every shelter safely within capacity.
            </p>
            <div className="hero-actions">
              <Link to={ROUTES.signup} className="btn btn-primary">Create household account <Icon name="arrow" className="icon icon-sm" /></Link>
              <Link to={ROUTES.login} className="btn btn-ghost">Log in</Link>
            </div>
            <ul className="hero-trust">
              <li><Icon name="pin" className="icon icon-sm" />Zone-targeted notices</li>
              <li><Icon name="gauge" className="icon icon-sm" />Live shelter capacity</li>
              <li><Icon name="device" className="icon icon-sm" />Works on any phone</li>
            </ul>
          </div>
          <div className="hero-art">
            <img src={heroImage} width="560" height="440"
              alt="A family follows a marked evacuation route away from a wildfire to a lit community shelter." />
          </div>
        </div>
      </section>

      <section className="tagline-band" aria-label="Our promise">
        <p>“From the evacuation notice to a safe place to stay, without the guesswork.”</p>
      </section>

      <section className="landing-section" aria-labelledby="how-title">
        <div className="section-head">
          <p className="eyebrow">How it works</p>
          <h2 id="how-title">Four steps from alert to arrival</h2>
          <p className="muted">The same flow works for a single person or a family of six.</p>
        </div>
        <ol className="steps">
          {STEPS.map((step, i) => (
            <li key={step.title} className="step-card">
              <span className="step-icon"><Icon name={step.icon} /></span>
              <span className="step-count">Step {i + 1}</span>
              <h3>{step.title}</h3>
              <p>{step.text}</p>
            </li>
          ))}
        </ol>
      </section>

      <section className="landing-section audiences" aria-labelledby="who-title">
        <div className="section-head">
          <p className="eyebrow">Built for both sides of an evacuation</p>
          <h2 id="who-title">One platform, two jobs</h2>
        </div>
        <div className="audience-grid">
          <article className="audience-card">
            <span className="audience-icon"><Icon name="home" /></span>
            <h3>For households</h3>
            <ul className="check-list">
              <li>Keep your address and household members in one place</li>
              <li>See notices for your zone, or browse every active alert</li>
              <li>Reserve shelter space for exactly the people leaving</li>
              <li>Change participants or cancel before you arrive</li>
            </ul>
            <Link to={ROUTES.signup} className="text-link">Create a household account <Icon name="arrow" className="icon icon-sm" /></Link>
          </article>
          <article className="audience-card dark">
            <span className="audience-icon"><Icon name="shield" /></span>
            <h3>For shelter staff</h3>
            <ul className="check-list">
              <li>Open events and publish notices to one or more zones</li>
              <li>Manage shelters, capacity and staff assignments</li>
              <li>See reservations and current occupants separately</li>
              <li>Check groups in, transfer them or check them out</li>
            </ul>
            <Link to={ROUTES.login} className="text-link">Staff log in <Icon name="arrow" className="icon icon-sm" /></Link>
          </article>
        </div>
      </section>

      <section className="landing-section" aria-labelledby="promise-title">
        <div className="section-head">
          <p className="eyebrow">Safety by design</p>
          <h2 id="promise-title">Built around what matters in a crisis</h2>
        </div>
        <div className="promise-grid">
          {PROMISES.map((item) => (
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

      <section className="cta-band" aria-labelledby="cta-title">
        <div>
          <h2 id="cta-title">Be ready before the next alert.</h2>
          <p>Set up your household today, so that during an evacuation you only have to choose a shelter.</p>
        </div>
        <div className="hero-actions">
          <Link to={ROUTES.signup} className="btn btn-light">Create household account</Link>
          <Link to={ROUTES.about} className="btn btn-ghost">Learn more about EvacBridge</Link>
        </div>
      </section>

      <SiteFooter />
    </div>
  );
}
