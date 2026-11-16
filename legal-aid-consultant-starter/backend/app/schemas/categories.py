from pydantic import BaseModel, ConfigDict


class LegalCategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    slug: str
    labels: dict[str, str]
    label: str
    sort_order: int
    is_active: bool
