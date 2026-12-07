"""
scripts/batch_synthesize_topics.py
==================================
Batch synthesizes multi-decadal evolutionary intelligence dossiers for top
agricultural research topics in Bangladesh using AgentRouter deepseek-v4-flash.
"""

import sys
import time
import sqlite3
import logging
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.brain_engine import synthesize_topic

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("TopicBatchSynthesizer")

DB_PATH = ROOT / "database" / "bau_research.db"

def main():
    conn = sqlite3.connect(DB_PATH)
    top_topics = conn.execute("""
        SELECT slug, name, COUNT(*) as c 
        FROM papers 
        JOIN topics ON papers.topic_slug = topics.slug 
        WHERE slug NOT IN (SELECT topic_slug FROM topic_syntheses)
        GROUP BY slug 
        ORDER BY c DESC 
        LIMIT 10
    """).fetchall()
    conn.close()

    logger.info("Found %d priority topics to synthesize...", len(top_topics))

    for idx, (slug, name, count) in enumerate(top_topics, start=1):
        logger.info("[%d/%d] Synthesizing topic: %s (%s, %d papers)...", idx, len(top_topics), name, slug, count)
        try:
            start_t = time.time()
            res = synthesize_topic(slug, force=True)
            elapsed = time.time() - start_t
            logger.info("Successfully synthesized '%s' in %.1fs (Grade: %s)", name, elapsed, res.get("strategic_grade"))
        except Exception as e:
            logger.error("Failed to synthesize '%s': %s", slug, e)
        time.sleep(1)

    logger.info("Batch topic synthesis completed.")

if __name__ == "__main__":
    main()
