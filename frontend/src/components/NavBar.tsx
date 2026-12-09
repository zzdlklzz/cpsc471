import { NavLink, useNavigate } from "../router";
import { useAuth } from "../context/authContext";
import { ROUTES } from "../routes";

/** Shared navigation. Persons 2 and 3 add their own links in the marked places. */
export default function NavBar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  async function handleLogout() {
    await logout();
    navigate(ROUTES.login);
  }

  return (
    <header className="navbar">
      <span className="brand">
        <svg className="brand-mark" viewBox="0 0 24 24" aria-hidden="true">
          <path d="M12 2 3 6v6c0 5 3.8 9.4 9 10 5.2-.6 9-5 9-10V6l-9-4Z" fill="currentColor" />
          <path d="M7 14.5c1.6-2.2 3.2-3.3 5-3.3s3.4 1.1 5 3.3" stroke="#fff" strokeWidth="1.8" fill="none" strokeLinecap="round" />
          <path d="M12 7v4.2" stroke="#fff" strokeWidth="1.8" strokeLinecap="round" />
        </svg>
        EvacBridge
      </span>
      <nav>
        {user?.role === "household" && (
          <>
            <NavLink to={ROUTES.household}>My Household</NavLink>
            <NavLink to={ROUTES.notices}>Notices</NavLink>
            <NavLink to={ROUTES.shelter}>My Shelter</NavLink> {/* Person 2 */}
          </>
        )}
        {user?.role === "staff" && (
          <>
            <NavLink to={ROUTES.staffHome} end>Events &amp; Notices</NavLink>
            <NavLink to={ROUTES.staffShelters}>Shelters</NavLink>
            <NavLink to={ROUTES.staffAccommodation}>Accommodation</NavLink>
          </>
        )}
        {!user && (
          <>
            <NavLink to={ROUTES.login}>Log in</NavLink>
            <NavLink to={ROUTES.signup}>Sign up</NavLink>
          </>
        )}
      </nav>
      {user && (
        <div className="nav-user">
          <span>{user.name}</span>
          <button type="button" className="secondary" onClick={handleLogout}>
            Log out
          </button>
        </div>
      )}
    </header>
  );
}
