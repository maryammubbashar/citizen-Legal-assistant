import { useCallback, useEffect, useRef, useState } from 'react';

const VOICE_UNAVAILABLE = 'Voice not available for this language on this device';
const SPEECH_ERROR = 'The response could not be read aloud.';
const MAX_CHUNK_LENGTH = 220;

function cleanSpeechText(content) {
  return content
    .replace(/\[\d+\]/g, ' ')
    .replace(/[`*_#>]/g, ' ')
    .replace(/[^\p{L}\p{N}\p{M}\s.,!?؟۔:;'"()-]/gu, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

function splitSpeechText(content) {
  const sentences = cleanSpeechText(content).split(/(?<=[.!?؟۔])\s+/u);
  const chunks = [];

  sentences.forEach((sentence) => {
    let current = '';
    sentence.split(/\s+/).forEach((word) => {
      if (current && `${current} ${word}`.length > MAX_CHUNK_LENGTH) {
        chunks.push(current);
        current = word;
      } else {
        current = current ? `${current} ${word}` : word;
      }
    });
    if (current) chunks.push(current);
  });

  return chunks;
}

function speechLanguage(language) {
  if (language === 'ur' || language === 'ur-Latn') return 'ur-PK';
  if (language === 'pa') return 'pa-PK';
  return 'en-PK';
}

function findVoice(voices, language) {
  const prefix = language.split('-')[0].toLowerCase();
  return voices.find((voice) => voice.lang.toLowerCase().split('-')[0] === prefix);
}

export default function useSpeech() {
  const [playback, setPlayback] = useState({
    messageId: null,
    status: 'idle',
    notice: '',
    noticeMessageId: null,
  });
  const runRef = useRef(0);
  const speechRef = useRef(null);

  const stop = useCallback(() => {
    runRef.current += 1;
    speechRef.current = null;
    if ('speechSynthesis' in window) window.speechSynthesis.cancel();
    setPlayback({
      messageId: null,
      status: 'idle',
      notice: '',
      noticeMessageId: null,
    });
  }, []);

  const start = useCallback((messageId, content, language) => {
    runRef.current += 1;
    const run = runRef.current;
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
      speechRef.current = window.speechSynthesis;
    }

    if (!('speechSynthesis' in window) || !('SpeechSynthesisUtterance' in window)) {
      speechRef.current = null;
      setPlayback({
        messageId,
        status: 'idle',
        notice: 'Read-aloud is not supported in this browser.',
        noticeMessageId: messageId,
      });
      return;
    }

    const chunks = splitSpeechText(content);
    if (!chunks.length) {
      speechRef.current = null;
      setPlayback({
        messageId: null,
        status: 'idle',
        notice: '',
        noticeMessageId: null,
      });
      return;
    }

    const speech = window.speechSynthesis;
    const targetLanguage = speechLanguage(language);
    const voice = findVoice(speech.getVoices(), targetLanguage);
    if (!voice) {
      speechRef.current = null;
      setPlayback({
        messageId,
        status: 'idle',
        notice: VOICE_UNAVAILABLE,
        noticeMessageId: messageId,
      });
      return;
    }

    speechRef.current = speech;
    setPlayback({
      messageId,
      status: 'speaking',
      notice: '',
      noticeMessageId: null,
    });

    let chunkIndex = 0;
    const speakNext = () => {
      if (run !== runRef.current || chunkIndex >= chunks.length) {
        if (run === runRef.current) {
          speechRef.current = null;
          setPlayback({
            messageId: null,
            status: 'idle',
            notice: '',
            noticeMessageId: null,
          });
        }
        return;
      }

      const utterance = new window.SpeechSynthesisUtterance(chunks[chunkIndex]);
      chunkIndex += 1;
      utterance.lang = targetLanguage;
      utterance.voice = voice;
      utterance.onend = speakNext;
      utterance.onerror = (event) => {
        if (run !== runRef.current || event.error === 'canceled') return;
        speechRef.current = null;
        setPlayback({
          messageId,
          status: 'idle',
          notice: SPEECH_ERROR,
          noticeMessageId: messageId,
        });
      };
      speech.speak(utterance);
    };

    speakNext();
  }, []);

  const pause = useCallback(() => {
    if (speechRef.current) {
      speechRef.current.pause();
      setPlayback((current) => ({ ...current, status: 'paused' }));
    }
  }, []);

  const resume = useCallback(() => {
    if (speechRef.current) {
      speechRef.current.resume();
      setPlayback((current) => ({ ...current, status: 'speaking' }));
    }
  }, []);

  useEffect(() => {
    const stopOnPageHide = () => stop();
    window.addEventListener('pagehide', stopOnPageHide);
    return () => {
      window.removeEventListener('pagehide', stopOnPageHide);
      stop();
    };
  }, [stop]);

  return { playback, start, pause, resume, stop };
}
