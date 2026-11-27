from __future__ import annotations

import argparse
import asyncio
import logging
from pathlib import Path

from .checkpoint import Checkpoint
from .crawler import crawl
from .exporter import export_file


def main() -> None:
    parser = argparse.ArgumentParser(description="Export Pixnet articles as Movable Type text.")
    parser.add_argument("--start-url", required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("."))
    parser.add_argument("--checkpoint", type=Path, default=Path("progress.json"))
    parser.add_argument("--min-delay", type=float, default=1.5)
    parser.add_argument("--max-delay", type=float, default=3.0)
    parser.add_argument("--limit", type=int, help="Only export this many articles.")
    parser.add_argument("--log-level", default="INFO", choices=("DEBUG", "INFO", "WARNING", "ERROR"))
    args = parser.parse_args()
    logging.basicConfig(level=getattr(logging, args.log_level), format="%(asctime)s %(levelname)s %(message)s")

    async def run() -> None:
        articles = await crawl(
            args.start_url,
            Checkpoint(args.checkpoint),
            min_delay=args.min_delay,
            max_delay=args.max_delay,
            limit=args.limit,
        )
        path = export_file(articles, args.output_dir)
        logging.info("Exported %d articles to %s", len(articles), path)

    asyncio.run(run())


if __name__ == "__main__":
    main()
