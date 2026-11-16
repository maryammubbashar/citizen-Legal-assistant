import { Scale } from 'lucide-react';

export default function ChatView({ messages, loading = false, error = '', onRetry }) {
  return (
    <section className="chat-view">
      <div className="chat-heading">
        <div className="chat-assistant-avatar">
          <Scale size={21} />
        </div>
        <div>
          <strong>Rehnuma legal assistant</strong>
          <p>Legal information for Pakistan</p>
        </div>
      </div>

      {messages.map((item, index) => (
        <div
          className={`message-row ${item.role === 'assistant' ? 'assistant-row' : ''}`}
          key={`${item.role}-${index}`}
        >
          <div className={item.role === 'assistant' ? 'assistant-message' : 'user-message'}>
            {item.content ?? item.text}
          </div>
        </div>
      ))}

      {loading && <p role="status">Rahnuma is preparing a response…</p>}
      {error && (
        <div role="alert">
          <p>{error}</p>
          {onRetry && (
            <button type="button" onClick={onRetry}>
              Retry
            </button>
          )}
        </div>
      )}
    </section>
  );
}
