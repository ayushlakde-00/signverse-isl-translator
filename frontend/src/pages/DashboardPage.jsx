import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/authContext';
import { fetchPersonalAnalytics } from '../services/analyticsService';
import LoadingSpinner from '../components/LoadingSpinner';

export default function DashboardPage() {
  const { user } = useAuth();
  const [stats, setStats] = useState(null);

  useEffect(() => {
    fetchPersonalAnalytics().then(setStats).catch(() => setStats(null));
  }, []);

  return (
    <div className="max-w-5xl mx-auto px-4 py-8">
      <h1 className="text-2xl font-bold mb-1">Welcome back, {user?.username}</h1>
      <p className="text-gray-500 dark:text-gray-400 mb-8">Here's a quick look at your activity.</p>

      {!stats ? <LoadingSpinner /> : (
        <div className="grid sm:grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          <StatCard label="Total Translations" value={stats.total_translations} />
          <StatCard label="Avg. Confidence" value={`${Math.round((stats.average_confidence || 0) * 100)}%`} />
          <StatCard label="Feedback Given" value={stats.feedback_count} />
          <StatCard
            label="Approval Rate"
            value={stats.feedback_approval_rate != null ? `${Math.round(stats.feedback_approval_rate * 100)}%` : '—'}
          />
        </div>
      )}

      <div className="grid sm:grid-cols-3 gap-4">
        <QuickLink to="/translator" title="New Translation" body="Convert text to ISL with the 3D avatar." />
        <QuickLink to="/history" title="View History" body="Browse and search your past translations." />
        <QuickLink to="/analytics" title="Analytics" body="See trends across your translation activity." />
      </div>
    </div>
  );
}

function StatCard({ label, value }) {
  return (
    <div className="p-4 rounded-lg border border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-800/50">
      <p className="text-2xl font-bold">{value ?? '—'}</p>
      <p className="text-sm text-gray-500 dark:text-gray-400">{label}</p>
    </div>
  );
}

function QuickLink({ to, title, body }) {
  return (
    <Link
      to={to}
      className="p-5 rounded-lg border border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-800/50 hover:border-brand-500 transition-colors"
    >
      <h3 className="font-semibold mb-1">{title}</h3>
      <p className="text-sm text-gray-500 dark:text-gray-400">{body}</p>
    </Link>
  );
}
