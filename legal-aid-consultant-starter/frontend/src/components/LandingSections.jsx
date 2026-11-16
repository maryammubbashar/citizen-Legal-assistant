import { useState } from 'react';
import {
  BookOpen,
  BriefcaseBusiness,
  Check,
  Copy,
  HandHeart,
  House,
  MessageCircleQuestion,
  Mic,
  Scale,
  ShieldCheck,
  UsersRound,
  Volume2,
} from 'lucide-react';

const coverage = [
  {
    title: 'Tenant & Property',
    description: 'Rent, eviction and property questions.',
    icon: House,
    topics: ['Landlord asking me to leave', 'Rent increase rules'],
  },
  {
    title: 'Family',
    description: 'Marriage, khula, custody and maintenance.',
    icon: UsersRound,
    topics: ['Khula and divorce', 'Child custody'],
  },
  {
    title: 'Employer & Labour',
    description: 'Wages, termination and working conditions.',
    icon: BriefcaseBusiness,
    topics: ['Unpaid wages', 'Minimum wage'],
  },
];

const steps = [
  { title: 'Ask by voice or text', icon: Mic },
  { title: 'Share helpful details', icon: MessageCircleQuestion },
  { title: 'Get general information', icon: BookOpen },
  { title: 'Verify important details', icon: Check },
];

const benefits = [
  { title: 'Clear about limitations', icon: Scale },
  { title: 'Your language, your voice', icon: Mic },
  { title: 'Private and simple', icon: ShieldCheck },
];

export function CoverageSection({ onChooseTopic, categories = [] }) {
  const topicMap = new Map([
    ['tenant-property', coverage[0]],
    ['family', coverage[1]],
    ['employer-labour', coverage[2]],
  ]);

  return (
    <section className="content-section covers" aria-labelledby="covers-title">
      <div className="container">
        <div className="section-heading">
          <h2 id="covers-title">
            What Rahnuma <span>Covers</span>
          </h2>
          <p>Choose a topic to receive general information about Punjab and Federal law.</p>
        </div>
        <div className="coverage-grid">
          {categories.map((category) => {
            const fallback = topicMap.get(category.slug) || {};
            const Icon = fallback.icon || House;
            return (
              <article className="coverage-card" key={category.slug || category.title}>
                <div className="card-icon">
                  <Icon size={21} strokeWidth={1.7} />
                </div>
                <h3>{category.title}</h3>
                <p>{category.description}</p>
                <div className="topic-list">
                  {(fallback.topics || []).map((topic) => (
                    <button
                      type="button"
                      className="topic-chip"
                      key={topic}
                      onClick={() => onChooseTopic(topic, category.slug)}
                    >
                      {topic}
                    </button>
                  ))}
                </div>
              </article>
            );
          })}
        </div>
      </div>
    </section>
  );
}

export function HowItWorksSection() {
  return (
    <section className="content-section how" id="how" aria-labelledby="how-title">
      <div className="container">
        <div className="section-heading">
          <h2 id="how-title">
            Four simple steps to <span>Your Answer</span>
          </h2>
        </div>
        <ol className="steps-grid">
          {steps.map(({ title, icon: Icon }, index) => (
            <li className="step-card" key={title}>
              <span className="step-icon">
                <Icon size={20} strokeWidth={1.8} />
              </span>
              <span className="step-number">{index + 1}</span>
              <h3>{title}</h3>
              <p>
                {index === 3
                  ? 'Check important details with an official source or qualified professional.'
                  : 'Simple guidance, one step at a time.'}
              </p>
            </li>
          ))}
        </ol>
      </div>
    </section>
  );
}

export function ProofSection({ answer, onLegalAid }) {
  const [feedback, setFeedback] = useState('');

  async function copyAnswer() {
    try {
      await navigator.clipboard.writeText(answer);
      setFeedback('Guidance note copied.');
    } catch {
      setFeedback('Could not copy automatically. Please select and copy the answer text.');
    }
  }

  function listenToAnswer() {
    if (!('speechSynthesis' in window)) {
      setFeedback('Read-aloud is not supported in this browser.');
      return;
    }

    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(answer);
    utterance.lang = 'en-PK';
    utterance.onend = () => setFeedback('');
    utterance.onerror = () => setFeedback('The guidance note could not be read aloud.');
    window.speechSynthesis.speak(utterance);
    setFeedback('Reading the guidance note aloud.');
  }

  return (
    <section className="content-section proof" aria-labelledby="proof-title">
      <div className="container proof-grid">
        <div className="proof-copy">
          <h2 id="proof-title">
            Answers that show their <span>proof</span>
          </h2>
          <ul>
            <li>
              <Check size={17} />
              Only uses real law text
            </li>
            <li>
              <Check size={17} />
              Checks every answer
            </li>
            <li>
              <Check size={17} />
              Never guesses
            </li>
          </ul>
        </div>
        <article className="answer-card" aria-label="Legal guidance limitations">
          <p className="answer-verified">
            <ShieldCheck size={14} />
            No verified legal sources connected
          </p>
          <h3>Clear about what is not verified</h3>
          <p>{answer}</p>
          <p className="source-disclaimer">
            Verified citations will appear only when official legal text is connected.
          </p>
          <div className="answer-actions">
            <button type="button" onClick={listenToAnswer}>
              <Volume2 size={16} />
              Listen
            </button>
            <button type="button" onClick={copyAnswer}>
              <Copy size={15} />
              Copy
            </button>
          </div>
          <div className="answer-disclaimer">
            <span>This is general guidance, not legal advice.</span>
            <button type="button" className="answer-aid-link" onClick={onLegalAid}>
              Find legal aid
            </button>
          </div>
          <p className="answer-feedback" role="status" aria-live="polite">
            {feedback}
          </p>
        </article>
      </div>
    </section>
  );
}

export function AboutSection() {
  return (
    <section className="content-section about" id="about" aria-labelledby="about-title">
      <div className="container">
        <div className="section-heading">
          <h2 id="about-title">
            Built for ordinary <span>People</span>
          </h2>
          <p>
            Rahnuma is designed to explain general legal information in everyday language. Verified
            legal-source retrieval is not connected yet.
          </p>
        </div>
        <div className="benefit-grid">
          {benefits.map(({ title, icon: Icon }) => (
            <article className="benefit-card" key={title}>
              <Icon size={20} strokeWidth={1.8} />
              <h3>{title}</h3>
              <p>Clear, calm guidance without difficult legal words.</p>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}

export function PrivacyBand() {
  return (
    <aside className="privacy-band" id="privacy">
      <div className="container">
        <p>
          <ShieldCheck size={18} />
          Your privacy matters. Please don&apos;t share your CNIC number. Rahnuma gives general
          guidance, not legal advice.
        </p>
      </div>
    </aside>
  );
}

export function AidSection({ onLegalAid }) {
  return (
    <section className="content-section aid-section" id="aid" aria-labelledby="aid-title">
      <div className="container">
        <div className="section-heading">
          <h2 id="aid-title">
            Need help from a <span>Person?</span>
          </h2>
          <p>Browse general legal-aid directories and national helplines.</p>
          <button className="button button-primary" onClick={onLegalAid}>
            <HandHeart size={18} />
            Find legal aid
          </button>
        </div>
      </div>
    </section>
  );
}

export function Footer({ kioskMode, onToggleKiosk, onHelp, onLegalAid }) {
  return (
    <footer className="site-footer">
      <div className="container footer-grid">
        <div className="footer-brand">
          <a className="brand" href="#top" aria-label="Rahnuma home">
            <span className="brand-mark" aria-hidden="true">
              <Scale size={20} />
            </span>
            <span className="brand-name">
              <strong>Rahnuma</strong>
              <span lang="ur" dir="rtl">
                رہنما
              </span>
            </span>
          </a>
          <p>Simple legal guidance in the language you use every day.</p>
        </div>
        <div className="footer-column">
          <h2>Menu</h2>
          <a href="#how">How it Works</a>
          <a href="#about">About</a>
        </div>
        <div className="footer-column">
          <h2>Help</h2>
          <button type="button" onClick={onLegalAid}>
            Find legal aid
          </button>
          <button type="button" onClick={onHelp}>
            Privacy &amp; safety
          </button>
        </div>
        <div className="footer-column">
          <h2>Access</h2>
          <button type="button" aria-pressed={kioskMode} onClick={onToggleKiosk}>
            {kioskMode ? 'Exit kiosk mode' : 'Kiosk mode'}
          </button>
          <span>Punjab &amp; Federal law</span>
        </div>
      </div>
    </footer>
  );
}
