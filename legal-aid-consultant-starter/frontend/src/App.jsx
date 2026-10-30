import { useState } from "react";
import Sidebar from "./components/Sidebar";
import Topbar from "./components/Topbar";
import WelcomeScreen from "./components/WelcomeScreen";
import ChatView from "./components/ChatView";
import Composer from "./components/Composer";
import "./styles.css";

export default function App() {
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [language, setLanguage] = useState("English");
  const [activeChat, setActiveChat] = useState("");
  const [messages, setMessages] = useState([]);
  const [conversations, setConversations] = useState([]);

  function startNewChat() {
    setActiveChat("");
    setMessages([]);
  }

  function endGuestSession() {
    startNewChat();
    setConversations([]);
  }

  function sendMessage(text) {
    const value = text.trim();
    if (!value) return;

    setMessages((previous) => [
      ...previous,
      { role: "user", text: value },
    ]);

    setActiveChat(value);

    setConversations((previous) => [
      { day: "Today", title: value },
      ...previous.filter((chat) => chat.title !== value),
    ]);
  }

  function selectConversation(title) {
    setActiveChat(title);
    setMessages([{ role: "user", text: title }]);
  }

  return (
    <div className="app-shell">
      <Sidebar
        open={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
        conversations={conversations}
        activeChat={activeChat}
        onNewChat={startNewChat}
        onSelectChat={selectConversation}
        onLogout={endGuestSession}
      />

      <main className="main-panel">
        <Topbar
          sidebarOpen={sidebarOpen}
          onOpenSidebar={() => setSidebarOpen(true)}
          activeChat={activeChat}
        />

        <div className="workspace">
          {messages.length === 0 ? (
            <WelcomeScreen onChooseCategory={sendMessage} />
          ) : (
            <ChatView messages={messages} />
          )}

          <Composer
            language={language}
            onLanguageChange={setLanguage}
            onSend={sendMessage}
          />
        </div>
      </main>
    </div>
  );
}