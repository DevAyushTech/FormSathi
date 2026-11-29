from functools import lru_cache

from supabase import Client, create_client

from app.config import settings


@lru_cache(maxsize=1)
def get_supabase_client() -> Client:
    """
    Create and cache the Supabase client.

    Uses the Supabase publishable/anon key.
    Does not use the service-role key.
    """

    if not settings.supabase_url:
        raise RuntimeError("SUPABASE_URL is not configured")

    if not settings.supabase_anon_key:
        raise RuntimeError("SUPABASE_ANON_KEY is not configured")

    return create_client(
        settings.supabase_url,
        settings.supabase_anon_key,
    )


def get_supabase_storage():
    """Return the configured Supabase Storage client."""

    client = get_supabase_client()

    return client.storage.from_(settings.supabase_bucket_name)