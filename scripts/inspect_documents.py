import asyncio

from sqlalchemy import select

from fraudfirstaid.config import get_settings
from fraudfirstaid.db.models import Document
from fraudfirstaid.db.session import make_engine, make_sessionmaker


async def main():
    engine = make_engine(get_settings())
    try:
        async with make_sessionmaker(engine)() as session:
            result = await session.execute(
                select(Document.title, Document.source_url, Document.metadata_).order_by(
                    Document.title
                )
            )
            for title, url, metadata in result:
                print(f"\nTITLE: {title}")
                print(f"URL: {url}")
                print(f"PAGES: {metadata.get('pages', 0)}")
    finally:
        await engine.dispose()


asyncio.run(main())
