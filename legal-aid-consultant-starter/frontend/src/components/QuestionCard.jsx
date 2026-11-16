import { useRef, useState } from 'react';
import { Mic, Send, ShieldCheck } from 'lucide-react';

const suggestedQuestions = [
  'Malik ghar khali karwa raha hai...',
  'تنخواہ نہیں مل رہی',
  'How do I file for khula?',
];

export default function QuestionCard({ language, value, onChange, onSubmit, textareaRef }) {
  const [voiceMessage, setVoiceMessage] = useState('');
  const [listening, setListening] = useState(false);
  const recognitionRef = useRef(null);

  function handleSubmit(event) {
    event.preventDefault();
    const text = value.trim();
    if (text) onSubmit(text);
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
    recognition.lang = language === 'اردو' || language === 'Roman' ? 'ur-PK' : 'en-PK';
    recognition.interimResults = false;
    recognition.onstart = () => {
      setListening(true);
      setVoiceMessage('Listening…');
    };
    recognition.onresult = (event) => {
      const transcript = event.results[0]?.[0]?.transcript;
      if (transcript) {
        onChange([value.trim(), transcript].filter(Boolean).join(' '));
        setVoiceMessage('Voice input added to your question.');
      }
    };
    recognition.onerror = (event) => {
      setVoiceMessage(
        event.error === 'not-allowed'
          ? 'Microphone permission was denied. Allow microphone access or type your question.'
          : `Voice input could not start (${event.error}). Please type your question.`,
      );
      setListening(false);
    };
    recognition.onend = () => setListening(false);
    recognitionRef.current = recognition;
    recognition.start();
  }

  return (
    <div className="ask-wrap" id="question">
      <section className="question-card" aria-labelledby="question-title">
        <h2 id="question-title">Ask your legal question</h2>
        <p className="question-subtitle">Urdu, Roman Urdu or English. Type or speak.</p>

        <form className="question-form" onSubmit={handleSubmit}>
          <label className="visually-hidden" htmlFor="legal-question">
            Type your legal question
          </label>
          <textarea
            ref={textareaRef}
            id="legal-question"
            value={value}
            onChange={(event) => onChange(event.target.value)}
            placeholder="Malik ghar khali karwa raha hai..."
            lang={language === 'اردو' ? 'ur' : language === 'Roman' ? 'ur-Latn' : 'en'}
            dir={language === 'اردو' ? 'rtl' : 'ltr'}
            rows={4}
            maxLength={2000}
          />

          <div className="question-toolbar">
            <span className="language-auto">Language: Auto</span>
            <div className="question-actions">
              <button
                type="button"
                className={`voice-button${listening ? ' is-listening' : ''}`}
                onClick={handleVoiceInput}
                aria-label={listening ? 'Stop voice input' : 'Start voice input'}
                aria-pressed={listening}
                title={listening ? 'Stop voice input' : 'Speak your question'}
              >
                <Mic size={21} />
              </button>
              <button
                type="submit"
                className="send-question"
                disabled={!value.trim()}
                aria-label="Send question"
              >
                <Send size={21} />
              </button>
            </div>
          </div>
        </form>

        <div className="suggested-questions" aria-label="Example questions">
          {suggestedQuestions.map((item, index) => (
            <button
              key={item}
              type="button"
              lang={index === 1 ? 'ur' : index === 0 ? 'ur-Latn' : 'en'}
              dir={index === 1 ? 'rtl' : 'ltr'}
              className="suggestion-chip"
              onClick={() => {
                onChange(item);
                textareaRef.current?.focus();
              }}
            >
              {item}
            </button>
          ))}
        </div>

        <p className="privacy-reminder">
          <ShieldCheck size={19} />
          <span>Please don&apos;t share your CNIC number.</span>
        </p>
        <p className="voice-status" role="status" aria-live="polite">
          {voiceMessage}
        </p>
      </section>
    </div>
  );
}
