#!/usr/bin/env bash
# ==============================================================================
# company_sort.sh
#
# Downloads S&P 500 constituents CSV, parses quoted CSV fields safely,
# extracts Company Name, Headquarters Location, and Founded Year, and sorts
# the companies chronologically by founding year ascending.
#
# Task 2 requirement for AffinityAnswers internship assignment.
# ==============================================================================

set -euo pipefail

# Configuration Parameters
CSV_URL="https://raw.githubusercontent.com/datasets/s-and-p-500-companies/refs/heads/main/data/constituents.csv"
OUTPUT_DIR="sample_output"
OUTPUT_FILE="${OUTPUT_DIR}/companies_sorted.csv"
TEMP_CSV=$(mktemp)

# Cleanup temporary files on shell script exit
trap 'rm -f "$TEMP_CSV"' EXIT

# Ensure output destination directory exists
mkdir -p "$OUTPUT_DIR"

echo "======================================================================"
echo "S&P 500 Company Founding Year Sorter"
echo "======================================================================"
echo "Downloading CSV dataset from:"
echo "  ${CSV_URL}"

# 1. Download CSV using curl
if ! curl -sSL --fail "$CSV_URL" -o "$TEMP_CSV"; then
    echo "[ERROR] Failed to download CSV from ${CSV_URL}" >&2
    exit 1
fi

if [ ! -s "$TEMP_CSV" ]; then
    echo "[ERROR] Downloaded CSV file is empty." >&2
    exit 1
fi

echo "Download completed successfully."
echo "Parsing CSV and sorting companies by founding year ascending..."

# 2. Detect available Python executable (python3 or python)
PYTHON_CMD=""
if command -v python3 >/dev/null 2>&1; then
    PYTHON_CMD="python3"
elif command -v python >/dev/null 2>&1; then
    PYTHON_CMD="python"
else
    echo "[ERROR] Python 3 executable not found in PATH." >&2
    exit 1
fi

# 3. Parse and sort CSV using Python's standard csv module internally
# This guarantees robust handling of quoted fields with commas (e.g. "Saint Paul, Minnesota")
"$PYTHON_CMD" - "$TEMP_CSV" "$OUTPUT_FILE" << 'EOF'
import csv
import sys
import re

input_csv = sys.argv[1]
output_csv = sys.argv[2]

parsed_records = []

with open(input_csv, mode='r', encoding='utf-8') as infile:
    reader = csv.DictReader(infile)
    for row in reader:
        company_name = row.get('Security', '').strip()
        hq_location = row.get('Headquarters Location', '').strip()
        raw_founded = row.get('Founded', '').strip()

        # Extract 4-digit founding year using regex to enable numeric sorting
        # e.g., "2013 (1888)" -> 1888 or 2013, "1902" -> 1902
        match = re.search(r'\b(1\d{3}|20\d{2})\b', raw_founded)
        sort_year = int(match.group(1)) if match else 9999

        parsed_records.append({
            'Company Name': company_name,
            'Headquarters Location': hq_location,
            'Founded Year': raw_founded,
            'sort_year': sort_year
        })

# Sort ascending by extracted founding year, then alphabetically by Company Name
parsed_records.sort(key=lambda x: (x['sort_year'], x['Company Name']))

# Save output to CSV
fieldnames = ['Company Name', 'Headquarters Location', 'Founded Year']
with open(output_csv, mode='w', newline='', encoding='utf-8') as outfile:
    writer = csv.DictWriter(outfile, fieldnames=fieldnames)
    writer.writeheader()
    for record in parsed_records:
        writer.writerow({
            'Company Name': record['Company Name'],
            'Headquarters Location': record['Headquarters Location'],
            'Founded Year': record['Founded Year']
        })

EOF

echo "Output successfully saved to: ${OUTPUT_FILE}"
echo ""
echo "======================================================================"
echo "Sample Output Preview (First 15 Oldest S&P 500 Companies):"
echo "======================================================================"
head -n 16 "$OUTPUT_FILE"
echo "======================================================================"
