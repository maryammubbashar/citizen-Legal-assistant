import { useRef, useState } from 'react';
import { Globe, Mic, Send } from 'lucide-react';
import { languages } from '../data/languages';

export default function Composer({ language, onLanguageChange, onSend, disabled = false }) {
  const [message, setMessage] = useState('');
  const [listening, setListening] = useState(false);
  const [voiceMessage, setVoiceMessage] = useState('');
  const recognitionRef = useRef(null);

  function handleSubmit(event) {
    event.preventDefault();

    const value = message.trim();
    if (!value || disabled) return;

    onSend(value);
    setMessage('');
  }

  function startVoiceInput() {
    if (listening) {
      recognitionRef.current?.stop();
      return;
    }

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      setVoiceMessage('Voice input is not supported in this browser.');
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
        setMessage((current) => [current.trim(), transcript].filter(Boolean).join(' '));
        setVoiceMessage('Voice input added to your question.');
      }
    };
    recognition.onerror = (event) => {
      setListening(false);
      setVoiceMessage(
        event.error === 'not-allowed'
          ? 'Microphone permission was denied. Type your question instead.'
          : `Voice input could not start (${event.error}).`,
      );
    };
    recognition.onend = () => setListening(false);
    recognitionRef.current = recognition;
    try {
      recognition.start();
    } catch (error) {
      setVoiceMessage('Voice input could not start. Type your question instead.');
      console.error('Could not start voice recognition.', error);
    }
  }

  return (
    <div className="composer-area">
      <form className="composer" onSubmit={handleSubmit}>
        <textarea
          id="legal-question"
          value={message}
          onChange={(event) => setMessage(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === 'Enter' && !event.shiftKey && !event.nativeEvent.isComposing) {
              event.preventDefault();
              handleSubmit(event);
            }
          }}
          placeholder="Describe your legal question..."
          rows={2}
          aria-label="Describe your legal question"
        />

        <div className="composer-toolbar">
          <label className="composer-language">
            <Globe size={16} />
            <select
              aria-label="Message language"
              value={language}
              onChange={(event) => onLanguageChange(event.target.value)}
            >
              {languages.map((item) => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>
          </label>

          <div className="composer-actions">
            <button
              type="button"
              className="action-button microphone"
              aria-label="Voice input"
              title={listening ? 'Stop voice input' : 'Speak your question'}
              onClick={startVoiceInput}
              disabled={disabled}
            >
              <Mic size={20} />
            </button>

            <button
              type="submit"
              className="action-button send-button"
              aria-label="Send message"
              disabled={!message.trim() || disabled}
            >
              <Send size={20} />
            </button>
          </div>
        </div>
      </form>

      {voiceMessage && <p role="status">{voiceMessage}</p>}
      <p className="disclaimer">
        Rehnuma provides general legal information, not legal advice or representation. Verify
        applicable law and consult a qualified lawyer for advice about your circumstances.
      </p>
    </div>
  );
}
