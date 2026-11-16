import { useEffect, useRef, useState } from 'react';
import { MessageSquareText } from 'lucide-react';
import ConsultationPage from './components/ConsultationPage';
import KioskPage from './components/KioskPage';
import SiteHeader from './components/SiteHeader';
import QuestionCard from './components/QuestionCard';
import {
  AboutSection,
  AidSection,
  CoverageSection,
  Footer,
  HowItWorksSection,
  PrivacyBand,
  ProofSection,
} from './components/LandingSections';
import useLanguages from './hooks/useLanguages';
import useLegalCategories from './hooks/useLegalCategories';
import './styles.css';

const sampleAnswer =
  'Rahnuma is not connected to a verified legal-text library yet. Responses provide general information only and should be checked with an official source or qualified professional.';

function Dialog({ dialog, onClose, onAsk, onLegalAid }) {
  if (!dialog) return null;

  const content = {
    question: {
      title: 'Your question is ready',
      body: (
        <>
          <p className="dialog-intro">You asked:</p>
          <blockquote className="submitted-question">{dialog.question}</blockquote>
          <p>
            The live legal guidance service is not connected to this prototype yet. Please do not
            rely on it for legal decisions. For help with your circumstances, speak with a qualified
            lawyer or legal-aid provider.
          </p>
        </>
      ),
      action: 'Ask another question',
      onAction: onAsk,
    },
    help: {
      title: 'How Rahnuma can help',
      body: (
        <>
          <p>
            Rahnuma is designed to explain general Punjab and Federal law in everyday language and
            show the legal sections behind an answer.
          </p>
          <p>
            It is general information, not legal advice or representation. Please do not share your
            CNIC number or other sensitive personal information.
          </p>
        </>
      ),
      action: 'Find legal aid',
      onAction: onLegalAid,
    },
    legalAid: {
      title: 'Find legal aid',
      body: (
        <>
          <p>
            For help with a specific case, contact a qualified lawyer or use an official legal-aid
            or government service in your area.
          </p>
          <a
            className="dialog-resource"
            href="https://www.mohr.gov.pk/"
            target="_blank"
            rel="noreferrer"
          >
            Visit Pakistan’s Ministry of Human Rights
          </a>
        </>
      ),
      action: 'Done',
      onAction: onClose,
    },
  }[dialog.type];

  return (
    <div
      className="modal-backdrop"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget) onClose();
      }}
    >
      <section
        className="dialog-card"
        role="dialog"
        aria-modal="true"
        aria-labelledby="dialog-title"
      >
        <button
          className="dialog-close"
          type="button"
          onClick={onClose}
          aria-label="Close dialog"
          autoFocus
        >
          ×
        </button>
        <p className="dialog-eyebrow">RAHNUMA · GENERAL INFORMATION</p>
        <h2 id="dialog-title">{content.title}</h2>
        <div className="dialog-body">{content.body}</div>
        <div className="dialog-actions">
          {dialog.type !== 'legalAid' && (
            <button className="button button-outline" onClick={onClose}>
              Close
            </button>
          )}
          <button className="button button-primary" onClick={content.onAction}>
            {content.action}
          </button>
        </div>
      </section>
    </div>
  );
}

export default function App() {
  const { languages, error: languageError, retry: retryLanguages } = useLanguages();
  const { categories, error: categoryError, retry: retryCategories } = useLegalCategories();
  const [language, setLanguage] = useState('English');
  const [question, setQuestion] = useState('');
  const [dialog, setDialog] = useState(null);
  const [accessibility, setAccessibility] = useState({
    largeText: false,
    highContrast: false,
    reducedMotion: false,
  });
  const [kioskMode, setKioskMode] = useState(false);
  const [path, setPath] = useState(() => window.location.pathname);
  const [initialQuestion, setInitialQuestion] = useState('');
  const [initialCategorySlug, setInitialCategorySlug] = useState(null);
  const [selectedCategorySlug, setSelectedCategorySlug] = useState(null);
  const [consentAccepted, setConsentAccepted] = useState(false);
  const [chatSession, setChatSession] = useState(0);
  const questionRef = useRef(null);

  useEffect(() => {
    function handlePopState() {
      setPath(window.location.pathname);
    }

    window.addEventListener('popstate', handlePopState);
    return () => window.removeEventListener('popstate', handlePopState);
  }, []);

  useEffect(() => {
    if (!dialog) return undefined;

    function handleKeyDown(event) {
      if (event.key === 'Escape') setDialog(null);
    }

    document.addEventListener('keydown', handleKeyDown);
    return () => document.removeEventListener('keydown', handleKeyDown);
  }, [dialog]);

  function navigate(nextPath) {
    if (window.location.pathname !== nextPath) {
      window.history.pushState({}, '', nextPath);
      setPath(nextPath);
    }
    window.scrollTo({ top: 0, behavior: accessibility.reducedMotion ? 'auto' : 'smooth' });
  }

  function scrollToQuestion() {
    document.getElementById('question')?.scrollIntoView({
      behavior: accessibility.reducedMotion ? 'auto' : 'smooth',
      block: 'center',
    });
    window.requestAnimationFrame(() => questionRef.current?.focus());
  }

  function scrollToAid() {
    document.getElementById('aid')?.scrollIntoView({
      behavior: accessibility.reducedMotion ? 'auto' : 'smooth',
      block: 'center',
    });
  }

  function submitQuestion(value) {
    setQuestion('');
    setInitialQuestion(value);
    setInitialCategorySlug(selectedCategorySlug);
    setSelectedCategorySlug(null);
    navigate('/chat');
  }

  function chooseTopic(value, categorySlug) {
    setQuestion(value);
    setSelectedCategorySlug(categorySlug);
    scrollToQuestion();
  }

  function openLegalAid() {
    setDialog({ type: 'legalAid' });
  }

  const appClasses = [
    'site',
    accessibility.largeText && 'large-text',
    accessibility.highContrast && 'high-contrast',
    accessibility.reducedMotion && 'reduced-motion',
    kioskMode && 'kiosk-mode',
  ]
    .filter(Boolean)
    .join(' ');

  if (path === '/chat' || path === '/kiosk/chat') {
    const isKiosk = path === '/kiosk/chat';
    return (
      <ConsultationPage
        key={chatSession}
        isKiosk={isKiosk}
        initialQuestion={initialQuestion}
        initialCategorySlug={initialCategorySlug}
        languages={languages}
        consentAccepted={consentAccepted}
        onConsentAccept={() => setConsentAccepted(true)}
        onNewConsultation={() => {
          setInitialQuestion('');
          setInitialCategorySlug(null);
          setChatSession((current) => current + 1);
          navigate(isKiosk ? '/kiosk' : '/chat');
        }}
        onHome={() => {
          setInitialQuestion('');
          setInitialCategorySlug(null);
          setKioskMode(false);
          navigate('/');
        }}
        onKiosk={() => navigate('/kiosk')}
      />
    );
  }

  if (path === '/kiosk') {
    return (
      <KioskPage
        onHome={() => {
          setInitialQuestion('');
          setKioskMode(false);
          navigate('/');
        }}
        onStartQuestion={(value) => {
          setInitialQuestion(value);
          setInitialCategorySlug(null);
          setChatSession((current) => current + 1);
          navigate('/kiosk/chat');
        }}
      />
    );
  }

  return (
    <div className={appClasses} id="top">
      <a className="skip-link" href="#main-content">
        Skip to content
      </a>

      <SiteHeader
        language={language}
        languages={languages}
        onLanguageChange={setLanguage}
        accessibility={accessibility}
        onAccessibilityChange={setAccessibility}
        onHelp={() => setDialog({ type: 'help' })}
        onLegalAid={scrollToAid}
        onAsk={scrollToQuestion}
      />

      <main id="main-content">
        {(languageError || categoryError) && (
          <p role="status">
            {categoryError || languageError}
            {categoryError && (
              <button type="button" onClick={retryCategories}>
                Retry categories
              </button>
            )}
            {languageError && (
              <button type="button" onClick={retryLanguages}>
                Retry languages
              </button>
            )}
          </p>
        )}
        <section className="hero">
          <div className="container hero-grid">
            <div className="hero-copy">
              <p className="eyebrow">YOUR LEGAL GUIDE FOR PUNJAB</p>
              <h1>
                Clear legal answers in
                <span>Your Own Language</span>
              </h1>
              <p className="hero-description">
                Ask by typing or speaking in Urdu, Roman Urdu, Punjabi or English. Get general
                information; verify important legal details with an official source.
              </p>
              <button className="button button-primary hero-cta" onClick={scrollToQuestion}>
                <MessageSquareText size={21} aria-hidden="true" />
                Ask a Question
              </button>
              <ul className="trust-points" aria-label="Rahnuma benefits">
                <li>
                  <span aria-hidden="true">✓</span>Clear language
                </li>
                <li>
                  <span aria-hidden="true">✓</span>General information only
                </li>
                <li>
                  <span aria-hidden="true">✓</span>No invented citations
                </li>
              </ul>
            </div>

            <QuestionCard
              language={language}
              value={question}
              onChange={setQuestion}
              onSubmit={submitQuestion}
              textareaRef={questionRef}
            />
          </div>
        </section>

        <CoverageSection onChooseTopic={chooseTopic} categories={categories} />
        <HowItWorksSection />
        <ProofSection answer={sampleAnswer} onLegalAid={openLegalAid} />
        <AboutSection />
        <PrivacyBand />
        <AidSection onLegalAid={openLegalAid} />
        <section className="final-cta">
          <h2>
            Have a legal question? <span>Start now.</span>
          </h2>
          <button className="button button-primary" onClick={scrollToQuestion}>
            Ask a Question
          </button>
        </section>
      </main>

      <Footer
        kioskMode={kioskMode}
        onToggleKiosk={() => {
          setKioskMode(true);
          navigate('/kiosk');
        }}
        onHelp={() => setDialog({ type: 'help' })}
        onLegalAid={openLegalAid}
      />

      <Dialog
        dialog={dialog}
        onClose={() => setDialog(null)}
        onAsk={() => {
          setDialog(null);
          scrollToQuestion();
        }}
        onLegalAid={() => {
          setDialog(null);
          scrollToAid();
        }}
      />
    </div>
  );
}
