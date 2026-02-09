# UN Global Compact Communication on Progress reports scrape and translation Pipeline

A comprehensive system for scraping UN Global Compact Communication on Progress reports. It collects the companies' data and the text in their communication on progress reports. It consists of three steps:

   - Step 1 (step1.ipynb file): It compiles the information of all the companies that participated. It downloads the PDFs of their Progress reports. Then using OCR it processes the PDF and saves the text as a .txt file. Finally, it saves all the data in a dataframe.

   - Step 2 (step2 folder): It contains a comprehensive translation pipeline that translates all of the original text data using OpenAI API.

   - Step 3 (step3.ipynb file): Process the translated data and merges it with company info dataframes. Creates a single dataset with all the scrapped data in English.

## Configuration

All paths and constants are centralized in `pipeline_config.py`. Before each annual run:

1. Open `pipeline_config.py` and set `REPORT_YEAR` to the target year (e.g. `2025`).
2. Verify that `BASE_DIR` resolves to the correct project root (it auto-detects based on the file location).
3. Both notebooks (`step1.ipynb`, `step3.ipynb`) import from this config in their first cell. Per-run parameters like `START_PAGE`, `END_PAGE`, `ROW_SLICE`, and `LANGUAGE` can be adjusted in each notebook's config cell.

### Key configuration values

| Variable | Default | Description |
|----------|---------|-------------|
| `REPORT_YEAR` | `2025` | The COP report year being scraped |
| `START_PAGE` / `END_PAGE` | `1` / `2168` | UNGC participation page range (step1) |
| `ROW_SLICE` | `slice(None)` (all rows) | Subset of rows to process for PDF extraction (step1) |
| `LANGUAGE` | `"es"` | Language to split for OpenAI batching (step3) |
| `PDF_BATCH_SIZE` | `40` | Concurrent PDF download workers (step1) |
| `CHUNK_SIZE` | `3000` | Max rows per split for OpenAI batch API (step3) |

### Step 2 setup

The `step2/` directory has its own virtual environment and requires an OpenAI API key:

```bash
cd step2
cp .env.example .env
# Edit .env and add your OpenAI API key
pip install -r requirements.txt
```
