import React from 'react';

export default function ConfidenceBadge({ score, source }) {
  const pct = Math.round((score ?? 0) * 100);
  const color = pct >= 80 ? 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200'
    : pct >= 55 ? 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200'
    : 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200';

  const sourceLabel = { rule_based: 'Rule-based', llm_assisted: 'AI-assisted', hybrid: 'Hybrid' }[source] || source;

  return (
    <span className={`inline-flex items-center gap-2 px-2.5 py-1 rounded-full text-xs font-medium ${color}`}>
      {pct}% confidence
      {sourceLabel && <span className="opacity-70">· {sourceLabel}</span>}
    </span>
  );
}
