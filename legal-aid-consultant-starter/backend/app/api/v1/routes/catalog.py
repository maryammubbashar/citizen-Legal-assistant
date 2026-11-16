from fastapi import APIRouter

from app.api.deps import PublicDatabaseSession
from app.db.repositories import CategoryRepository
from app.schemas.categories import LegalCategoryOut
from app.schemas.languages import LANGUAGES, LanguageOut

router = APIRouter()


@router.get("/languages", response_model=list[LanguageOut])
async def list_languages() -> list[LanguageOut]:
    return LANGUAGES


@router.get("/legal-categories", response_model=list[LegalCategoryOut])
async def list_legal_categories(
    session: PublicDatabaseSession,
) -> list[LegalCategoryOut]:
    return await CategoryRepository.list_active(session)
