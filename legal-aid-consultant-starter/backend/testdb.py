
import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# Load DATABASE_URL from .env.example in the backend folder
env_path = Path(__file__).parent / ".env.example"
load_dotenv(dotenv_path=env_path)

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError(
        "DATABASE_URL not found. Check that backend/.env.example "
        "contains DATABASE_URL=..."
    )

engine = create_engine(DATABASE_URL)

try:
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT current_database(), current_user")
        )
        database, user = result.fetchone()

        print("Database connection successful!")
        print(f"Database: {database}")
        print(f"Connected as: {user}")

except Exception as error:
    print("Database connection failed.")
    print(f"Error: {error}")

finally:
    engine.dispose()
