#!/usr/bin/env python3
"""
Script to add default project categories to the database
Run this script to populate the database with some common project categories
"""

import asyncio
import sys
import os

# Add the project root to the Python path
sys.path.append('/app')

from sqlalchemy.ext.asyncio import AsyncSession
from app.database import async_session
from app.modules.predefines.projectCategories.models import PredefinedProjectCategory

async def add_default_categories():
    """Add default project categories to the database"""

    # Default categories to add
    default_categories = [
        "ai",
        "web-development",
        "mobile-development",
        "data-science",
        "blockchain",
        "cybersecurity",
        "devops",
        "machine-learning",
        "backend",
        "frontend",
        "fullstack",
        "game-development",
        "iot",
        "cloud-computing",
        "api-development"
    ]

    async with async_session() as db:
        try:
            # Check which categories already exist
            from sqlalchemy.future import select
            existing_query = select(PredefinedProjectCategory.title)
            result = await db.execute(existing_query)
            existing_categories = {row[0] for row in result.fetchall()}
            
            # Add categories that don't exist
            categories_added = []
            for category_title in default_categories:
                if category_title not in existing_categories:
                    new_category = PredefinedProjectCategory(
                        title=category_title,
                        createdByUserId=1  # Assuming admin user has ID 1
                    )
                    db.add(new_category)
                    categories_added.append(category_title)
            
            if categories_added:
                await db.commit()
                print(f"✅ Successfully added {len(categories_added)} categories:")
                for category in categories_added:
                    print(f"   - {category}")
            else:
                print("ℹ️  All default categories already exist in the database")
                
        except Exception as e:
            await db.rollback()
            print(f"❌ Error adding categories: {e}")
            raise

if __name__ == "__main__":
    print("🚀 Adding default project categories...")
    asyncio.run(add_default_categories())
    print("✨ Done!")
