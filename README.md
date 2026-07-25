# AffinityAnswers Internship Assignment (`affinityanswers-assignment`)

![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)
![Bash](https://img.shields.io/badge/shell-bash-green.svg)
![Code Style](https://img.shields.io/badge/code%20style-PEP8-brightgreen.svg)
![License](https://img.shields.io/badge/license-MIT-orange.svg)

This repository contains production-quality code submitted for the **AffinityAnswers Internship Assignment**. It comprises two core automation utilities:

1. **Task 1: Python Web Scraper (`scrape_mdcomputers.py`)** — An automated scraper for product listings on `mdcomputers.in` based on user search queries, with clean CSV data extraction.
2. **Task 2: Shell Data Processor (`company_sort.sh`)** — A robust shell script that fetches the S&P 500 constituents CSV dataset, parses quoted CSV data (e.g., location fields containing commas), and sorts companies chronologically by founding year ascending.

---

## 📁 Repository Structure

```
affinityanswers-assignment/
├── README.md                           # Comprehensive documentation & setup instructions
├── requirements.txt                    # Python library dependencies
├── scrape_mdcomputers.py               # Python scraper script (Task 1)
├── company_sort.sh                     # Shell script for S&P 500 sorting (Task 2)
├── .gitignore                          # Standard git ignore configuration
└── sample_output/                      # Output directory containing generated CSVs
    ├── mdcomputers_products.csv        # Output of Task 1 ("external harddrive" search)
    └── companies_sorted.csv            # Output of Task 2 (S&P 500 sorted by founding year)
```

---

## 🛠️ Prerequisites & Requirements

- **Python**: Version `3.8` or higher
- **Shell Environment**: `bash` / `sh` (Linux, macOS, Git Bash on Windows, or WSL)
- **Utilities**: `curl` (for shell script data downloading)

### Python Dependencies
- `requests>=2.28.0` — HTTP client library
- `beautifulsoup4>=4.11.0` — HTML parsing and extraction framework

---

## 🚀 Installation & Setup

1. **Clone the Repository**
   ```bash
   git clone https://github.com/<your-username>/affinityanswers-assignment.git
   cd affinityanswers-assignment
   ```

2. **Set Up Python Virtual Environment (Recommended)**
   ```bash
   python -m venv venv
   # On macOS/Linux:
   source venv/bin/activate
   # On Windows (PowerShell):
   .\venv\Scripts\Activate.ps1
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Make Shell Script Executable**
   ```bash
   chmod +x company_sort.sh
   ```

---

## 💻 Usage & Execution

### Task 1: Scraping MDComputers (`scrape_mdcomputers.py`)

The script accepts any search term query via the command line interface, constructs the target web URL, scrapes product information, and exports the parsed results into a CSV file under `sample_output/`.

#### Command Syntax
```bash
python scrape_mdcomputers.py "<search_term>" [--output <output_path>]
```

#### Example Commands
```bash
# Scrape "external harddrive" (default export to sample_output/mdcomputers_products.csv)
python scrape_mdcomputers.py "external harddrive"

# Scrape another category with custom output destination
python scrape_mdcomputers.py "graphics card" --output sample_output/gpu_products.csv
```

#### Extracted Data Fields
- `Product Name`: Full product title string.
- `Current Price`: Active listing price.
- `Old Price`: Original price prior to discount (if applicable, else `N/A`).
- `Availability`: Stock status (`In Stock` or `Out of Stock`).
- `Product URL`: Absolute URL to product details page.
- `Product Image URL`: Absolute URL to product thumbnail image.

---

### Task 2: Sorting S&P 500 Companies (`company_sort.sh`)

The shell script automates downloading the S&P 500 constituents CSV dataset directly from GitHub, uses an embedded Python CSV parser to safely process quoted location strings (preventing incorrect comma splitting), extracts the numeric founding year via regular expressions, and outputs the companies ordered from oldest to newest.

#### Command Syntax
```bash
./company_sort.sh
# or via explicit bash call:
bash company_sort.sh
```

#### Output Destination
- Resulting CSV saved to: `sample_output/companies_sorted.csv`
- Displays a preview of the top 15 oldest S&P 500 companies in the console terminal upon completion.

---

## 📊 Sample Output Description

| File | Description | Records Count | Header Columns |
| :--- | :--- | :---: | :--- |
| **`sample_output/mdcomputers_products.csv`** | Product catalog scraped from search query `"external harddrive"`. | ~20 products | `Product Name`, `Current Price`, `Old Price`, `Availability`, `Product URL`, `Product Image URL` |
| **`sample_output/companies_sorted.csv`** | S&P 500 constituents sorted by founding year ascending. | ~503 companies | `Company Name`, `Headquarters Location`, `Founded Year` |

### Sample Data Preview: `companies_sorted.csv`
```csv
Company Name,Headquarters Location,Founded Year
BNY Mellon,"New York City, New York",1784
State Street Corporation,"Boston, Massachusetts",1792
Colgate-Palmolive,"New York City, New York",1806
Hartford (The),"Hartford, Connecticut",1810
Bunge Global,"Chesterfield, Missouri",1818
```

---

## ⚡ Engineering Standards & Key Features

- **PEP8 Compliant**: Python code formatted according to PEP8 guidelines with type hinting (`typing`), clear docstrings, and modular design.
- **Robust Error & Exception Handling**: Includes network timeouts, HTTP error checking, and missing element fallback handling.
- **RFC 4180 Quoted CSV Handling**: Safely parses complex CSV fields containing commas (such as `"Saint Paul, Minnesota"`) without corrupting tabular alignments.
- **Dynamic Numeric Parsing**: Regex-based year extraction handles complex founding date representations (e.g. `2013 (1888)` -> `1888`).
- **Realistic Request Signature**: Uses browser standard User-Agent headers to ensure reliable page retrieval without getting blocked.

---

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.
