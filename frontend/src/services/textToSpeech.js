/**
 * Text-to-Speech via the browser's native Web Speech API
 * (`window.speechSynthesis`) — no external service/API key needed. Reads
 * the translated English text aloud, which pairs with the avatar's signed
 * output for hearing users learning ISL or for accessibility.
 */

export function isTtsSupported() {
  return typeof window !== 'undefined' && 'speechSynthesis' in window;
}

let currentUtterance = null;

/**
 * @param {string} text
 * @param {object} options - { lang = 'en-US', rate = 1.0, onEnd }
 */
export function speak(text, { lang = 'en-US', rate = 1.0, onEnd } = {}) {
  if (!isTtsSupported() || !text?.trim()) return;

  window.speechSynthesis.cancel(); // stop any previous utterance first

  const utterance = new SpeechSynthesisUtterance(text);
  utterance.lang = lang;
  utterance.rate = Math.max(0.5, Math.min(2.0, rate));
  if (onEnd) utterance.onend = onEnd;

  currentUtterance = utterance;
  window.speechSynthesis.speak(utterance);
}

export function stopSpeaking() {
  if (isTtsSupported()) window.speechSynthesis.cancel();
  currentUtterance = null;
}

export function isSpeaking() {
  return isTtsSupported() && window.speechSynthesis.speaking;
}
