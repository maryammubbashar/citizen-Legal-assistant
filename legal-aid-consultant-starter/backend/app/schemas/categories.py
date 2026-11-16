from datetime import datetime

from pydantic import BaseModel, ConfigDict


class LegalCategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    slug: str
    title: str
    description: str
    color: str
    prompt: str
    sort_order: int
    updated_at: datetime
