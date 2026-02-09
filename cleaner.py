"""
Simple data cleaning script.

This script:
- Reads raw records from ./sample_data.json
- Applies several cleaning functions to each record
- Writes the cleaned records to ./cleaned_output.json

It only performs CLEANING (no validation and no reporting),
and is written to be beginner‑friendly.
"""

import json
import html
import re
from datetime import datetime
from html.parser import HTMLParser
from unicodedata import normalize


# ---------------------------------------------------------------------------
# 1. Cleaning helpers
# ---------------------------------------------------------------------------

class SimpleHTMLStripper(HTMLParser):
    """
    Small helper class that removes HTML tags and keeps only the text.
    """

    def __init__(self):
        HTMLParser.__init__(self)
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)

    def get_text(self):
        return "".join(self.parts)


def remove_whitespace_and_html(text):
    """
    Remove HTML artifacts and extra whitespace from a string.

    Steps:
    1. Convert HTML entities (for example '&amp;' -> '&').
    2. Strip HTML tags like <p>, <br>, <div>, etc.
    3. Trim leading/trailing spaces.
    4. Collapse any run of whitespace into a single space.
    """
    if text is None:
        return ""

    # Make sure we are working with a string
    text = str(text)

    # Decode HTML entities
    text = html.unescape(text)

    # Strip HTML tags
    stripper = SimpleHTMLStripper()
    stripper.feed(text)
    text = stripper.get_text()

    # Remove extra whitespace
    text = text.strip()
    text = re.sub(r"\s+", " ", text)

    return text


def normalize_text_encoding(text):
    """
    Normalize text encoding so that characters are stored consistently.

    We use Unicode normalization (NFKC), which:
    - Converts visually similar characters to a common form.
    - Helps avoid subtle differences in accents and symbols.
    """
    if text is None:
        return ""

    text = str(text)
    return normalize("NFKC", text)


def handle_special_characters(text):
    """
    Replace some common "fancy" characters with simpler versions.

    Examples:
    - Curly quotes -> straight quotes
    - Long dashes -> normal hyphen
    - Ellipsis (…) -> three dots (...)
    - Various non-standard spaces -> normal space
    """
    if text is None:
        return ""

    text = str(text)

    # First, normalize the text so that similar characters are treated the same.
    # This helps with characters that have multiple Unicode representations.
    text = normalize("NFKC", text)

    replacements = {
        "‘": "'",
        "’": "'",
        "“": '"',
        "”": '"',
        "–": "-",
        "—": "-",
        "…": "...",
        "\u00A0": " ",  # non‑breaking space -> normal space
        "\u202F": " ",  # narrow no‑break space -> normal space
        "\u2007": " ",  # figure space -> normal space
        "\u2009": " ",  # thin space -> normal space
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    return text


def standardize_date_iso(date_text):
    """
    Try to convert a date string into ISO format (YYYY-MM-DD).

    If the value cannot be understood as a date, the original
    text is returned unchanged.

    Supported examples:
    - 2024-01-31
    - 31/01/2024
    - 01/31/2024
    - 31-01-2024
    - January 31, 2024
    - Jan 31, 2024
    """
    if date_text is None:
        return ""

    text = str(date_text).strip()
    if text == "":
        return text

    # List of common date formats to try
    patterns = [
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%m/%d/%Y",
        "%d-%m-%Y",
        "%m-%d-%Y",
        "%B %d, %Y",  # January 31, 2024
        "%b %d, %Y",  # Jan 31, 2024
        "%d %B %Y",   # 31 January 2024
        "%d %b %Y",   # 31 Jan 2024
    ]

    for pattern in patterns:
        try:
            parsed = datetime.strptime(text, pattern)
            return parsed.strftime("%Y-%m-%d")
        except ValueError:
            # This pattern did not work; try the next one.
            continue

    # If we reach here, we could not parse the date.
    # Return the original text so we do not lose information.
    return text


# ---------------------------------------------------------------------------
# 2. Record-level cleaning
# ---------------------------------------------------------------------------

def clean_record(record):
    """
    Clean a single record (a dictionary of key -> value).

    Rules:
    - For string values:
      * Remove HTML and extra whitespace.
      * Normalize text encoding.
      * Handle special characters.
    - For values that look like dates (keys containing 'date'):
      * Try to convert to ISO date format.

    Non-dictionary records are returned unchanged.
    """
    if not isinstance(record, dict):
        return record

    cleaned = {}

    for key, value in record.items():
        # Work on a copy of the value
        new_value = value

        # If the value is a string, run the text cleaners
        if isinstance(new_value, str):
            new_value = remove_whitespace_and_html(new_value)
            new_value = normalize_text_encoding(new_value)
            new_value = handle_special_characters(new_value)

            # If the field name suggests a date, try to standardize it
            key_lower = str(key).lower()
            if "date" in key_lower:
                new_value = standardize_date_iso(new_value)

        cleaned[key] = new_value

    return cleaned


def clean_records(records):
    """
    Apply cleaning to a list of records.
    """
    cleaned_list = []

    for item in records:
        cleaned_item = clean_record(item)
        cleaned_list.append(cleaned_item)

    return cleaned_list


# ---------------------------------------------------------------------------
# 3. Main script: read -> clean -> write
# ---------------------------------------------------------------------------

def main():
    """
    Main function for the cleaning script.

    - Reads data from ./sample_data.json
    - Applies cleaning to each record
    - Writes cleaned data to ./cleaned_output.json
    """
    input_path = "./sample_data.json"
    output_path = "./cleaned_output.json"

    # Step 1: Read the input file
    try:
        with open(input_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        print("Input file not found:", input_path)
        return
    except json.JSONDecodeError as e:
        print("Could not read JSON from", input_path, "-", str(e))
        return

    # Make sure we are working with a list of records
    if isinstance(data, dict):
        records = [data]
    elif isinstance(data, list):
        records = data
    else:
        # Unexpected structure; wrap it so we can still attempt cleaning
        records = [data]

    # Step 2: Clean all records
    cleaned = clean_records(records)

    # Step 3: Write the cleaned data
    try:
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(cleaned, f, indent=2, ensure_ascii=False)
    except OSError as e:
        print("Could not write output file:", output_path, "-", str(e))
        return

    print("Cleaning finished. Cleaned data written to", output_path)


if __name__ == "__main__":
    main()

