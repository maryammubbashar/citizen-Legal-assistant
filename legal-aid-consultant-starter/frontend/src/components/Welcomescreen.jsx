import { BriefcaseBusiness, ChevronRight, House, Scale } from 'lucide-react';
import { legalCategories as fallbackCategories } from '../data/Legalcategories';

const icons = {
  'Tenant & Property Law': House,
  'Family Law': Scale,
  'Employer & Labour Law': BriefcaseBusiness,
};

export default function WelcomeScreen({ onChooseCategory, categories = fallbackCategories }) {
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

      <div className="category-grid">
        {categories.map((category) => {
          const Icon = icons[category.title];

          return (
            <button
              className="category-card"
              key={category.title}
              onClick={() => onChooseCategory(category.prompt)}
            >
              <span className={`category-icon ${category.color}`}>
                <Icon size={21} strokeWidth={1.7} />
              </span>

              <span className="category-copy">
                <strong>{category.title}</strong>
                <span>{category.description}</span>
              </span>

              <ChevronRight className="category-arrow" size={17} />
            </button>
          );
        })}
      </div>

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
