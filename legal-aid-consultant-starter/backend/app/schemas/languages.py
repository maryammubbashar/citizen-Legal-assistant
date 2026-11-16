from typing import Literal

from pydantic import BaseModel

LanguageCode = Literal["en", "ur", "ur-Latn", "pa"]


class LanguageOut(BaseModel):
    code: str
    name: str


LANGUAGES = [
    LanguageOut(code="en", name="English"),
    LanguageOut(code="ur", name="اردو"),
    LanguageOut(code="ur-Latn", name="Roman Urdu"),
    LanguageOut(code="pa", name="پنجابی"),
]
