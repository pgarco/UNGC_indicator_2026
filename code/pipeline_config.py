"""Shared configuration for the UNGC scrape-translate-consolidate pipeline.

Change REPORT_YEAR and verify BASE_DIR before each annual run.
All notebooks and scripts import paths and constants from this module.
"""
from pathlib import Path

# ── Year and report label (change once per annual run) ──
REPORT_YEAR = 2025
COP_LINK_TEXT = f"{REPORT_YEAR} Communication on Progress"

# ── Root paths ──
BASE_DIR = Path(__file__).resolve().parent.parent  # .../UNGC_indicator_2026
CODE_DIR = BASE_DIR / "code"
DATA_DIR = BASE_DIR / "data"

# ── Step 1 paths ──
PDF_DIR = BASE_DIR / "PDFs"
TXT_DIR = BASE_DIR / "TXT"
TXT_SUBDIRS = ["1000", "2500", "5000", "7500", "9639"]
FOR_TRANSLATION_DIR = BASE_DIR / "for_translation"
COMPANY_SCRAPE_CSV = DATA_DIR / "company_scrape_final_with_pdf.csv"

# ── Step 2 paths (relative to step2/) ──
STEP2_DIR = CODE_DIR / "step2"
STEP2_ORIGINAL_CSVS = STEP2_DIR / "original_csvs"
STEP2_OUTPUT_CSVS = STEP2_DIR / "output_csvs"
STEP2_TRANSLATED_CSVS = STEP2_DIR / "translated_csvs"
STEP2_BATCH_INFO_DIR = STEP2_DIR / "batch_info"

# ── Step 3 paths ──
TRANSLATE_PROCESS_DIR = BASE_DIR / "translate_process"
DONE_TRANSLATIONS_DIR = BASE_DIR / "done_translations"
COMPANY_ALL_LINKS_CSV = DATA_DIR / "company_all_links.csv"
FINAL_OUTPUT_CSV = DATA_DIR / f"multiglobal_english_text_{REPORT_YEAR}.csv"

# ── Step 1 scraping constants ──
SCRAPE_TIMEOUT = 120
SCRAPE_MAX_RETRIES = 2
CHECKPOINT_FREQUENCY = 10
PDF_BATCH_SIZE = 40
NUMERIC_CHAR_THRESHOLD = 0.9
SELENIUM_PAGE_LOAD_WAIT = 5

# ── Step 3 constants ──
CHUNK_SIZE = 3000
