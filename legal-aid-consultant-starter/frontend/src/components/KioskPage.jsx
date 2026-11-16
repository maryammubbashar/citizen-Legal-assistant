import { useEffect, useRef, useState } from 'react';
import {
  ArrowLeft,
  Clock3,
  HandHeart,
  House,
  MessageSquareText,
  Mic,
  ShieldCheck,
  Volume2,
} from 'lucide-react';

const examples = [
  'My landlord is asking me to leave',
  'I have not been paid my wages',
  'How do I file for khula?',
];

export default function KioskPage({ onHome, onStartQuestion }) {
  const [question, setQuestion] = useState('');
  const [timedOut, setTimedOut] = useState(false);
  const [remaining, setRemaining] = useState(90);
  const lastActivity = useRef(Date.now());
  const recognitionRef = useRef(null);
  const [listening, setListening] = useState(false);
  const [voiceMessage, setVoiceMessage] = useState('');

  useEffect(() => {
    const timer = window.setInterval(() => {
      const idleFor = Math.floor((Date.now() - lastActivity.current) / 1000);
      const left = Math.max(0, 90 - idleFor);
      setRemaining(left);
      if (left === 0) setTimedOut(true);
    }, 1000);
    return () => window.clearInterval(timer);
  }, []);

  function resetIdleTimer() {
    lastActivity.current = Date.now();
    setRemaining(90);
  }

  function startQuestion(event) {
    event.preventDefault();
    const value = question.trim();
    if (!value) return;
    setTimedOut(false);
    onStartQuestion(value);
  }

  function handleVoiceInput() {
    if (listening) {
      recognitionRef.current?.stop();
      return;
    }

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      setVoiceMessage(
        'Voice input is not supported in this browser. You can type your question instead.',
      );
      return;
    }

    const recognition = new SpeechRecognition();
    recognition.lang = 'en-PK';
    recognition.interimResults = false;
    recognition.onstart = () => {
      setListening(true);
      setVoiceMessage('Listening…');
    };
    recognition.onresult = (event) => {
      const transcript = event.results[0]?.[0]?.transcript;
      if (transcript) {
        setQuestion((current) => [current.trim(), transcript].filter(Boolean).join(' '));
        setVoiceMessage('Voice input added to your question.');
      }
    };
    recognition.onerror = (event) => {
      setListening(false);
      setVoiceMessage(
        event.error === 'not-allowed'
          ? 'Microphone permission was denied. Allow microphone access or type your question.'
          : `Voice input could not start (${event.error}).`,
      );
    };
    recognition.onend = () => setListening(false);
    recognitionRef.current = recognition;
    try {
      recognition.start();
    } catch (error) {
      setVoiceMessage(
        'Voice input could not start. Check microphone permissions or type your question.',
      );
      console.error('Could not start kiosk voice recognition.', error);
    }
  }

  return (
    <div className="kiosk-page" onPointerDown={resetIdleTimer} onKeyDown={resetIdleTimer}>
      <header className="kiosk-header">
        <a
          className="kiosk-brand"
          href="/"
          aria-label="Rahnuma home"
          onClick={(event) => {
            event.preventDefault();
            onHome();
          }}
        >
          <span className="kiosk-mark" aria-hidden="true">
            ر
          </span>
          <span>
            <strong>Rahnuma</strong>
            <small lang="ur" dir="rtl">
              رہنما
            </small>
          </span>
        </a>
        <button type="button" className="kiosk-back" onClick={onHome}>
          <ArrowLeft size={18} /> Exit kiosk
        </button>
      </header>
      <main className="kiosk-main">
        <div className="kiosk-intro">
          <span className="kiosk-emblem">
            <House size={28} />
          </span>
          <p className="conversation-eyebrow">YOUR LEGAL GUIDE FOR PUNJAB</p>
          <h1>How can we guide you today?</h1>
          <p>
            Ask a legal question in English, Urdu, or Roman Urdu. We&apos;ll guide you one step at a
            time.
          </p>
        </div>
        <form className="kiosk-question-card" onSubmit={startQuestion}>
          <label htmlFor="kiosk-question">What would you like help with?</label>
          <textarea
            id="kiosk-question"
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            placeholder="Type your question here…"
            rows={3}
            maxLength={2000}
          />
          <div className="kiosk-composer-tools">
            <button
              type="button"
              className={`kiosk-mic${listening ? ' is-listening' : ''}`}
              onClick={handleVoiceInput}
              aria-label={listening ? 'Stop voice input' : 'Speak your question'}
            >
              <Mic size={17} /> {listening ? 'Listening…' : 'Speak your question'}
            </button>
            <button type="submit" className="button button-primary" disabled={!question.trim()}>
              <MessageSquareText size={18} /> Start consultation
            </button>
          </div>
          <p className="kiosk-voice-note" role="status">
            {voiceMessage ||
              'You can type your question or use voice input if your browser supports it.'}
          </p>
        </form>
        <section className="kiosk-examples" aria-labelledby="kiosk-examples-title">
          <h2 id="kiosk-examples-title">Choose an example to get started</h2>
          <div className="kiosk-example-grid">
            {examples.map((item) => (
              <button
                type="button"
                key={item}
                onClick={() => {
                  setQuestion(item);
                  resetIdleTimer();
                }}
              >
                <span>
                  <MessageSquareText size={20} />
                </span>
                {item}
              </button>
            ))}
          </div>
        </section>
        <div className="kiosk-safety">
          <p>
            <ShieldCheck size={19} /> Your privacy matters. Please don&apos;t share your CNIC
            number.
          </p>
          <p>
            <HandHeart size={19} /> General legal information only — not legal advice.
          </p>
        </div>
      </main>
      <footer className="kiosk-footer">
        <span>
          <Volume2 size={16} /> English · اردو · Roman Urdu
        </span>
        <span>
          <Clock3 size={16} /> Returns to the welcome screen after inactivity
        </span>
        <span>Punjab &amp; Federal law</span>
      </footer>
      {timedOut && (
        <div className="kiosk-timeout-overlay">
          <section
            className="kiosk-timeout-card"
            role="dialog"
            aria-modal="true"
            aria-labelledby="timeout-title"
          >
            <span className="kiosk-timeout-icon">
              <Clock3 size={25} />
            </span>
            <p className="conversation-eyebrow">SESSION PAUSED</p>
            <h2 id="timeout-title">Are you still there?</h2>
            <p>Your session is about to end to help protect your privacy.</p>
            <div className="kiosk-timeout-actions">
              <button type="button" className="button button-outline" onClick={onHome}>
                End session
              </button>
              <button
                type="button"
                className="button button-primary"
                onClick={() => {
                  setTimedOut(false);
                  resetIdleTimer();
                }}
              >
                Continue
              </button>
            </div>
          </section>
        </div>
      )}
      {!timedOut && remaining <= 15 && (
        <div className="kiosk-timeout-hint" role="status">
          Session reset in {remaining} seconds
        </div>
      )}
    </div>
  );
}
