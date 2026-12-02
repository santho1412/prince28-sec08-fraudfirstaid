import asyncio
import sys

from sqlalchemy import select

from fraudfirstaid.config import get_settings
from fraudfirstaid.db.models import Chunk, Document
from fraudfirstaid.db.session import make_engine, make_sessionmaker


async def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")

    settings = get_settings()
    engine = make_engine(settings)

    targets = [
        ("RBI CUSTOMER PROTECTION CIRCULAR", "%Id=11040%"),
        ("CYBERCRIME PORTAL FAQ", "%cybercrime.gov.in/faq%"),
    ]

    try:
        async with make_sessionmaker(engine)() as session:
            for label, url_pattern in targets:
                print("\n" + "=" * 90)
                print(label)
                print("=" * 90)

                stmt = (
                    select(
                        Document.title,
                        Document.source_url,
                        Chunk.page_no,
                        Chunk.page_end,
                        Chunk.text,
                    )
                    .join(Chunk, Chunk.document_id == Document.id)
                    .where(
                        Document.source_url.ilike(url_pattern),
                        Chunk.strategy == settings.chunk_strategy,
                        Chunk.kind != "parent",
                    )
                    .order_by(Chunk.page_no, Chunk.ordinal)
                )

                rows = (await session.execute(stmt)).all()
                print(f"Matching chunks: {len(rows)}")

                for title, url, page, page_end, content in rows:
                    print(f"\nTITLE: {title}")
                    print(f"URL: {url}")
                    print(f"PAGES: {page}-{page_end}")
                    print(content[:1800])

    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
