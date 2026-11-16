import { Scale } from 'lucide-react';

export default function WelcomeScreen() {
  return (
    <section className="welcome">
      <div className="welcome-emblem">
        <Scale size={25} />
      </div>

      <p className="eyebrow">LEGAL INFORMATION FOR EVERYONE</p>
      <h1>How can we guide you today?</h1>
      <p className="welcome-subtitle">
        Ask a question about Pakistani law in English, Urdu, or Punjabi. We’ll help you understand
        the next steps.
      </p>

      <div className="guidance-note">
        <Scale size={15} />
        <span>
          General legal information only. The applicable law may depend on your province and
          circumstances.
        </span>
      </div>
    </section>
  );
}
