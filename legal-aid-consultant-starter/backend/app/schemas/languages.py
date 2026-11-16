from pydantic import BaseModel


class LanguageOut(BaseModel):
    code: str
    name: str


LANGUAGES = [
    LanguageOut(code="en", name="English"),
    LanguageOut(code="ur", name="اردو"),
    LanguageOut(code="ur-Latn", name="Roman Urdu"),
    LanguageOut(code="pa", name="پنجابی"),
]
