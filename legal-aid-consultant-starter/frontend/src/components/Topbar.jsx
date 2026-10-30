import { Menu } from "lucide-react";

export default function Topbar({
  sidebarOpen,
  onOpenSidebar,
  activeChat,
}) {
  return (
    <header className="topbar">
      <div className="topbar-left">
        {!sidebarOpen && (
          <button
            className="icon-button"
            onClick={onOpenSidebar}
            aria-label="Open sidebar"
          >
            <Menu size={20} />
          </button>
        )}

        <div>
          <div className="assistant-status">
            <span className="status-dot" />
            Rehnuma legal assistant
          </div>
          <strong className="topbar-title">
            {activeChat || "New conversation"}
          </strong>
        </div>
      </div>

    </header>
  );
}