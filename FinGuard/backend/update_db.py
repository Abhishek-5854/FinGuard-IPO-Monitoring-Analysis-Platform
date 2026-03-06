#!/usr/bin/env python3
"""
Update database schema with new IPO fields
"""
import asyncio
from app.core.database import init_db

async def main():
    print("Updating database schema...")
    await init_db()
    print("Database updated successfully!")

if __name__ == "__main__":
    asyncio.run(main())