from supabase import AsyncClient, create_async_client

from app.core.config import Settings


async def create_supabase_client(settings: Settings) -> AsyncClient:
    if settings.supabase_url is None or settings.supabase_anon_key is None:
        raise RuntimeError("SUPABASE_URL and SUPABASE_ANON_KEY are required.")

    return await create_async_client(
        str(settings.supabase_url),
        settings.supabase_anon_key.get_secret_value(),
    )


def close_supabase_client(client: AsyncClient) -> None:
    client.auth.close()
    client.realtime.close()
