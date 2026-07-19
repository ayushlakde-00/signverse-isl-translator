import React, { useState, useCallback } from 'react';
import toast from 'react-hot-toast';
import { Mic, Download, Star, Volume2, VolumeX, FileText } from 'lucide-react';
import { AvatarStage, AvatarControls } from '../avatar';
import { useAvatarStore } from '../context/avatarStore';
import ConfidenceBadge from '../components/ConfidenceBadge';
import FeedbackModal from '../components/FeedbackModal';
import { createTranslation } from '../services/translationService';
import { addFavorite } from '../services/favoritesService';
import { updateSettings } from '../services/settingsService';
import { extractErrorMessage } from '../services/apiClient';
import { speak, stopSpeaking, isSpeaking, isTtsSupported } from '../services/textToSpeech';
import { generateTranslationReportPdf } from '../services/pdfReportService';
import { cacheTranslation } from '../services/offlineCache';

const SAMPLE_SENTENCES = [
  'Where is the hospital?',
  'I want water',
  'Thank you for your help',
  'What is your name?',
];

export default function TranslatorPage() {
  const [inputText, setInputText] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [showFeedback, setShowFeedback] = useState(false);
  const [speaking, setSpeaking] = useState(false);
  const [voiceSupported] = useState(() => 'webkitSpeechRecognition' in window || 'SpeechRecognition' in window);
  const playSequence = useAvatarStore((s) => s.playSequence);

  const handleTranslate = useCallback(async (e) => {
    e?.preventDefault();
    if (!inputText.trim()) return;
    setLoading(true);
    try {
      const data = await createTranslation(inputText);
      setResult(data);
      playSequence(data.animation_sequence);
      cacheTranslation(data); // fire-and-forget: keeps offline history/replay in sync
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, [inputText, playSequence]);

  const handleReplay = () => {
    if (result) playSequence([...result.animation_sequence]);
  };

  const handleFavorite = async () => {
    try {
      await addFavorite(result.id);
      toast.success('Added to favorites!');
    } catch (err) {
      toast.error(extractErrorMessage(err));
    }
  };

  const handleDownloadGloss = () => {
    if (!result) return;
    const blob = new Blob([result.gloss_text], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `isl-gloss-${result.id}.txt`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleDownloadReport = () => {
    if (!result) return;
    generateTranslationReportPdf(result);
  };

  const handleToggleSpeak = () => {
    if (!result) return;
    if (isSpeaking()) {
      stopSpeaking();
      setSpeaking(false);
      return;
    }
    setSpeaking(true);
    speak(result.english_text, { onEnd: () => setSpeaking(false) });
  };

  const handleVoiceInput = () => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      toast.error('Voice input is not supported in this browser.');
      return;
    }
    const recognition = new SpeechRecognition();
    recognition.lang = 'en-US';
    recognition.onresult = (event) => setInputText(event.results[0][0].transcript);
    recognition.onerror = () => toast.error('Voice input failed.');
    recognition.start();
  };

  const persistAvatarSetting = async (patch) => {
    try {
      await updateSettings(patch);
    } catch (err) {
      toast.error(extractErrorMessage(err));
    }
  };

  return (
    <div className="max-w-6xl mx-auto px-4 py-8 grid lg:grid-cols-2 gap-8">
      <div>
        <h1 className="text-2xl font-bold mb-4">Translate to Indian Sign Language</h1>

        <form onSubmit={handleTranslate} className="space-y-3">
          <div className="relative">
            <textarea
              value={inputText} onChange={(e) => setInputText(e.target.value)}
              rows={4} placeholder="Type in English, Hindi, or Marathi..."
              className="w-full rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 p-3 pr-12"
            />
            {voiceSupported && (
              <button
                type="button" onClick={handleVoiceInput}
                className="absolute right-3 top-3 p-2 rounded-full hover:bg-gray-100 dark:hover:bg-gray-700"
                title="Voice input"
              >
                <Mic size={18} />
              </button>
            )}
          </div>

          <div className="flex flex-wrap gap-2">
            {SAMPLE_SENTENCES.map((s) => (
              <button
                key={s} type="button" onClick={() => setInputText(s)}
                className="text-xs px-2 py-1 rounded-full border border-gray-300 dark:border-gray-600 hover:bg-gray-100 dark:hover:bg-gray-700"
              >
                {s}
              </button>
            ))}
          </div>

          <button
            type="submit" disabled={loading || !inputText.trim()}
            className="w-full py-2.5 rounded-lg bg-brand-600 text-white font-semibold disabled:opacity-50"
          >
            {loading ? 'Translating...' : 'Translate'}
          </button>
        </form>

        {result && (
          <div className="mt-6 space-y-4">
            <div className="p-4 rounded-lg border border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-800/50">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium text-gray-500">Detected Language</span>
                <span className="text-sm font-semibold">
                  {{
                    en: "English",
                    hi: "Hindi",
                    mr: "Marathi",
                  }[result.input_language] || result.input_language}</span>
              </div>
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium text-gray-500">English</span>
                <span className="text-sm">{result.english_text}</span>
              </div>
              <div className="flex items-center justify-between mb-3">
                <span className="text-sm font-medium text-gray-500">ISL Gloss</span>
                <span className="text-sm font-mono font-semibold">{result.gloss_text}</span>
              </div>
              <ConfidenceBadge score={result.confidence_score} source={result.gloss_source} />
              {result.unknown_words?.length > 0 && (
                <p className="text-xs text-yellow-600 dark:text-yellow-400 mt-2">
                  Fingerspelled (no dictionary match): {result.unknown_words.join(', ')}
                </p>
              )}
            </div>

            <div className="flex flex-wrap gap-2">
              <button onClick={handleReplay} className="px-3 py-1.5 text-sm rounded-md border border-gray-300 dark:border-gray-600">
                Replay Animation
              </button>
              {isTtsSupported() && (
                <button
                  onClick={handleToggleSpeak}
                  className="flex items-center gap-1 px-3 py-1.5 text-sm rounded-md border border-gray-300 dark:border-gray-600"
                >
                  {speaking ? <VolumeX size={14} /> : <Volume2 size={14} />} {speaking ? 'Stop' : 'Listen'}
                </button>
              )}
              <button onClick={handleFavorite} className="flex items-center gap-1 px-3 py-1.5 text-sm rounded-md border border-gray-300 dark:border-gray-600">
                <Star size={14} /> Favorite
              </button>
              <button onClick={handleDownloadGloss} className="flex items-center gap-1 px-3 py-1.5 text-sm rounded-md border border-gray-300 dark:border-gray-600">
                <Download size={14} /> Download Gloss
              </button>
              <button onClick={handleDownloadReport} className="flex items-center gap-1 px-3 py-1.5 text-sm rounded-md border border-gray-300 dark:border-gray-600">
                <FileText size={14} /> PDF Report
              </button>
              <button
                onClick={() => setShowFeedback(true)}
                className="px-3 py-1.5 text-sm rounded-md bg-gray-100 dark:bg-gray-700"
              >
                Rate this translation
              </button>
            </div>
          </div>
        )}
      </div>

      <div>
        <AvatarStage height="420px" />
        <div className="mt-4">
          <AvatarControls onPersist={persistAvatarSetting} />
        </div>
      </div>

      {showFeedback && result && (
        <FeedbackModal
          translationId={result.id}
          onClose={() => setShowFeedback(false)}
        />
      )}
    </div>
  );
}
