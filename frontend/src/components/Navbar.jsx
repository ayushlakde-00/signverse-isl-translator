import React from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import { Sun, Moon, LogOut, Menu, X } from 'lucide-react';
import { useAuth } from '../context/authContext';
import { useTheme } from '../context/themeContext';

const linkClass = ({ isActive }) =>
  `px-3 py-2 rounded-md text-sm font-medium transition-colors ${
    isActive ? 'bg-brand-600 text-white' : 'text-gray-600 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-800'
  }`;

export default function Navbar() {
  const { isAuthenticated, isAdmin, user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const navigate = useNavigate();
  const [mobileOpen, setMobileOpen] = React.useState(false);

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  const navItems = isAuthenticated
    ? [
        ['/dashboard', 'Dashboard'], ['/translator', 'Translator'], ['/history', 'History'],
        ['/favorites', 'Favorites'], ['/analytics', 'Analytics'], ['/settings', 'Settings'],
        ['/profile', 'Profile'], ...(isAdmin ? [['/admin', 'Admin']] : []),
      ]
    : [['/', 'Home']];

  return (
    <nav className="sticky top-0 z-40 bg-white/90 dark:bg-gray-900/90 backdrop-blur border-b border-gray-200 dark:border-gray-800">
      <div className="max-w-7xl mx-auto px-4 flex items-center justify-between h-16">
        <NavLink to="/" className="font-bold text-lg text-brand-600 dark:text-brand-400">
          ISL Translator
        </NavLink>

        <div className="hidden md:flex items-center gap-1">
          {navItems.map(([to, label]) => (
            <NavLink key={to} to={to} className={linkClass} end={to === '/'}>
              {label}
            </NavLink>
          ))}
        </div>

        <div className="hidden md:flex items-center gap-3">
          <button
            onClick={toggleTheme} aria-label="Toggle dark mode"
            className="p-2 rounded-full hover:bg-gray-100 dark:hover:bg-gray-800"
            title="Keyboard shortcut: Shift+D"
          >
            {theme === 'dark' ? <Sun size={18} /> : <Moon size={18} />}
          </button>
          {isAuthenticated ? (
            <button
              onClick={handleLogout}
              className="flex items-center gap-1 px-3 py-2 text-sm rounded-md text-red-600 hover:bg-red-50 dark:hover:bg-red-950"
            >
              <LogOut size={16} /> {user?.username}
            </button>
          ) : (
            <>
              <NavLink to="/login" className={linkClass}>Login</NavLink>
              <NavLink to="/register" className="px-3 py-2 rounded-md text-sm font-medium bg-brand-600 text-white">
                Sign Up
              </NavLink>
            </>
          )}
        </div>

        <button className="md:hidden p-2" onClick={() => setMobileOpen((v) => !v)} aria-label="Toggle menu">
          {mobileOpen ? <X size={22} /> : <Menu size={22} />}
        </button>
      </div>

      {mobileOpen && (
        <div className="md:hidden px-4 pb-4 flex flex-col gap-1 border-t border-gray-200 dark:border-gray-800">
          {navItems.map(([to, label]) => (
            <NavLink key={to} to={to} className={linkClass} onClick={() => setMobileOpen(false)}>
              {label}
            </NavLink>
          ))}
          <button onClick={toggleTheme} className="text-left px-3 py-2 text-sm">
            {theme === 'dark' ? 'Light mode' : 'Dark mode'}
          </button>
          {isAuthenticated ? (
            <button onClick={handleLogout} className="text-left px-3 py-2 text-sm text-red-600">Logout</button>
          ) : (
            <>
              <NavLink to="/login" className={linkClass} onClick={() => setMobileOpen(false)}>Login</NavLink>
              <NavLink to="/register" className={linkClass} onClick={() => setMobileOpen(false)}>Sign Up</NavLink>
            </>
          )}
        </div>
      )}
    </nav>
  );
}
