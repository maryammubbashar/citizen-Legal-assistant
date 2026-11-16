import { Check, X } from 'lucide-react';
import { languages } from '../data/languages';

export default function SettingsPopover({
  open,
  language,
  onLanguageChange,
  onClose,
  languages: languageOptions = languages,
}) {
  if (!open) return null;

  return (
    <div className="settings-popover">
      <button className="settings-close" aria-label="Close settings" onClick={onClose}>
        <X size={16} />
      </button>

      <strong>Preferences</strong>
      <p>Choose your preferred conversation language.</p>

      {languageOptions.map((item) => (
        <button
          className="setting-option"
          key={item}
          onClick={() => {
            onLanguageChange(item);
            onClose();
          }}
        >
          {item}
          {language === item && <Check size={15} />}
        </button>
      ))}
    </div>
  );
}
