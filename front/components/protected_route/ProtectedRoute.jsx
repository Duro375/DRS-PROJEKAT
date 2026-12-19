import { Navigate, useLocation, useNavigate } from "react-router-dom";
import { getAuthInfo } from "../../utils/auth";

export const ProtectedRoute = ({ children, requiredRole }) => {
  const location = useLocation();
  const navigate = useNavigate();
  const { isAuthenticated, role } = getAuthInfo();
  const isPublicRoute = requiredRole === "all_roles";

  if (!isAuthenticated && !isPublicRoute) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  const hasAccess = isPublicRoute || role === requiredRole;

  if (!hasAccess) {
    const logout = () => {
      localStorage.removeItem("token");
      navigate("/login", { replace: true });
    };

    return (
      <div className="protected-route-screen">
        <div className="protected-route-denied">
          <p className="protected-route-denied-text">
            You don't have permission to access this page.
          </p>
          <button onClick={logout} className="protected-route-signout">
            Sign out
          </button>
        </div>
      </div>
    );
  }

  return <div>{children}</div>;
};

export default ProtectedRoute;