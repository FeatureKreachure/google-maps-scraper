import os
import csv
import uuid
import datetime
import logging
import random
import asyncio

from tummydough import scrape_maps, export_places, pull_places, build_csv

# === CONFIG ===

INPUT_FILE = "queries.txt"
HEADLESS = True
MAX_CONCURRENT_QUERIES = 6  # Adjust this based on CPU/RAM

# === UTILS ===

def sanitize_folder_name(query):
    return "".join(c for c in query if c.isalnum() or c in (' ', '_')).rstrip().replace(" ", "_")

def merge_csvs(subfolders, final_output_path):
    merged_rows = []
    for folder in subfolders:
        csv_path = os.path.join(folder, "output.csv")
        if not os.path.exists(csv_path):
            print(f"Skipping missing: {csv_path}")
            continue
        with open(csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            if not merged_rows:
                headers = reader.fieldnames
            merged_rows.extend(row for row in reader)

    if merged_rows:
        with open(final_output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            writer.writerows(merged_rows)
        print(f"\n✅ Merged CSV written to: {final_output_path}")
    else:
        print("\n⚠ No CSV files to merge.")

# === PARALLEL SCRAPE ===

async def scrape_query(query, idx, total, semaphore, root_dir):
    folder_name = sanitize_folder_name(query)
    query_folder_path = os.path.join(root_dir, folder_name)
    os.makedirs(query_folder_path, exist_ok=True)

    print(f"\n===== [{idx}/{total}] Scraping: '{query}' =====")
    logging.info(f"[{idx}/{total}] Started query: {query}")

    async with semaphore:
        try:
            await scrape_maps(query, query_folder_path, headless=HEADLESS)
            maps_html_path = os.path.join(query_folder_path, "maps.html")
            export_places(maps_html_path, query_folder_path)
            place_urls_path = os.path.join(query_folder_path, "place_urls.txt")
            await pull_places(place_urls_path, query_folder_path, headless=HEADLESS)
            places_folder = os.path.join(query_folder_path, "places")
            output_csv_path = os.path.join(query_folder_path, "output.csv")
            build_csv(place_urls_path, places_folder, output_csv_path)
        except Exception as e:
            print(f"❌ Error on '{query}': {e}")
            logging.error(f"Error on query '{query}': {e}")

# === MAIN WORKFLOW ===

async def main():
    # Generate unique run folder
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    run_id = f"run_{timestamp}_{uuid.uuid4().hex[:6]}"
    root_dir = os.path.join("runs", run_id)
    os.makedirs(root_dir, exist_ok=True)
    log_path = os.path.join(root_dir, "log.txt")

    # Initialize logging
    logging.basicConfig(
        filename=log_path,
        filemode="a",
        format="%(asctime)s [%(levelname)s] %(message)s",
        level=logging.INFO
    )
    logging.info("==== TummyDough PARALLEL run started ====")

    # Load queries
    if not os.path.exists(INPUT_FILE):
        print(f"Input file '{INPUT_FILE}' not found.")
        return

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        queries = [line.strip() for line in f if line.strip()]

    print(f"\n🟢 Starting PARALLEL run: {run_id} with {len(queries)} queries.")

    semaphore = asyncio.Semaphore(MAX_CONCURRENT_QUERIES)
    query_folders = [
        os.path.join(root_dir, sanitize_folder_name(query)) for query in queries
    ]

    # Launch all scrape tasks
    tasks = [
        scrape_query(query, idx + 1, len(queries), semaphore, root_dir)
        for idx, query in enumerate(queries)
    ]
    await asyncio.gather(*tasks)

    # Merge all outputs
    final_output_path = os.path.join(root_dir, "final_output.csv")
    merge_csvs(query_folders, final_output_path)

    print("\n🎉 Parallel scrape completed successfully.")
    logging.info("==== TummyDough PARALLEL run finished ====")

if __name__ == "__main__":
    asyncio.run(main())
