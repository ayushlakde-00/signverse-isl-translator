import React, { useEffect, useState, useCallback } from 'react';
import toast from 'react-hot-toast';
import { fetchGlobalAnalytics } from '../services/analyticsService';
import * as adminService from '../services/adminService';
import LoadingSpinner from '../components/LoadingSpinner';
import { extractErrorMessage } from '../services/apiClient';

const TABS = ['Overview', 'Users', 'Audit Log', 'Sign Dictionary'];

export default function AdminDashboardPage() {
  const [activeTab, setActiveTab] = useState('Overview');

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      <h1 className="text-2xl font-bold mb-6">Admin Dashboard</h1>

      <div className="flex gap-1 mb-6 border-b border-gray-200 dark:border-gray-800">
        {TABS.map((tab) => (
          <button
            key={tab} onClick={() => setActiveTab(tab)}
            className={`px-4 py-2 text-sm font-medium border-b-2 -mb-px ${
              activeTab === tab ? 'border-brand-600 text-brand-600 dark:text-brand-400' : 'border-transparent text-gray-500'
            }`}
          >
            {tab}
          </button>
        ))}
      </div>

      {activeTab === 'Overview' && <OverviewTab />}
      {activeTab === 'Users' && <UsersTab />}
      {activeTab === 'Audit Log' && <AuditLogTab />}
      {activeTab === 'Sign Dictionary' && <DictionaryTab />}
    </div>
  );
}

function OverviewTab() {
  const [stats, setStats] = useState(null);
  useEffect(() => { fetchGlobalAnalytics().then(setStats).catch((err) => toast.error(extractErrorMessage(err))); }, []);
  if (!stats) return <LoadingSpinner />;

  return (
    <div className="grid sm:grid-cols-2 md:grid-cols-4 gap-4">
      <StatCard label="Total Users" value={stats.total_users} />
      <StatCard label="Total Translations" value={stats.total_translations} />
      <StatCard label="Avg. Confidence" value={`${Math.round((stats.average_confidence || 0) * 100)}%`} />
      <StatCard label="Unreviewed Feedback" value={stats.unreviewed_feedback_count} />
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

function UsersTab() {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);

  const load = useCallback(() => {
    setLoading(true);
    adminService.fetchUsers().then((data) => setUsers(data.items)).catch((err) => toast.error(extractErrorMessage(err))).finally(() => setLoading(false));
  }, []);
  useEffect(() => { load(); }, [load]);

  const toggleRole = async (user) => {
    try {
      await adminService.updateUser(user.id, { role: user.role === 'admin' ? 'user' : 'admin' });
      toast.success('Role updated.');
      load();
    } catch (err) {
      toast.error(extractErrorMessage(err));
    }
  };

  const toggleActive = async (user) => {
    try {
      await adminService.updateUser(user.id, { is_active: !user.is_active });
      toast.success('Status updated.');
      load();
    } catch (err) {
      toast.error(extractErrorMessage(err));
    }
  };

  if (loading) return <LoadingSpinner />;

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="text-left text-gray-500 border-b border-gray-200 dark:border-gray-800">
            <th className="py-2 pr-4">Username</th>
            <th className="py-2 pr-4">Email</th>
            <th className="py-2 pr-4">Role</th>
            <th className="py-2 pr-4">Status</th>
            <th className="py-2 pr-4">Actions</th>
          </tr>
        </thead>
        <tbody>
          {users.map((u) => (
            <tr key={u.id} className="border-b border-gray-100 dark:border-gray-800">
              <td className="py-2 pr-4 font-medium">{u.username}</td>
              <td className="py-2 pr-4">{u.email}</td>
              <td className="py-2 pr-4 capitalize">{u.role}</td>
              <td className="py-2 pr-4">{u.is_active ? 'Active' : 'Deactivated'}</td>
              <td className="py-2 pr-4 flex gap-2">
                <button onClick={() => toggleRole(u)} className="text-xs px-2 py-1 rounded-md border border-gray-300 dark:border-gray-600">
                  {u.role === 'admin' ? 'Demote' : 'Promote'}
                </button>
                <button onClick={() => toggleActive(u)} className="text-xs px-2 py-1 rounded-md border border-gray-300 dark:border-gray-600">
                  {u.is_active ? 'Deactivate' : 'Activate'}
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function AuditLogTab() {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    adminService.fetchAuditLogs().then((data) => setLogs(data.items)).catch((err) => toast.error(extractErrorMessage(err))).finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingSpinner />;
  if (logs.length === 0) return <p className="text-gray-500 text-center py-12">No audit log entries yet.</p>;

  return (
    <div className="space-y-2">
      {logs.map((log) => (
        <div key={log.id} className="p-3 rounded-md border border-gray-200 dark:border-gray-800 text-sm">
          <div className="flex justify-between">
            <span className="font-mono font-medium">{log.action}</span>
            <span className="text-gray-400">{new Date(log.created_at).toLocaleString()}</span>
          </div>
          {log.target_type && <p className="text-gray-500 mt-1">Target: {log.target_type} #{log.target_id}</p>}
        </div>
      ))}
    </div>
  );
}

const CATEGORIES = [
  'alphabet', 'number', 'greeting', 'education', 'healthcare', 'government',
  'emergency', 'transportation', 'shopping', 'food', 'daily_conversation',
  'question', 'command', 'common_sentence',
];

function DictionaryTab() {
  const [entries, setEntries] = useState([]);
  const [loading, setLoading] = useState(true);
  const [newEntry, setNewEntry] = useState({ gloss_token: '', category: 'greeting', animation_clip_id: '' });

  const load = useCallback(() => {
    setLoading(true);
    adminService.fetchDictionary().then((data) => setEntries(data.items)).catch((err) => toast.error(extractErrorMessage(err))).finally(() => setLoading(false));
  }, []);
  useEffect(() => { load(); }, [load]);

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await adminService.createDictionaryEntry({
        ...newEntry,
        animation_clip_id: parseInt(newEntry.animation_clip_id, 10),
      });
      toast.success('Dictionary entry added.');
      setNewEntry({ gloss_token: '', category: 'greeting', animation_clip_id: '' });
      load();
    } catch (err) {
      toast.error(extractErrorMessage(err));
    }
  };

  const handleDelete = async (id) => {
    try {
      await adminService.deleteDictionaryEntry(id);
      toast.success('Entry deleted.');
      load();
    } catch (err) {
      toast.error(extractErrorMessage(err));
    }
  };

  return (
    <div>
      <form onSubmit={handleCreate} className="flex flex-wrap gap-2 mb-6 p-4 rounded-lg border border-gray-200 dark:border-gray-800">
        <input
          required placeholder="GLOSS_TOKEN" value={newEntry.gloss_token}
          onChange={(e) => setNewEntry({ ...newEntry, gloss_token: e.target.value.toUpperCase() })}
          className="flex-1 min-w-[140px] rounded border border-gray-300 dark:border-gray-600 bg-transparent p-2 text-sm"
        />
        <select
          value={newEntry.category} onChange={(e) => setNewEntry({ ...newEntry, category: e.target.value })}
          className="rounded border border-gray-300 dark:border-gray-600 bg-transparent p-2 text-sm"
        >
          {CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
        </select>
        <input
          required type="number" placeholder="Animation Clip ID" value={newEntry.animation_clip_id}
          onChange={(e) => setNewEntry({ ...newEntry, animation_clip_id: e.target.value })}
          className="w-40 rounded border border-gray-300 dark:border-gray-600 bg-transparent p-2 text-sm"
        />
        <button type="submit" className="px-4 py-2 text-sm rounded-md bg-brand-600 text-white">Add Entry</button>
      </form>

      {loading ? <LoadingSpinner /> : (
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left text-gray-500 border-b border-gray-200 dark:border-gray-800">
                <th className="py-2 pr-4">Gloss Token</th>
                <th className="py-2 pr-4">Category</th>
                <th className="py-2 pr-4">Description</th>
                <th className="py-2 pr-4">Actions</th>
              </tr>
            </thead>
            <tbody>
              {entries.map((entry) => (
                <tr key={entry.id} className="border-b border-gray-100 dark:border-gray-800">
                  <td className="py-2 pr-4 font-mono font-medium">{entry.gloss_token}</td>
                  <td className="py-2 pr-4">{entry.category}</td>
                  <td className="py-2 pr-4 text-gray-500">{entry.description || '—'}</td>
                  <td className="py-2 pr-4">
                    <button onClick={() => handleDelete(entry.id)} className="text-xs px-2 py-1 rounded-md text-red-600 border border-red-200 dark:border-red-900">
                      Delete
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
