import React, { useEffect, useState } from 'react';
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Legend } from 'recharts';
import { fetchPersonalAnalytics } from '../services/analyticsService';
import LoadingSpinner from '../components/LoadingSpinner';

const COLORS = ['#3660f0', '#5983f8', '#90aefc', '#bed0fd'];

export default function AnalyticsPage() {
  const [stats, setStats] = useState(null);

  useEffect(() => { fetchPersonalAnalytics().then(setStats); }, []);

  if (!stats) return <LoadingSpinner />;

  const languageData = Object.entries(stats.language_breakdown || {}).map(([name, value]) => ({ name: name.toUpperCase(), value }));
  const sourceData = Object.entries(stats.gloss_source_breakdown || {}).map(([name, value]) => ({ name, value }));
  const tokenData = (stats.most_common_gloss_tokens || []).slice(0, 8);

  return (
    <div className="max-w-5xl mx-auto px-4 py-8">
      <h1 className="text-2xl font-bold mb-6">Your Translation Analytics</h1>

      <div className="grid sm:grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        <StatCard label="Total Translations" value={stats.total_translations} />
        <StatCard label="Avg. Confidence" value={`${Math.round((stats.average_confidence || 0) * 100)}%`} />
        <StatCard label="Feedback Given" value={stats.feedback_count} />
        <StatCard
          label="Approval Rate"
          value={stats.feedback_approval_rate != null ? `${Math.round(stats.feedback_approval_rate * 100)}%` : '—'}
        />
      </div>

      <div className="grid md:grid-cols-2 gap-6">
        <ChartCard title="Language Breakdown">
          {languageData.length === 0 ? <EmptyChart /> : (
            <ResponsiveContainer width="100%" height={220}>
              <PieChart>
                <Pie data={languageData} dataKey="value" nameKey="name" outerRadius={80} label>
                  {languageData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          )}
        </ChartCard>

        <ChartCard title="Gloss Engine Source">
          {sourceData.length === 0 ? <EmptyChart /> : (
            <ResponsiveContainer width="100%" height={220}>
              <PieChart>
                <Pie data={sourceData} dataKey="value" nameKey="name" outerRadius={80} label>
                  {sourceData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          )}
        </ChartCard>

        <ChartCard title="Most Common Gloss Tokens" full>
          {tokenData.length === 0 ? <EmptyChart /> : (
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={tokenData}>
                <XAxis dataKey="token" tick={{ fontSize: 12 }} />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Bar dataKey="count" fill="#3660f0" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          )}
        </ChartCard>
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

function ChartCard({ title, children, full }) {
  return (
    <div className={`p-4 rounded-lg border border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-800/50 ${full ? 'md:col-span-2' : ''}`}>
      <h3 className="font-semibold mb-3">{title}</h3>
      {children}
    </div>
  );
}

function EmptyChart() {
  return <p className="text-sm text-gray-400 text-center py-12">No data yet — translate something first!</p>;
}
