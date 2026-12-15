import { useCallback, useEffect, useRef, useState } from 'react';
import {
  ArrowLeft,
  BookOpen,
  ChevronDown,
  ChevronRight,
  CircleHelp,
  Clock3,
  Copy,
  House,
  Menu,
  MessageSquareText,
  Mic,
  Pause,
  Play,
  Send,
  ShieldCheck,
  Square,
  X,
} from 'lucide-react';
import useChat from '../hooks/useChat';
import useConversations from '../hooks/useConversations';
import useLegalCategories from '../hooks/useLegalCategories';
import useSpeech from '../hooks/useSpeech';
import { overrideConversationCategory, sendFeedback as postFeedback } from '../services/api';
import { getCitationSelection, getSourcesMessage } from '../utils/messageSources';

const defaultLanguages = [
  { code: 'ur', name: 'اردو' },
  { code: 'ur-Latn', name: 'Roman' },
  { code: 'en', name: 'English' },
  { code: 'pa', name: 'پنجابی' },
];

const languageCodes = {
  English: 'en',
  اردو: 'ur',
  Roman: 'ur-Latn',
  پنجابی: 'pa',
};

function BrandMark() {
  return (
    <span className="conversation-brand-mark" aria-hidden="true">
      ر
    </span>
  );
}

function Header({
  isKiosk,
  onNewConsultation,
  onKiosk,
  onHome,
  onLegalAid,
  onAccessibility,
  textScale,
  language,
  onLanguageChange,
  onTextScale,
  languages = defaultLanguages,
}) {
  return (
    <header className="conversation-header">
      <a
        className="conversation-brand"
        href="/"
        aria-label="Rahnuma home"
        onClick={(event) => {
          event.preventDefault();
          onHome();
        }}
      >
        <BrandMark />
        <span>
          <strong>Rahnuma</strong>
          <small lang="ur" dir="rtl">
            رہنما
          </small>
        </span>
      </a>
      {!isKiosk && (
        <nav className="conversation-nav" aria-label="Conversation navigation">
          <a href="/#how">How it Works</a>
          <a href="/#about">About</a>
          <a href="/#aid">Help</a>
        </nav>
      )}
      <div className="conversation-header-actions">
        <div className="conversation-language-switch" role="group" aria-label="Choose language">
          {languages.map((item) => (
            <button
              type="button"
              key={item.code}
              lang={item.code}
              dir={item.code === 'ur' ? 'rtl' : 'ltr'}
              aria-pressed={language === item.name}
              className={language === item.name ? 'is-selected' : ''}
              onClick={() => onLanguageChange(item.name)}
            >
              {item.name}
            </button>
          ))}
        </div>
        <div className="conversation-text-size" aria-label="Text size">
          <button type="button" aria-label="Decrease text size" onClick={() => onTextScale(-1)}>
            A−
          </button>
          <button type="button" aria-label="Increase text size" onClick={() => onTextScale(1)}>
            A+
          </button>
          <span className="visually-hidden">Text size: {textScale}</span>
        </div>
        <button type="button" className="conversation-header-button" onClick={onAccessibility}>
          <ShieldCheck size={17} /> Accessibility
        </button>
        <button type="button" className="conversation-header-button" onClick={onLegalAid}>
          <House size={17} /> Legal Aid
        </button>
        {isKiosk ? (
          <button type="button" className="button button-outline conversation-new" onClick={onHome}>
            Exit kiosk
          </button>
        ) : (
          <>
            <button
              type="button"
              className="button button-outline conversation-new"
              onClick={onNewConsultation}
            >
              <MessageSquareText size={17} /> New consultation
            </button>
            <button type="button" className="conversation-kiosk-link" onClick={onKiosk}>
              Kiosk
            </button>
          </>
        )}
      </div>
    </header>
  );
}

function ConsentDialog({ onAccept }) {
  const [guidanceAccepted, setGuidanceAccepted] = useState(false);
  const [privacyAccepted, setPrivacyAccepted] = useState(false);
  const [microphoneAllowed, setMicrophoneAllowed] = useState(false);

  return (
    <div className="conversation-overlay">
      <section
        className="consent-dialog"
        role="dialog"
        aria-modal="true"
        aria-labelledby="consent-title"
      >
        <div className="consent-icon">
          <ShieldCheck size={24} />
        </div>
        <p className="conversation-eyebrow">BEFORE WE START</p>
        <h2 id="consent-title">A little about this service</h2>
        <p className="consent-description">
          Rahnuma provides general legal information to help you understand your options. It is not
          legal advice and does not replace a lawyer.
        </p>
        <label className="consent-option">
          <input
            type="checkbox"
            checked={guidanceAccepted}
            onChange={(event) => setGuidanceAccepted(event.target.checked)}
          />
          <span>I understand this is general information, not legal advice.</span>
        </label>
        <label className="consent-option">
          <input
            type="checkbox"
            checked={privacyAccepted}
            onChange={(event) => setPrivacyAccepted(event.target.checked)}
          />
          <span>
            I have read and agree to the <a href="/#privacy">Privacy Policy</a>.
          </span>
        </label>
        <label className="consent-option consent-optional">
          <input
            type="checkbox"
            checked={microphoneAllowed}
            onChange={(event) => setMicrophoneAllowed(event.target.checked)}
          />
          <span>
            Allow microphone use for voice questions <small>(optional; you can type instead)</small>
          </span>
        </label>
        <button
          type="button"
          className="button button-primary consent-continue"
          disabled={!guidanceAccepted || !privacyAccepted}
          onClick={onAccept}
        >
          Agree and continue <ChevronRight size={18} />
        </button>
        <p className="consent-safety">For your safety, please don&apos;t share your CNIC number.</p>
      </section>
    </div>
  );
}

function Drawer({ kind, onClose, preferences, onPreferenceChange, languages }) {
  const [city, setCity] = useState('');
  if (!kind) return null;

  const isAid = kind === 'legalAid';
  return (
    <div
      className="drawer-overlay"
      onMouseDown={(event) => event.target === event.currentTarget && onClose()}
    >
      <aside
        className="conversation-drawer"
        role="dialog"
        aria-modal="true"
        aria-labelledby="drawer-title"
      >
        <div className="drawer-heading">
          <div>
            <p className="conversation-eyebrow">
              {isAid ? 'SUPPORT NEAR YOU' : 'MAKE RAHNUMA WORK FOR YOU'}
            </p>
            <h2 id="drawer-title">{isAid ? 'Legal Aid' : 'Accessibility'}</h2>
          </div>
          <button type="button" className="drawer-close" aria-label="Close panel" onClick={onClose}>
            <X size={20} />
          </button>
        </div>
        {isAid ? (
          <>
            <p className="drawer-intro">Find a person who can help with your situation.</p>
            <label className="drawer-label" htmlFor="legal-aid-city">
              Choose your city
            </label>
            <select
              id="legal-aid-city"
              value={city}
              onChange={(event) => setCity(event.target.value)}
            >
              <option value="">Select a city</option>
              <option>Lahore</option>
              <option>Rawalpindi</option>
              <option>Faisalabad</option>
              <option>Multan</option>
              <option>Other / not listed</option>
            </select>
            <div className="aid-list">
              <h3>{city ? `Legal-aid options in ${city}` : 'Legal-aid options'}</h3>
              <article className="aid-option">
                <strong>District Legal Empowerment Committee</strong>
                <p>Ask your district courts for current eligibility and contact details.</p>
                <span>Contact details vary by district</span>
              </article>
              <article className="aid-option">
                <strong>Ministry of Human Rights</strong>
                <p>Check the official government website for current support options.</p>
                <a href="https://www.mohr.gov.pk/" target="_blank" rel="noreferrer">
                  Visit mohr.gov.pk <ChevronRight size={14} />
                </a>
              </article>
              <p className="prototype-warning">
                Confirm local services and contact details with an official source.
              </p>
            </div>
          </>
        ) : (
          <div className="accessibility-options">
            <label className="setting-row">
              <span>
                <strong>Text size</strong>
                <small>Make the words easier to read</small>
              </span>
              <select
                value={preferences.textScale}
                onChange={(event) => onPreferenceChange('textScale', Number(event.target.value))}
              >
                <option value={0}>Default</option>
                <option value={1}>Large</option>
                <option value={2}>Larger</option>
              </select>
            </label>
            <label className="setting-row">
              <span>
                <strong>High contrast</strong>
                <small>Increase contrast between text and background</small>
              </span>
              <input
                type="checkbox"
                checked={preferences.highContrast}
                onChange={(event) => onPreferenceChange('highContrast', event.target.checked)}
              />
            </label>
            <label className="setting-row">
              <span>
                <strong>Reduce motion</strong>
                <small>Limit animations and transitions</small>
              </span>
              <input
                type="checkbox"
                checked={preferences.reducedMotion}
                onChange={(event) => onPreferenceChange('reducedMotion', event.target.checked)}
              />
            </label>
            <label className="setting-row">
              <span>
                <strong>Larger buttons</strong>
                <small>Make controls easier to tap</small>
              </span>
              <input
                type="checkbox"
                checked={preferences.largeButtons}
                onChange={(event) => onPreferenceChange('largeButtons', event.target.checked)}
              />
            </label>
            <label className="drawer-label" htmlFor="accessibility-language">
              Language
            </label>
            <select
              id="accessibility-language"
              value={preferences.language}
              onChange={(event) => onPreferenceChange('language', event.target.value)}
            >
              {languages.map((item) => (
                <option key={item.code} value={item.name}>
                  {item.name}
                </option>
              ))}
            </select>
          </div>
        )}
      </aside>
    </div>
  );
}

function SourcesPanel({ sources, highlightedSourceId, isClarification, onClose }) {
  return (
    <aside className="sources-panel" aria-label="Legal text used for this answer">
      <div className="sources-heading">
        <div>
          <h2>Legal text used for this answer</h2>
        </div>
        <button
          type="button"
          className="sources-close"
          onClick={onClose}
          aria-label="Close sources"
        >
          <X size={18} />
        </button>
      </div>
      {isClarification ? null : sources.length === 0 ? (
        <p className="source-empty">No matching legal text was found for this answer.</p>
      ) : (
        sources.map((source) => (
          <article
            className={`source-card${String(source.id) === highlightedSourceId ? ' is-highlighted' : ''}`}
            id={`source-${source.id}`}
            key={source.id}
            tabIndex={-1}
          >
            <div className="source-card-title">
              <strong lang="en" dir="auto">{source.title}</strong>
              <span dir="auto">Page {source.page}</span>
            </div>
            <p lang="en" dir="auto">{source.excerpt}</p>
          </article>
        ))
      )}
    </aside>
  );
}

function AnswerContent({ content, sources, language, onCitationClick }) {
  const sourceIds = new Set(sources.map((source) => Number(source.id)));
  const parts = content.split(/(\[\d+\])/g);
  const isUrdu = language === 'ur';

  return (
    <p lang={language} dir={isUrdu ? 'rtl' : 'auto'}>
      {parts.map((part, index) => {
        const citation = part.match(/^\[(\d+)\]$/);
        if (!citation || !sourceIds.has(Number(citation[1]))) {
          return <span key={index}>{part}</span>;
        }
        return (
          <button
            type="button"
            className="citation-chip"
            key={index}
            dir="ltr"
            aria-label={`Go to source ${citation[1]}`}
            onClick={() => onCitationClick(citation[1])}
          >
            {part}
          </button>
        );
      })}
    </p>
  );
}

function FeedbackDialog({ onClose, onSubmit, saving }) {
  const [rating, setRating] = useState('');
  const [comment, setComment] = useState('');
  return (
    <div className="conversation-overlay">
      <section
        className="feedback-dialog"
        role="dialog"
        aria-modal="true"
        aria-labelledby="feedback-title"
      >
        <button
          type="button"
          className="drawer-close feedback-close"
          aria-label="Close feedback"
          onClick={onClose}
        >
          <X size={20} />
        </button>
        <p className="conversation-eyebrow">YOUR FEEDBACK</p>
        <h2 id="feedback-title">Was this answer helpful?</h2>
        <div className="feedback-rating" role="group" aria-label="Rate this answer">
          <button type="button" aria-pressed={rating === 'yes'} onClick={() => setRating('yes')}>
            👍 <span>Yes</span>
          </button>
          <button type="button" aria-pressed={rating === 'no'} onClick={() => setRating('no')}>
            👎 <span>No</span>
          </button>
        </div>
        <label htmlFor="feedback-comment">Tell us more (optional)</label>
        <textarea
          id="feedback-comment"
          value={comment}
          onChange={(event) => setComment(event.target.value)}
          maxLength={500}
          placeholder="What could we improve?"
        />
        <button
          type="button"
          className="button button-primary"
          disabled={!rating || saving}
          onClick={() => onSubmit({ rating, comment })}
        >
          {saving ? 'Sending…' : 'Send feedback'}
        </button>
      </section>
    </div>
  );
}

function ConversationMessage({ role, children, label }) {
  const assistant = role === 'assistant';
  return (
    <article className={`conversation-message ${assistant ? 'is-assistant' : 'is-user'}`}>
      {assistant && <BrandMark />}
      <div className="conversation-bubble-wrap">
        {assistant && <span className="message-author">Rahnuma</span>}
        <div className="conversation-bubble">
          {label && <span className="message-label">{label}</span>}
          {children}
        </div>
      </div>
    </article>
  );
}

export default function ConsultationPage({
  initialQuestion,
  languages = defaultLanguages,
  consentAccepted,
  onConsentAccept,
  onNewConsultation,
  onHome,
  onKiosk,
  isKiosk = false,
}) {
  const chat = useChat();
  const speech = useSpeech();
  const { stop: stopSpeech } = speech;
  const conversationState = useConversations({ enabled: consentAccepted });
  const { sendMessage: sendChatMessage } = chat;
  const { refresh: refreshConversations } = conversationState;
  const [question, setQuestion] = useState('');
  const [currentQuestion, setCurrentQuestion] = useState(initialQuestion || '');
  const [drawer, setDrawer] = useState('');
  const [feedbackMessage, setFeedbackMessage] = useState(null);
  const [feedbackSaving, setFeedbackSaving] = useState(false);
  const [feedbackSent, setFeedbackSent] = useState(false);
  const [feedbackOpen, setFeedbackOpen] = useState(false);
  const [sourcesOpen, setSourcesOpen] = useState(true);
  const [selectedSourcesMessageId, setSelectedSourcesMessageId] = useState(null);
  const [highlightedSourceId, setHighlightedSourceId] = useState('');
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [voiceState, setVoiceState] = useState('');
  const [toast, setToast] = useState('');
  const [preferences, setPreferences] = useState({
    textScale: 0,
    highContrast: false,
    reducedMotion: false,
    largeButtons: false,
    language: 'English',
  });
  const categoryLanguage = languageCodes[preferences.language] || 'en';
  const {
    categories,
    loading: categoriesLoading,
    error: categoriesError,
    retry: retryCategories,
  } = useLegalCategories(categoryLanguage);
  const speechLanguage = languageCodes[preferences.language] || 'en';
  const [categorySaving, setCategorySaving] = useState(false);
  const [categoryOverrideError, setCategoryOverrideError] = useState('');
  const [seconds, setSeconds] = useState(0);
  const [kioskTimedOut, setKioskTimedOut] = useState(false);
  const [kioskActivity, setKioskActivity] = useState(0);
  const conversationRef = useRef(null);
  const questionInputRef = useRef(null);
  const focusedClarificationRef = useRef(null);
  const recognitionRef = useRef(null);
  const initialSentRef = useRef('');
  const textScale = preferences.textScale;
  const sourcesMessage = getSourcesMessage(chat.messages, selectedSourcesMessageId);
  const displayedSources = sourcesMessage?.sources || [];

  useEffect(() => {
    const latestAssistant = [...chat.messages]
      .reverse()
      .find((message) => message.role === 'assistant');
    if (
      latestAssistant?.message_type === 'clarification' &&
      !latestAssistant.pending &&
      focusedClarificationRef.current !== latestAssistant.id
    ) {
      questionInputRef.current?.focus();
      focusedClarificationRef.current = latestAssistant.id;
    }
  }, [chat.messages]);

  useEffect(() => {
    if (!highlightedSourceId || !sourcesOpen) return;
    document
      .getElementById(`source-${highlightedSourceId}`)
      ?.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }, [highlightedSourceId, sourcesOpen, selectedSourcesMessageId]);

  useEffect(() => {
    if (isKiosk) return undefined;
    const timer = window.setInterval(() => setSeconds((value) => value + 1), 1000);
    return () => window.clearInterval(timer);
  }, [isKiosk]);

  useEffect(() => {
    if (!isKiosk || !consentAccepted) return undefined;
    const timer = window.setTimeout(() => setKioskTimedOut(true), 90000);
    return () => window.clearTimeout(timer);
  }, [isKiosk, consentAccepted, kioskActivity]);

  useEffect(() => {
    if (conversationRef.current) {
      conversationRef.current.scrollTop = conversationRef.current.scrollHeight;
    }
  }, [chat.messages, chat.streaming]);

  useEffect(() => () => recognitionRef.current?.stop(), []);

  function updatePreference(name, value) {
    setPreferences((current) => ({ ...current, [name]: value }));
  }

  function resetKioskIdleTimer() {
    setKioskTimedOut(false);
    setKioskActivity((current) => current + 1);
  }

  const sendQuestion = useCallback(
    async (value) => {
      const trimmed = value.trim();
      if (!trimmed || !consentAccepted) return false;
      stopSpeech();
      setCurrentQuestion(trimmed);
      setToast('');
      setSidebarOpen(false);
      setSelectedSourcesMessageId(null);
      setHighlightedSourceId('');
      const sent = await sendChatMessage({
        content: trimmed,
        language: speechLanguage,
      });
      if (sent) await refreshConversations();
      return sent;
    },
    [consentAccepted, refreshConversations, sendChatMessage, speechLanguage, stopSpeech],
  );

  useEffect(() => {
    if (!initialQuestion || !consentAccepted || initialSentRef.current === initialQuestion) return;
    initialSentRef.current = initialQuestion;
    void sendQuestion(initialQuestion);
  }, [consentAccepted, initialQuestion, sendQuestion]);

  async function submitTypedQuestion(event) {
    event.preventDefault();
    const value = question.trim();
    if (!value) return;
    setQuestion('');
    await sendQuestion(value);
  }

  function startVoiceInput() {
    if (voiceState === 'listening') {
      recognitionRef.current?.stop();
      return;
    }
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      setVoiceState('error');
      setToast('Voice input is not supported in this browser. You can type your question instead.');
      return;
    }
    const recognition = new SpeechRecognition();
    recognition.lang =
      preferences.language === 'اردو' || preferences.language === 'Roman' ? 'ur-PK' : 'en-PK';
    recognition.interimResults = false;
    recognition.onstart = () => setVoiceState('listening');
    recognition.onresult = (event) => {
      const transcript = event.results[0]?.[0]?.transcript;
      if (transcript) {
        setQuestion(transcript);
        setVoiceState('');
      }
    };
    recognition.onerror = (event) => {
      setVoiceState('error');
      setToast(
        event.error === 'not-allowed'
          ? 'Microphone permission was denied. Allow microphone access or type your question.'
          : `Voice input could not start (${event.error}).`,
      );
    };
    recognition.onend = () => setVoiceState((current) => (current === 'listening' ? '' : current));
    recognitionRef.current = recognition;
    try {
      recognition.start();
    } catch (error) {
      setVoiceState('error');
      setToast('Voice input could not start. Check microphone permissions or type your question.');
      console.error('Could not start voice recognition.', error);
    }
  }

  async function copyMessage(content) {
    try {
      await navigator.clipboard.writeText(content);
      setToast('Response copied.');
    } catch (error) {
      setToast('Could not copy automatically. Select and copy the response text instead.');
      console.error('Could not copy response.', error);
    }
  }

  function toggleAnswerSpeech(message) {
    if (speech.playback.messageId !== message.id) {
      const language = /[؀-ۿ]/u.test(message.content)
        ? 'ur'
        : message.speech_language || speechLanguage;
      speech.start(message.id, message.content, language);
    } else if (speech.playback.status === 'paused') {
      speech.resume();
    } else if (speech.playback.status === 'speaking') {
      speech.pause();
    } else {
      speech.start(
        message.id,
        message.content,
        message.speech_language || speechLanguage,
      );
    }
  }

  async function submitFeedback({ rating, comment }) {
    if (!feedbackMessage?.id || String(feedbackMessage.id).startsWith('local-')) {
      setToast('Wait for the response to finish before sending feedback.');
      return;
    }
    setFeedbackSaving(true);
    try {
      await postFeedback({
        message_id: feedbackMessage.id,
        helpful: rating === 'yes',
        comment: comment.trim() || null,
      });
      setFeedbackSent(true);
      setFeedbackOpen(false);
    } catch (error) {
      setToast(error.message || 'Feedback could not be sent. Please try again.');
    } finally {
      setFeedbackSaving(false);
    }
  }

  async function selectConversation(conversation) {
    stopSpeech();
    setSelectedSourcesMessageId(null);
    setHighlightedSourceId('');
    const loaded = await chat.loadConversation(conversation.id);
    if (loaded) {
      setCurrentQuestion(conversation.title);
      chat.setCategory(
        conversation.category_slug
          ? {
              slug: conversation.category_slug,
              confidence: conversation.category_confidence,
              source: conversation.category_source,
            }
          : null,
      );
      setSidebarOpen(false);
    }
  }

  async function changeCategory(categorySlug) {
    if (!chat.conversationId || !categorySlug || categorySaving) return;
    setCategorySaving(true);
    setCategoryOverrideError('');
    try {
      const updated = await overrideConversationCategory(chat.conversationId, categorySlug);
      chat.setCategory({
        slug: updated.category_slug,
        confidence: updated.category_confidence,
        source: updated.category_source,
      });
      await refreshConversations();
    } catch (error) {
      setCategoryOverrideError(error.message || 'The category could not be changed.');
    } finally {
      setCategorySaving(false);
    }
  }

  const detectedCategoryLabel =
    categories.find((category) => category.slug === chat.category?.slug)?.label ||
    chat.category?.label ||
    chat.category?.slug;

  const pageClass = [
    'conversation-page',
    preferences.highContrast && 'conversation-high-contrast',
    preferences.reducedMotion && 'conversation-reduced-motion',
    preferences.largeButtons && 'conversation-large-buttons',
    isKiosk && 'conversation-kiosk',
    textScale > 0 && `conversation-text-${textScale}`,
  ]
    .filter(Boolean)
    .join(' ');
  const latestUserQuestion = [...chat.messages]
    .reverse()
    .find((message) => message.role === 'user');

  return (
    <div
      className={pageClass}
      onPointerDown={isKiosk && !kioskTimedOut ? resetKioskIdleTimer : undefined}
      onKeyDown={isKiosk && !kioskTimedOut ? resetKioskIdleTimer : undefined}
    >
      <Header
        isKiosk={isKiosk}
        onNewConsultation={() => {
          stopSpeech();
          onNewConsultation();
        }}
        onKiosk={() => {
          stopSpeech();
          onKiosk();
        }}
        onHome={() => {
          stopSpeech();
          onHome();
        }}
        onLegalAid={() => setDrawer('legalAid')}
        onAccessibility={() => setDrawer('accessibility')}
        textScale={textScale}
        language={preferences.language}
        languages={languages}
        onLanguageChange={(value) => updatePreference('language', value)}
        onTextScale={(delta) =>
          updatePreference('textScale', Math.max(0, Math.min(2, textScale + delta)))
        }
      />
      <div className="conversation-banner">
        <button
          type="button"
          className="mobile-session-toggle"
          aria-expanded={sidebarOpen}
          onClick={() => setSidebarOpen((open) => !open)}
        >
          <Menu size={17} /> Session <ChevronDown size={15} />
        </button>
        <span>General legal information · verify important details with an official source</span>
        <span className="coverage-tooltip" title="No legal sources are verified in this version.">
          ⓘ
        </span>
        <span className="session-time">
          <Clock3 size={14} />{' '}
          {isKiosk
            ? '90-second idle timeout'
            : `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, '0')}`}
        </span>
      </div>
      <div className={`conversation-layout${isKiosk ? ' is-kiosk' : ''}`}>
        {!isKiosk && (
          <aside className={`conversation-sidebar${sidebarOpen ? ' is-open' : ''}`}>
            <button
              type="button"
              className="conversation-new-question"
              onClick={() => {
                stopSpeech();
                onNewConsultation();
              }}
            >
              <MessageSquareText size={18} /> New question
            </button>
            <h2>This session</h2>
            {currentQuestion ? (
              <p className="session-question">{currentQuestion}</p>
            ) : (
              <p className="session-empty">No questions yet.</p>
            )}
            <h2>Recent consultations</h2>
            {conversationState.loading && (
              <p className="session-empty" role="status">
                Loading conversations…
              </p>
            )}
            {conversationState.error && (
              <p role="alert">
                {conversationState.error}
                <button type="button" onClick={conversationState.refresh}>
                  Retry
                </button>
              </p>
            )}
            {conversationState.conversations.map((conversation) => (
              <button
                type="button"
                className="session-question"
                key={conversation.id}
                onClick={() => selectConversation(conversation)}
              >
                {conversation.title}
              </button>
            ))}
            <nav aria-label="Session menu">
              <a href="/#how">
                <CircleHelp size={17} /> How it works
              </a>
              <button type="button" onClick={() => setDrawer('legalAid')}>
                <House size={17} /> Legal Aid
              </button>
              <button type="button" onClick={() => setDrawer('accessibility')}>
                <ShieldCheck size={17} /> Accessibility
              </button>
              <button type="button" onClick={onKiosk}>
                <Menu size={17} /> Kiosk mode
              </button>
            </nav>
            <p className="privacy-nudge">
              <ShieldCheck size={16} /> Please don&apos;t share your CNIC number.
            </p>
            <button className="sidebar-home" type="button" onClick={onHome}>
              <ArrowLeft size={15} /> Back to Rahnuma home
            </button>
          </aside>
        )}
        <main className="conversation-main" id="conversation-main">
          <div className="conversation-scroll" ref={conversationRef}>
            {chat.messages.length === 0 && (
              <>
                <ConversationMessage role="assistant">
                  Assalam o Alaikum! Ask me about Tenant &amp; Property, Family, or Employer &amp;
                  Labour topics. I provide general information only and cannot verify legal
                  citations in this version.
                </ConversationMessage>
                <div className="empty-suggestions">
                  <p>Try asking about</p>
                  {[
                    'My landlord is asking me to leave',
                    'I have not been paid my wages',
                    'How do I file for khula?',
                  ].map((item) => (
                    <button type="button" key={item} onClick={() => void sendQuestion(item)}>
                      {item}
                    </button>
                  ))}
                </div>
              </>
            )}
            {chat.messages.map((message) => (
              <ConversationMessage role={message.role} key={message.id}>
                {message.role === 'assistant' ? (
                  <>
                    {message.message_type === 'clarification' && (
                      <span className="message-label">Clarification</span>
                    )}
                    <AnswerContent
                      content={message.content || (message.pending ? 'Preparing a response…' : '')}
                      sources={message.sources || []}
                      language={message.speech_language || speechLanguage}
                      onCitationClick={(sourceId) => {
                        const selection = getCitationSelection(message, sourceId);
                        if (!selection) return;
                        setSelectedSourcesMessageId(selection.messageId);
                        setHighlightedSourceId(selection.sourceId);
                        setSourcesOpen(true);
                      }}
                    />
                  </>
                ) : (
                  <p>{message.content}</p>
                )}
                {message.role === 'assistant' && message.id && !message.pending && (
                  <>
                    <div className="answer-actions">
                      {speech.playback.messageId === message.id ? (
                        <>
                          {speech.playback.status === 'paused' ? (
                            <button
                              type="button"
                              aria-label="Resume reading answer"
                              onClick={() => speech.resume()}
                            >
                              <Play size={17} aria-hidden="true" /> Resume
                            </button>
                          ) : (
                            <button
                              type="button"
                              aria-label="Pause reading answer"
                              onClick={() => speech.pause()}
                            >
                              <Pause size={17} aria-hidden="true" /> Pause
                            </button>
                          )}
                          <button
                            type="button"
                            aria-label="Stop reading answer"
                            onClick={() => speech.stop()}
                          >
                            <Square size={16} aria-hidden="true" /> Stop
                          </button>
                        </>
                      ) : (
                        <button
                          type="button"
                          aria-label="Listen to answer"
                          onClick={() => toggleAnswerSpeech(message)}
                        >
                          <Play size={17} aria-hidden="true" /> Listen
                        </button>
                      )}
                      {speech.playback.noticeMessageId === message.id && (
                        <span className="speech-notice" role="status">
                          {speech.playback.notice}
                        </span>
                      )}
                      <button type="button" onClick={() => void copyMessage(message.content)}>
                        <Copy size={15} /> Copy
                      </button>
                      <button
                        type="button"
                        onClick={() => {
                          setFeedbackMessage(message);
                          setFeedbackOpen(true);
                        }}
                      >
                        Give feedback
                      </button>
                    </div>
                    <p className="answer-disclaimer">
                      General information only — not legal advice. Verify important details with an
                      official source or qualified professional.
                    </p>
                  </>
                )}
              </ConversationMessage>
            ))}
            {chat.streaming && (
              <div className="voice-state" role="status">
                <span className="voice-pulse" /> Rahnuma is responding…
              </div>
            )}
            {chat.error && (
              <div className="refusal-card" role="alert">
                <h2>The response could not be completed</h2>
                <p>{chat.error}</p>
                {latestUserQuestion && (
                  <button
                    type="button"
                    onClick={() => void sendQuestion(latestUserQuestion.content)}
                  >
                    Retry question
                  </button>
                )}
              </div>
            )}
            {voiceState === 'listening' && (
              <div className="voice-state">
                <span className="voice-pulse" /> Listening… Speak your question.
              </div>
            )}
            {voiceState === 'error' && (
              <div className="voice-error" role="status">
                {toast}
              </div>
            )}
          </div>
          {chat.category?.slug && (
            <div className="detected-category">
              <span>{chat.category.source === 'user' ? 'Your topic:' : 'Detected topic:'}</span>
              <label>
                <span className="visually-hidden">Override the detected legal category</span>
                <select
                  aria-label="Detected legal category; choose another to override"
                  value={chat.category.slug}
                  onChange={(event) => void changeCategory(event.target.value)}
                  disabled={categorySaving || chat.streaming || categoriesLoading}
                >
                  <option value={chat.category.slug}>{detectedCategoryLabel}</option>
                  {categories
                    .filter((category) => category.slug !== chat.category.slug)
                    .map((category) => (
                      <option key={category.slug} value={category.slug}>
                        {category.label}
                      </option>
                    ))}
                </select>
              </label>
              {categorySaving && <span role="status">Saving…</span>}
              {categoryOverrideError && <span role="alert">{categoryOverrideError}</span>}
              {categoriesError && (
                <span role="status">
                  {categoriesError}{' '}
                  <button type="button" onClick={retryCategories}>
                    Retry
                  </button>
                </span>
              )}
            </div>
          )}
          <form className="conversation-composer" onSubmit={submitTypedQuestion}>
            <label className="visually-hidden" htmlFor="conversation-question">
              Type your question
            </label>
            <textarea
              id="conversation-question"
              ref={questionInputRef}
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="Type your question here…"
              rows={2}
              maxLength={2000}
            />
            <div className="composer-toolbar">
              <span>{voiceState === 'listening' ? 'Listening' : preferences.language}</span>
              <div>
                <button
                  type="button"
                  className={voiceState === 'listening' ? 'is-listening' : ''}
                  onClick={startVoiceInput}
                  aria-label={
                    voiceState === 'listening' ? 'Stop voice input' : 'Speak your question'
                  }
                  disabled={chat.streaming}
                >
                  <Mic size={18} />
                </button>
                <button
                  type="submit"
                  className="composer-send"
                  disabled={!question.trim() || chat.streaming}
                  aria-label="Send question"
                >
                  <Send size={17} />
                </button>
              </div>
            </div>
          </form>
          <p className="conversation-privacy">
            <ShieldCheck size={14} /> Please don&apos;t share your CNIC number.
          </p>
          {toast && voiceState !== 'error' && (
            <p className="conversation-toast" role="status">
              {toast}
            </p>
          )}
        </main>
        {sourcesOpen ? (
          <SourcesPanel
            sources={displayedSources}
            isClarification={sourcesMessage?.message_type === 'clarification'}
            highlightedSourceId={highlightedSourceId}
            onClose={() => setSourcesOpen(false)}
          />
        ) : (
          <button type="button" className="sources-reopen" onClick={() => setSourcesOpen(true)}>
            <BookOpen size={16} /> Sources
          </button>
        )}
      </div>
      {!consentAccepted && (
        <ConsentDialog
          onAccept={() => {
            onConsentAccept();
            resetKioskIdleTimer();
          }}
        />
      )}
      <Drawer
        kind={drawer}
        onClose={() => setDrawer('')}
        preferences={preferences}
        onPreferenceChange={updatePreference}
        languages={languages}
      />
      {feedbackOpen && (
        <FeedbackDialog
          onClose={() => setFeedbackOpen(false)}
          onSubmit={submitFeedback}
          saving={feedbackSaving}
        />
      )}
      {feedbackSent && (
        <div className="feedback-thanks" role="status">
          Thank you for your feedback.{' '}
          <button type="button" onClick={() => setFeedbackSent(false)} aria-label="Dismiss">
            ×
          </button>
        </div>
      )}
      {isKiosk && kioskTimedOut && (
        <div className="kiosk-timeout-overlay">
          <section
            className="kiosk-timeout-card"
            role="dialog"
            aria-modal="true"
            aria-labelledby="kiosk-chat-timeout-title"
          >
            <span className="kiosk-timeout-icon">
              <Clock3 size={25} />
            </span>
            <p className="conversation-eyebrow">SESSION PAUSED</p>
            <h2 id="kiosk-chat-timeout-title">Are you still there?</h2>
            <p>Your session is about to end to help protect your privacy.</p>
            <div className="kiosk-timeout-actions">
              <button type="button" className="button button-outline" onClick={onHome}>
                End session
              </button>
              <button type="button" className="button button-primary" onClick={resetKioskIdleTimer}>
                Continue
              </button>
            </div>
          </section>
        </div>
      )}
      <span className="visually-hidden" aria-live="polite">
        {toast}
      </span>
    </div>
  );
}
