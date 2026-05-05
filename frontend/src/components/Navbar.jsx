import React from 'react';
import { Link } from 'react-router-dom';
import clsx from 'clsx';

const Navbar = ({ pendingCount = 0 }) => {
  return (
    <nav className="navbar">
      <Link to="/" className="navbar-brand">
        <span>⚖️</span>
        <span>NirnayMarg</span>
      </Link>
      <ul className="navbar-nav">
        <li>
          <Link to="/dashboard">Dashboard</Link>
        </li>
        <li>
          <Link to="/upload">Upload Judgment</Link>
        </li>
        <li>
          <Link to="/verify">
            Pending Review
            {pendingCount > 0 && <span className="badge-notification">{pendingCount}</span>}
          </Link>
        </li>
      </ul>
    </nav>
  );
};

export default Navbar;
