import os
import csv
import uuid
import datetime
from pathlib import Path

RUNS_FOLDER = "runs"
OUTPUTS_FOLDER = "outputs"

def collect_final_output_files(runs_path):
    final_files = []
    run_count = 0
    query_count = 0

    for run_dir in sorted(Path(runs_path).glob("run_*")):
        if not run_dir.is_dir():
            continue
        run_count += 1
        # Count subdirectories inside the run folder as queries
        query_count += sum(1 for sub in run_dir.iterdir() if sub.is_dir())

        final_csv = run_dir / "final_output.csv"
        if final_csv.exists():
            final_files.append(final_csv)
    
    return final_files, run_count, query_count

def merge_csvs(csv_files):
    combined_data = []
    header_written = False
    total_rows = 0
    header = []

    for file_path in csv_files:
        with open(file_path, mode='r', encoding='utf-8', newline='') as f:
            reader = csv.reader(f)
            rows = list(reader)
            if not rows:
                continue
            current_header = rows[0]
            if not header_written:
                header = [col if col != "name" else "company name" for col in current_header]
                combined_data.append(header)
                header_written = True
            for row in rows[1:]:
                combined_data.append(row)
                total_rows += 1

    return combined_data, total_rows

def save_combined_output(data, output_dir):
    output_dir.mkdir(parents=True, exist_ok=True)
    output_csv_path = output_dir / "combined_output.csv"
    with open(output_csv_path, mode='w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerows(data)
    return output_csv_path

def save_stats(output_dir, run_count, row_count, query_count):
    stats_path = output_dir / "stats.txt"
    with open(stats_path, mode='w', encoding='utf-8') as f:
        f.write(f"Number of runs: {run_count}\n")
        f.write(f"Total rows combined: {row_count}\n")
        f.write(f"Total search queries: {query_count}\n")

def main():
    final_csvs, num_runs, num_queries = collect_final_output_files(RUNS_FOLDER)
    if not final_csvs:
        print("No final_output.csv files found.")
        return

    combined_data, total_rows = merge_csvs(final_csvs)

    timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M")
    unique_id = str(uuid.uuid4())[:8]
    output_path = Path(OUTPUTS_FOLDER) / f"{timestamp}_{unique_id}"
    
    save_combined_output(combined_data, output_path)
    save_stats(output_path, num_runs, total_rows, num_queries)

    print(f"\n✅ Combined {len(final_csvs)} CSVs from {num_runs} runs and {num_queries} queries")
    print(f"Total combined rows: {total_rows}")
    print(f"Total Queries: {num_queries}")
    print(f"📦 Output saved to: {output_path}")

if __name__ == "__main__":
    main()
