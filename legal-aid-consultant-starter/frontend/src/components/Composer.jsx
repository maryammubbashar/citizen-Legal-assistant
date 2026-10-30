import { useState } from "react";
import { Globe, Mic, Send } from "lucide-react";
import { languages } from "../data/languages";

export default function Composer({ language, onLanguageChange, onSend }) {
  const [message, setMessage] = useState("");

  function handleSubmit(event) {
    event.preventDefault();

    const value = message.trim();
    if (!value) return;

    onSend(value);
    setMessage("");
  }

  return (
    <div className="composer-area">
      <form className="composer" onSubmit={handleSubmit}>
        <textarea
          id="legal-question"
          value={message}
          onChange={(event) => setMessage(event.target.value)}
          onKeyDown={(event) => {
            if (
              event.key === "Enter" &&
              !event.shiftKey &&
              !event.nativeEvent.isComposing
            ) {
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
                <option key={item} value={item}>{item}</option>
              ))}
            </select>
          </label>

          <div className="composer-actions">
            <button
              type="button"
              className="action-button microphone"
              aria-label="Voice input"
              title="Voice input will be connected later"
              onClick={() => window.alert("Voice input will be implemented in a later step.")}
            >
              <Mic size={20} />
            </button>

            <button
              type="submit"
              className="action-button send-button"
              aria-label="Send message"
              disabled={!message.trim()}
            >
              <Send size={20} />
            </button>
          </div>
        </div>
      </form>

      <p className="disclaimer">
        Rehnuma provides general legal information, not legal advice or
        representation. Verify applicable law and consult a qualified lawyer
        for advice about your circumstances.
      </p>
    </div>
  );
}