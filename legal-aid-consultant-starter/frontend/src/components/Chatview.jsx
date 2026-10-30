import { Scale } from "lucide-react";

export default function ChatView({ messages }) {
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
          className={`message-row ${item.role === "assistant" ? "assistant-row" : ""}`}
          key={`${item.role}-${index}`}
        >
          <div className={item.role === "assistant" ? "assistant-message" : "user-message"}>
            {item.text}
          </div>
        </div>
      ))}

      <div className="demo-notice">
        <strong>Assistant responses are not connected yet.</strong>
        <p>
          The next development step is to connect this chat to the FastAPI
          backend, where legal retrieval, clarifying questions, citations,
          verification, and the required disclaimer will be implemented.
        </p>
      </div>
    </section>
  );
}