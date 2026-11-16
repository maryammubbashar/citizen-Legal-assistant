from fastapi import APIRouter

from app.api.deps import PublicDatabaseSession
from app.db.repositories import CategoryRepository
from app.schemas.categories import LegalCategoryOut
from app.schemas.languages import LANGUAGES, LanguageCode, LanguageOut
from app.services.categories import serialize_category

router = APIRouter()


@router.get("/languages", response_model=list[LanguageOut])
async def list_languages() -> list[LanguageOut]:
    return LANGUAGES


@router.get("/legal-categories", response_model=list[LegalCategoryOut])
async def list_legal_categories(
    session: PublicDatabaseSession,
    language: LanguageCode = "en",
) -> list[LegalCategoryOut]:
    categories = await CategoryRepository.list_active(session)
    return [serialize_category(category, language) for category in categories]
