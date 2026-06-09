#!/usr/bin/env python3
"""CLI script to sync market data."""

import asyncio
import logging
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app.workers.data_sync_worker import DataSyncWorker


async def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    worker = DataSyncWorker()

    if len(sys.argv) > 1 and sys.argv[1] == "--indices":
        logging.info("Syncing index data...")
        await worker.sync_index_klines()
    elif len(sys.argv) > 1 and sys.argv[1] == "--stock":
        code = sys.argv[2] if len(sys.argv) > 2 else "600519"
        logging.info(f"Syncing {code}...")
        count = await worker.sync_stock_klines(code, "daily", 365)
        logging.info(f"Done: {count} bars")
    else:
        limit = int(sys.argv[1]) if len(sys.argv) > 1 else 50
        logging.info(f"Syncing {limit} active stocks...")
        total = await worker.sync_all_active(limit=limit)
        logging.info(f"Done: {total} total bars")


if __name__ == "__main__":
    asyncio.run(main())
