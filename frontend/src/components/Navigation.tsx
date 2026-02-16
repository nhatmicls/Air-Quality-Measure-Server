/**
 * Navigation Component
 * Simple navigation bar to switch between main dashboard and admin panel
 */

import { Link, useLocation } from 'react-router-dom';
import './Navigation.css';

export const Navigation = () => {
  const location = useLocation();

  return (
    <nav className="navigation">
      <div className="nav-container">
        <div className="nav-brand">
          <h1>Air Quality Monitoring System</h1>
        </div>
        <div className="nav-links">
          <Link
            to="/"
            className={`nav-link ${location.pathname === '/' ? 'active' : ''}`}
          >
            Dashboard
          </Link>
          <Link
            to="/admin"
            className={`nav-link ${location.pathname === '/admin' ? 'active' : ''}`}
          >
            Admin Panel
          </Link>
        </div>
      </div>
    </nav>
  );
};
