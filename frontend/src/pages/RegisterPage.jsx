import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import toast from 'react-hot-toast';
import { useAuth } from '../context/authContext';
import { extractErrorMessage } from '../services/apiClient';

export default function RegisterPage() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ username: '', email: '', password: '' });
  const [submitting, setSubmitting] = useState(false);

  const handleChange = (field) => (e) => setForm((prev) => ({ ...prev, [field]: e.target.value }));

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await register(form);
      toast.success('Account created!');
      navigate('/dashboard', { replace: true });
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="max-w-md mx-auto px-4 py-16">
      <h1 className="text-2xl font-bold mb-6 text-center">Create Account</h1>
      <form onSubmit={handleSubmit} className="space-y-4 bg-white dark:bg-gray-800 p-6 rounded-xl border border-gray-200 dark:border-gray-800">
        <div>
          <label className="block text-sm font-medium mb-1">Username</label>
          <input
            required value={form.username} onChange={handleChange('username')}
            className="w-full rounded border border-gray-300 dark:border-gray-600 bg-transparent p-2"
            pattern="[A-Za-z0-9_]{3,50}" title="Letters, numbers, underscores only, 3-50 characters"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Email</label>
          <input
            required type="email" value={form.email} onChange={handleChange('email')}
            className="w-full rounded border border-gray-300 dark:border-gray-600 bg-transparent p-2"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Password</label>
          <input
            required type="password" value={form.password} onChange={handleChange('password')}
            className="w-full rounded border border-gray-300 dark:border-gray-600 bg-transparent p-2"
            minLength={8}
          />
          <p className="text-xs text-gray-400 mt-1">At least 8 characters, with a letter and a number.</p>
        </div>
        <button
          type="submit" disabled={submitting}
          className="w-full py-2 rounded-md bg-brand-600 text-white font-medium disabled:opacity-50"
        >
          {submitting ? 'Creating account...' : 'Sign Up'}
        </button>
      </form>
      <p className="text-center text-sm mt-4 text-gray-600 dark:text-gray-400">
        Already have an account? <Link to="/login" className="text-brand-600 dark:text-brand-400 font-medium">Log in</Link>
      </p>
    </div>
  );
}
