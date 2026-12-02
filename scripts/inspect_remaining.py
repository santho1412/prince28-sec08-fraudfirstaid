# Targeted source inspection
import asyncio
import sys

from sqlalchemy import select

from fraudfirstaid.config import get_settings
from fraudfirstaid.db.models import Chunk, Document
from fraudfirstaid.db.session import make_engine, make_sessionmaker

TARGETS = [
    "%CIAD-2024-0050%",
    "%prid=62052%",
]


async def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    settings = get_settings()
    engine = make_engine(settings)
    try:
        async with make_sessionmaker(engine)() as session:
            for pattern in TARGETS:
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
                        Document.source_url.ilike(pattern),
                        Chunk.strategy == settings.chunk_strategy,
                        Chunk.kind != "parent",
                    )
                    .order_by(Chunk.page_no, Chunk.ordinal)
                )
                rows = (await session.execute(stmt)).all()
                print(f"\n{'=' * 80}\n{pattern} — {len(rows)} chunks")
                for title, url, start, end, content in rows:
                    print(f"\n{title} | pages {start}-{end}\n{url}")
                    print(content[:1800])
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
