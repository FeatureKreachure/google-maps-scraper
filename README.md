# Google Maps Scraper

A parallel Google Maps scraper that searches for businesses by query, visits each result's place page, and extracts structured data into CSV files.

## How It Works

The scraper runs a 4-step pipeline for each search query:

1. **Search Google Maps** — Uses Playwright to search and scroll through the full results feed, saving the HTML.
2. **Extract Place URLs** — Parses the saved HTML with regex to pull out individual place URLs.
3. **Pull Place Pages** — Visits each place URL with Playwright and saves the business page HTML.
4. **Build CSV** — Parses each saved page with BeautifulSoup and extracts business data (name, rating, reviews, category, phone, address, website, domain) into a CSV.

Queries run in parallel (default: 6 concurrent) using `asyncio`.

## Setup

```
pip install playwright beautifulsoup4 requests
playwright install chromium
```

## Usage

### Batch run

Add your search queries to `queries.txt` (one per line), then:

```
python main.py
```

Results go into `runs/<timestamp>/final_output.csv`.

### Single query test

```
python test.py
```

Runs a single hardcoded query (editable in the file) with the browser visible.

### Combine outputs

To merge CSVs from multiple runs:

```
python combine_outputs.py
```

Output goes to `outputs/`.

## Project Structure

```
main.py              - Parallel scrape orchestrator
test.py              - Single-query test runner
combine_outputs.py   - Merges CSVs across runs
queries.txt          - Search queries (one per line)
tummydough/          - Core scraping pipeline
  scrape_maps.py     - Step 1: Search Google Maps
  export_places.py   - Step 2: Extract place URLs
  pull_places.py     - Step 3: Visit place pages
  build_csv.py       - Step 4: Parse HTML to CSV
```
