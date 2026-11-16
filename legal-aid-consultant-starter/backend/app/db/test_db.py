import asyncio

from app.db.diagnostics import check_database

if __name__ == "__main__":
    asyncio.run(check_database())
    print("Database connection check passed.")
