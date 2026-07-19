import React, { useState } from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import toast from 'react-hot-toast';
import { useAuth } from '../context/authContext';
import { extractErrorMessage } from '../services/apiClient';

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [identifier, setIdentifier] = useState('');
  const [password, setPassword] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await login({ identifier, password });
      const redirectTo = location.state?.from?.pathname || '/dashboard';
      navigate(redirectTo, { replace: true });
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="max-w-md mx-auto px-4 py-16">
      <h1 className="text-2xl font-bold mb-6 text-center">Log In</h1>
      <form onSubmit={handleSubmit} className="space-y-4 bg-white dark:bg-gray-800 p-6 rounded-xl border border-gray-200 dark:border-gray-800">
        <div>
          <label className="block text-sm font-medium mb-1">Username or Email</label>
          <input
            required value={identifier} onChange={(e) => setIdentifier(e.target.value)}
            className="w-full rounded border border-gray-300 dark:border-gray-600 bg-transparent p-2"
            autoComplete="username"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Password</label>
          <input
            required type="password" value={password} onChange={(e) => setPassword(e.target.value)}
            className="w-full rounded border border-gray-300 dark:border-gray-600 bg-transparent p-2"
            autoComplete="current-password"
          />
        </div>
        <button
          type="submit" disabled={submitting}
          className="w-full py-2 rounded-md bg-brand-600 text-white font-medium disabled:opacity-50"
        >
          {submitting ? 'Logging in...' : 'Log In'}
        </button>
      </form>
      <p className="text-center text-sm mt-4 text-gray-600 dark:text-gray-400">
        Don't have an account? <Link to="/register" className="text-brand-600 dark:text-brand-400 font-medium">Sign up</Link>
      </p>
      <p className="text-center text-xs mt-2 text-gray-400">
        Demo credentials: <code>demo_user</code> / <code>User@123</code>
      </p>
    </div>
  );
}
