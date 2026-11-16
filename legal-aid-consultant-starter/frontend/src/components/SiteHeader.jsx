import { useState } from 'react';
import { Accessibility, Menu, MessageSquareText, Scale, Settings, X } from 'lucide-react';
import { languages as fallbackLanguages } from '../data/languages';

function Brand({ compact = false }) {
  return (
    <a className={`brand${compact ? ' brand-compact' : ''}`} href="#top" aria-label="Rahnuma home">
      <span className="brand-mark" aria-hidden="true">
        <Scale size={23} strokeWidth={2.2} />
      </span>
      <span className="brand-name">
        <strong>Rahnuma</strong>
        <span lang="ur" dir="rtl">
          رہنما
        </span>
      </span>
    </a>
  );
}

export default function SiteHeader({
  language,
  onLanguageChange,
  accessibility,
  onAccessibilityChange,
  onHelp,
  onLegalAid,
  onAsk,
  languages = fallbackLanguages.map((name) => ({
    code: name === 'English' ? 'en' : name === 'اردو' ? 'ur' : name === 'Roman' ? 'ur-Latn' : 'pa',
    name,
  })),
}) {
  const [accessibilityOpen, setAccessibilityOpen] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  function setPreference(name, value) {
    onAccessibilityChange((current) => ({ ...current, [name]: value }));
  }

  function closeMenu() {
    setMobileMenuOpen(false);
  }

  return (
    <header className="site-header">
      <div className="container header-inner">
        <Brand />

        <button
          className="mobile-menu-toggle"
          type="button"
          aria-label={mobileMenuOpen ? 'Close navigation menu' : 'Open navigation menu'}
          aria-expanded={mobileMenuOpen}
          onClick={() => setMobileMenuOpen((open) => !open)}
        >
          {mobileMenuOpen ? <X size={21} /> : <Menu size={21} />}
        </button>

        <nav className={`main-nav${mobileMenuOpen ? ' is-open' : ''}`} aria-label="Main navigation">
          <a href="#how" onClick={closeMenu}>
            How it Works
          </a>
          <a href="#about" onClick={closeMenu}>
            About
          </a>
          <button
            type="button"
            className="nav-link"
            onClick={() => {
              closeMenu();
              onHelp();
            }}
          >
            Help
          </button>
        </nav>

        <div className={`header-actions${mobileMenuOpen ? ' is-open' : ''}`}>
          <div className="language-switch" role="group" aria-label="Choose language">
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

          <div className="accessibility-wrap">
            <button
              type="button"
              className="header-action"
              aria-expanded={accessibilityOpen}
              aria-controls="accessibility-panel"
              onClick={() => setAccessibilityOpen((open) => !open)}
            >
              <Settings size={22} />
              <span>Accessibility</span>
            </button>
            {accessibilityOpen && (
              <section
                className="accessibility-panel"
                id="accessibility-panel"
                aria-label="Accessibility settings"
              >
                <div className="panel-heading">
                  <Accessibility size={19} />
                  <strong>Accessibility</strong>
                  <button
                    type="button"
                    className="panel-close"
                    aria-label="Close accessibility settings"
                    onClick={() => setAccessibilityOpen(false)}
                  >
                    <X size={16} />
                  </button>
                </div>
                <label>
                  <input
                    type="checkbox"
                    checked={accessibility.largeText}
                    onChange={(event) => setPreference('largeText', event.target.checked)}
                  />
                  Larger text
                </label>
                <label>
                  <input
                    type="checkbox"
                    checked={accessibility.highContrast}
                    onChange={(event) => setPreference('highContrast', event.target.checked)}
                  />
                  Higher contrast
                </label>
                <label>
                  <input
                    type="checkbox"
                    checked={accessibility.reducedMotion}
                    onChange={(event) => setPreference('reducedMotion', event.target.checked)}
                  />
                  Reduce motion
                </label>
              </section>
            )}
          </div>

          <button
            type="button"
            className="header-action legal-aid-action"
            onClick={() => {
              closeMenu();
              onLegalAid();
            }}
          >
            <Scale size={22} />
            <span>Legal Aid</span>
          </button>
          <button
            type="button"
            className="button button-outline header-ask"
            onClick={() => {
              closeMenu();
              onAsk();
            }}
          >
            <MessageSquareText className="mobile-ask-icon" size={18} />
            Ask a Question
          </button>
        </div>
      </div>
    </header>
  );
}
