import { Navigate, Route, Routes } from "./router";
import NavBar from "./components/NavBar";
import ProtectedRoute from "./components/ProtectedRoute";
import { useAuth } from "./context/authContext";
import AboutPage from "./pages/AboutPage";
import LandingPage from "./pages/LandingPage";
import LoginPage from "./pages/LoginPage";
import MyHouseholdPage from "./pages/MyHouseholdPage";
import NoticeDetailsPage from "./pages/NoticeDetailsPage";
import NoticesPage from "./pages/NoticesPage";
import StaffEventsPage from "./pages/StaffEventsPage";
import SignUpPage from "./pages/SignUpPage";
import { ROUTES } from "./routes";
import MyShelterPage from "./pages/MyShelterPage";
import RegistrationDetailsPage from "./pages/RegistrationDetailsPage";
import RegisterShelterPage from "./pages/RegisterShelterPage";

import StaffSheltersPage from "./pages/StaffSheltersPage";
import StaffAccommodationPage from "./pages/StaffAccommodationPage";

export default function App() {
  const { user, loading } = useAuth();
  const home = !user ? ROUTES.home : user.role === "staff" ? ROUTES.staffHome : ROUTES.household;

  return (
    <>
      <NavBar />
      <main>
        {loading ? (
          <p className="muted">Loading...</p>
        ) : (
          <Routes>
            <Route path={ROUTES.home} element={user ? <Navigate to={home} replace /> : <LandingPage />} />
            <Route path={ROUTES.about} element={<AboutPage />} />
            <Route path={ROUTES.login} element={<LoginPage />} />
            <Route path={ROUTES.signup} element={<SignUpPage />} />

            {/* Household pages */}
            <Route element={<ProtectedRoute role="household" />}>
              <Route path={ROUTES.household} element={<MyHouseholdPage />} />
              <Route path={ROUTES.notices} element={<NoticesPage />} />
              <Route path="/notices/:id" element={<NoticeDetailsPage />} />
              {/* Household accommodation */}
              <Route path={ROUTES.shelter} element={<MyShelterPage />} />
              <Route path="/shelter/registrations/:id" element={<RegistrationDetailsPage key={window.location.pathname} />}/>
              <Route path="/shelter/register" element={<RegisterShelterPage />} />
            </Route>

            {/* Staff pages */}
            <Route element={<ProtectedRoute role="staff" />}>
              <Route path={ROUTES.staffShelters} element={<StaffSheltersPage />} />
              <Route path={ROUTES.staffAccommodation} element={<StaffAccommodationPage />} />
              <Route path={ROUTES.staffHome} element={<StaffEventsPage />} />
            </Route>

            <Route path="*" element={<Navigate to={home} replace />} />
          </Routes>
        )}
      </main>
    </>
  );
}
