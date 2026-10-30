import { useState } from "react";
import {
  FileText,
  MessageSquare,
  PanelLeftClose,
  Plus,
  ChevronRight,
  LogOut,
} from "lucide-react";

export default function Sidebar({
  open,
  onClose,
  conversations,
  activeChat,
  onNewChat,
  onSelectChat,
  onLogout,
}) {
  const [profileMenuOpen, setProfileMenuOpen] = useState(false);

  if (!open) return null;

  return (
    <aside className="sidebar">
      <div className="brand-header">
        <div className="brand-icon">
          <MessageSquare size={23} color="white" />
        </div>

        <div className="brand-copy">
          <strong>Rehnuma</strong>
          <span>Pakistan Legal Assistant</span>
        </div>

        <button
          className="icon-button sidebar-toggle"
          aria-label="Close sidebar"
          onClick={onClose}
        >
          <PanelLeftClose size={19} />
        </button>
      </div>

      <div className="sidebar-main">
        <button className="new-chat" onClick={onNewChat}>
          <span className="plus-box"><Plus size={20} /></span>
          New conversation
        </button>

        <p className="section-label">YOUR CONVERSATIONS</p>

        <div className="conversation-list">
          {conversations.map((chat, index) => (
            <section className="conversation-group" key={`${chat.title}-${index}`}>
              <p className="day-label">{chat.day}</p>
              <button
                className={`conversation-item ${
                  activeChat === chat.title ? "selected" : ""
                }`}
                onClick={() => onSelectChat(chat.title)}
                title={chat.title}
              >
                <FileText size={17} />
                <span>{chat.title}</span>
              </button>
            </section>
          ))}
        </div>
      </div>

      <div className="profile-area">
        {profileMenuOpen && (
          <div className="profile-menu" id="profile-menu">
            <p>
              You’re using a guest session. Sign up or log in to save your
              conversations.
            </p>
            <button
              className="profile-menu-signup"
              onClick={() => window.alert("Log in and sign up will be available when account functionality is added.")}
            >
              Log in / Sign up
            </button>
            <button
              className="profile-menu-logout"
              onClick={() => {
                setProfileMenuOpen(false);
                onLogout();
              }}
            >
              <LogOut size={16} />
              Log out
            </button>
          </div>
        )}

        <button
          className="profile"
          aria-expanded={profileMenuOpen}
          aria-controls="profile-menu"
          onClick={() => setProfileMenuOpen((open) => !open)}
        >
          <div className="avatar">R</div>
          <div className="profile-copy">
            <strong>Guest user</strong>
            <span>Guest session</span>
          </div>
          <ChevronRight
            className={profileMenuOpen ? "profile-chevron is-open" : "profile-chevron"}
            size={19}
          />
        </button>
      </div>
    </aside>
  );
}