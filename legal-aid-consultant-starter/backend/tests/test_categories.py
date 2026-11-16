from types import SimpleNamespace

from app.services.categories import serialize_category


def test_category_label_uses_requested_language():
    category = SimpleNamespace(
        slug="family",
        labels={"en": "Family Law", "ur": "خاندانی قانون"},
        sort_order=1,
        is_active=True,
    )

    response = serialize_category(category, "ur")

    assert response.label == "خاندانی قانون"
    assert response.labels == category.labels


def test_category_label_falls_back_to_english():
    category = SimpleNamespace(
        slug="family",
        labels={"en": "Family Law"},
        sort_order=1,
        is_active=True,
    )

    response = serialize_category(category, "pa")

    assert response.label == "Family Law"
