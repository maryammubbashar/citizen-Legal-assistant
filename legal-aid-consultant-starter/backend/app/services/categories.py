from app.models import LegalCategory
from app.schemas.categories import LegalCategoryOut
from app.schemas.languages import LanguageCode


def resolve_category_label(labels: dict[str, str], language: LanguageCode) -> str:
    return labels.get(language) or labels["en"]


def serialize_category(
    category: LegalCategory,
    language: LanguageCode,
) -> LegalCategoryOut:
    return LegalCategoryOut(
        slug=category.slug,
        labels=category.labels,
        label=resolve_category_label(category.labels, language),
        sort_order=category.sort_order,
        is_active=category.is_active,
    )
