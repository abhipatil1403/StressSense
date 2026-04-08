from supabase import create_client, Client
from config import config

def get_supabase() -> Client:
    """Returns a Supabase client instance."""
    if not config.SUPABASE_URL or not config.SUPABASE_KEY:
        raise ValueError("Supabase credentials missing. Check your .env file.")
    return create_client(config.SUPABASE_URL, config.SUPABASE_KEY)

# Singleton instance for simple usage
try:
    supabase_client = get_supabase()
except Exception as e:
    print(f"Database initialization error: {e}")
    supabase_client = None
