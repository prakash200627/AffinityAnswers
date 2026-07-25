#!/usr/bin/env python3
"""
scrape_mdcomputers.py

A web scraper script to search products on mdcomputers.in and export details
to a CSV file.

Task 1 requirement for AffinityAnswers internship assignment.

Usage:
    python scrape_mdcomputers.py "external harddrive"
    python scrape_mdcomputers.py "graphics card" --output custom_output.csv
"""

import argparse
import csv
import logging
import os
import sys
from typing import List, Dict, Any, Optional
from urllib.parse import quote_plus

import requests
from bs4 import BeautifulSoup, Tag

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)

# Constants
BASE_URL = "https://mdcomputers.in/"
SEARCH_ROUTE = "?route=product/search&search="
DEFAULT_TIMEOUT = 15
DEFAULT_OUTPUT_PATH = os.path.join("sample_output", "mdcomputers_products.csv")

# Standard Headers to mimic a modern browser request
DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": (
        "text/html,application/xhtml+xml,application/xml;q=0.9,"
        "image/webp,*/*;q=0.8"
    ),
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": BASE_URL,
}


def build_search_url(search_term: str) -> str:
    """
    Construct the search URL for mdcomputers.in given a search query string.

    Args:
        search_term: The search term entered by the user.

    Returns:
        The formatted search target URL string.
    """
    encoded_term = quote_plus(search_term.strip())
    return f"{BASE_URL}{SEARCH_ROUTE}{encoded_term}"


def fetch_page_content(
    url: str,
    headers: Dict[str, str] = DEFAULT_HEADERS,
    timeout: int = DEFAULT_TIMEOUT,
) -> Optional[str]:
    """
    Fetch the raw HTML content of the target URL using HTTP GET.

    Args:
        url: Target web page URL.
        headers: Request headers.
        timeout: Network request timeout in seconds.

    Returns:
        HTML string if request succeeds, or None if request fails.
    """
    logging.info(f"Fetching URL: {url}")
    try:
        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()
        return response.text
    except requests.exceptions.Timeout:
        logging.error(f"Request timed out after {timeout} seconds for URL: {url}")
    except requests.exceptions.HTTPError as http_err:
        logging.error(f"HTTP error occurred: {http_err}")
    except requests.exceptions.RequestException as req_err:
        logging.error(f"Network error occurred while requesting URL: {req_err}")
    
    return None


def parse_product_card(card: Tag) -> Dict[str, str]:
    """
    Extract product details from a single HTML product card element.

    Args:
        card: BeautifulSoup Tag representing a product item container.

    Returns:
        Dictionary containing extracted product attribute fields.
    """
    # 1. Product Title & URL
    title_elem = card.select_one(".product-entities-title a, h4.name a, .title a")
    product_name = title_elem.get_text(strip=True) if title_elem else "N/A"
    product_url = title_elem.get("href", "N/A") if title_elem else "N/A"

    if product_url != "N/A" and not product_url.startswith("http"):
        product_url = BASE_URL.rstrip("/") + "/" + product_url.lstrip("/")

    # 2. Product Image URL
    img_elem = card.select_one("img.attachment-large, .product-image-link img, img")
    image_url = "N/A"
    if img_elem:
        image_url = (
            img_elem.get("src")
            or img_elem.get("data-src")
            or img_elem.get("data-lazy-src")
            or "N/A"
        )
    if image_url != "N/A" and not image_url.startswith("http"):
        image_url = BASE_URL.rstrip("/") + "/" + image_url.lstrip("/")

    # 3. Pricing (Current Price & Old Price)
    old_price_elem = card.select_one(".price .del, del, .price-old")
    old_price = old_price_elem.get_text(strip=True) if old_price_elem else "N/A"

    current_price_elem = card.select_one(".price .ins, ins, .price-new")
    if current_price_elem:
        current_price = current_price_elem.get_text(strip=True)
    else:
        # Fallback to main .price element text minus old price string if present
        price_container = card.select_one(".price")
        if price_container:
            full_price_text = price_container.get_text(strip=True)
            if old_price != "N/A" and full_price_text.startswith(old_price):
                current_price = full_price_text[len(old_price):].strip()
            else:
                current_price = full_price_text
        else:
            current_price = "N/A"

    # 4. Stock Availability
    stock_status = "In Stock"
    btn_elem = card.select_one("button.add-to-cart-loop, button.add_to_cart_button, .stock-status")
    if btn_elem:
        btn_text = btn_elem.get_text().lower()
        btn_classes = btn_elem.get("class", [])
        if "out of stock" in btn_text or "out-of-stock" in btn_classes or "disabled" in btn_elem.attrs:
            stock_status = "Out of Stock"
    
    # Check container level stock classes if button is not explicit
    container_classes = " ".join(card.get("class", [])).lower()
    if "out-of-stock" in container_classes or "outofstock" in container_classes:
        stock_status = "Out of Stock"

    return {
        "Product Name": product_name,
        "Current Price": current_price,
        "Old Price": old_price if old_price else "N/A",
        "Availability": stock_status,
        "Product URL": product_url,
        "Product Image URL": image_url,
    }


def scrape_products(html_content: str) -> List[Dict[str, str]]:
    """
    Parse HTML content and extract all product items present on the page.

    Args:
        html_content: Raw HTML text of the page.

    Returns:
        List of dictionaries containing parsed product information.
    """
    soup = BeautifulSoup(html_content, "html.parser")
    
    # Find all product containers using resilient CSS selectors
    product_cards = soup.select(
        ".product-grid-item, .product-layout, .product-thumb, .right-block"
    )

    logging.info(f"Found {len(product_cards)} product items on the page.")

    products: List[Dict[str, str]] = []
    seen_urls = set()

    for card in product_cards:
        product_data = parse_product_card(card)
        # Avoid duplicate cards captured by overlapping layout wrappers
        prod_url = product_data["Product URL"]
        if prod_url != "N/A" and prod_url in seen_urls:
            continue
        if product_data["Product Name"] != "N/A":
            if prod_url != "N/A":
                seen_urls.add(prod_url)
            products.append(product_data)

    return products


def save_to_csv(products: List[Dict[str, str]], output_path: str) -> bool:
    """
    Save list of product dictionaries into a CSV file.

    Args:
        products: List of product data dictionaries.
        output_path: Target path to write CSV output file.

    Returns:
        True if export succeeded, False otherwise.
    """
    if not products:
        logging.warning("No products to export to CSV.")

    fieldnames = [
        "Product Name",
        "Current Price",
        "Old Price",
        "Availability",
        "Product URL",
        "Product Image URL",
    ]

    try:
        # Create output directory if it does not exist
        output_dir = os.path.dirname(output_path)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        with open(output_path, mode="w", newline="", encoding="utf-8") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(products)

        logging.info(f"Successfully exported {len(products)} products to '{output_path}'")
        return True
    except IOError as io_err:
        logging.error(f"Failed to write CSV file at '{output_path}': {io_err}")
        return False


def main() -> None:
    """
    CLI Entry point to parse command-line arguments and run scraper workflow.
    """
    parser = argparse.ArgumentParser(
        description="Scrape product details from mdcomputers.in for a given search query."
    )
    parser.add_argument(
        "search_term",
        type=str,
        help='Product search term query (e.g. "external harddrive")',
    )
    parser.add_argument(
        "--output",
        "-o",
        type=str,
        default=DEFAULT_OUTPUT_PATH,
        help=f"CSV output file path (default: {DEFAULT_OUTPUT_PATH})",
    )

    args = parser.parse_args()

    search_url = build_search_url(args.search_term)
    html_content = fetch_page_content(search_url)

    if not html_content:
        logging.error("Scraping failed: Unable to fetch target web page.")
        sys.exit(1)

    products = scrape_products(html_content)
    success = save_to_csv(products, args.output)

    if not success:
        sys.exit(1)


if __name__ == "__main__":
    main()
