#!/usr/bin/env python3
"""
Script to recreate the predefinedProjectCategories table
"""

import asyncio
import sys
import os

# Add the project root to the Python path
sys.path.append('/app')

from sqlalchemy.ext.asyncio import AsyncSession
from app.database import async_session, engine
from sqlalchemy import text

async def create_predefined_categories_table():
    """Recreate the predefinedProjectCategories table"""
    
    create_table_sql = """
    CREATE TABLE IF NOT EXISTS "predefinedProjectCategories" (
        id SERIAL PRIMARY KEY,
        title VARCHAR(50) NOT NULL UNIQUE,
        "createdByUserId" INTEGER NOT NULL REFERENCES users(id),
        "createdAt" TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
        "updatedAt" TIMESTAMP WITH TIME ZONE
    );
    """
    
    async with engine.begin() as conn:
        try:
            # Create the table
            await conn.execute(text(create_table_sql))
            print("✅ Successfully created predefinedProjectCategories table")
            
            # Check if table exists and is empty
            result = await conn.execute(text("SELECT COUNT(*) FROM \"predefinedProjectCategories\""))
            count = result.scalar()
            
            if count == 0:
                # Insert default categories
                insert_categories_sql = """
                INSERT INTO "predefinedProjectCategories" (title, "createdByUserId") VALUES
                ('ai', 1),
                ('web-development', 1),
                ('mobile-development', 1),
                ('data-science', 1),
                ('blockchain', 1),
                ('cybersecurity', 1),
                ('devops', 1),
                ('machine-learning', 1),
                ('backend', 1),
                ('frontend', 1),
                ('fullstack', 1),
                ('game-development', 1),
                ('iot', 1),
                ('cloud-computing', 1),
                ('api-development', 1)
                ON CONFLICT (title) DO NOTHING;
                """
                
                await conn.execute(text(insert_categories_sql))
                print("✅ Successfully inserted default categories")
            else:
                print(f"ℹ️  Table already contains {count} categories")
                
        except Exception as e:
            print(f"❌ Error creating table: {e}")
            raise

if __name__ == "__main__":
    print("🚀 Creating predefinedProjectCategories table...")
    asyncio.run(create_predefined_categories_table())
    print("✨ Done!")
