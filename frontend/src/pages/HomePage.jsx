import React from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/authContext';

const FEATURES = [
  { title: 'Multi-language input', body: 'Type in English, Hindi, or Marathi — the pipeline detects the language automatically.' },
  { title: 'Real ISL grammar', body: 'A hybrid rule-based + AI gloss engine reorders sentences into actual Indian Sign Language grammar, not word-for-word signing.' },
  { title: 'Live 3D avatar', body: 'A real-time animated avatar signs the translation instantly — no prerecorded video clips.' },
  { title: 'Confidence & feedback', body: 'Every translation shows a confidence score, and you can flag corrections to help the system improve.' },
];

export default function HomePage() {
  const { isAuthenticated } = useAuth();

  return (
    <div className="max-w-5xl mx-auto px-4 py-16">
      <div className="text-center mb-16">
        <h1 className="text-4xl md:text-5xl font-bold mb-4">
          Text to <span className="text-brand-600 dark:text-brand-400">Indian Sign Language</span>, instantly
        </h1>
        <p className="text-lg text-gray-600 dark:text-gray-400 max-w-2xl mx-auto mb-8">
          An AI-powered translator that converts English, Hindi, and Marathi text into ISL gloss
          and animates it with a real-time 3D avatar.
        </p>
        <Link
          to={isAuthenticated ? '/translator' : '/register'}
          className="inline-block px-8 py-3 rounded-lg bg-brand-600 text-white font-semibold hover:bg-brand-700 transition-colors"
        >
          {isAuthenticated ? 'Open Translator' : 'Get Started Free'}
        </Link>
      </div>

      <div className="grid md:grid-cols-2 gap-6">
        {FEATURES.map((f) => (
          <div key={f.title} className="p-6 rounded-xl border border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-800/50">
            <h3 className="font-semibold text-lg mb-2">{f.title}</h3>
            <p className="text-gray-600 dark:text-gray-400 text-sm">{f.body}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
