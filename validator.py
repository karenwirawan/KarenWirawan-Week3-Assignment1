"""
Simple data validation module.

This module:
- Reads cleaned records from ./cleaned_output.json
- Checks that each record has the required fields
- Validates URL format
- Checks minimum length for title and content
- Returns valid and invalid records, with clear reasons for invalid ones

It is focused ONLY on validation (no cleaning and no report generation)
and is written to be beginner-friendly.
"""

import json
import re
from urllib.parse import urlparse


# ---------------------------------------------------------------------------
# 1. Basic validation helpers
# ---------------------------------------------------------------------------

# Required fields for each record
# We now also require an "author" field.
REQUIRED_FIELDS = ["title", "content", "url", "author"]

# Simple length rules (you can adjust these if needed)
MIN_TITLE_LENGTH = 5
MIN_CONTENT_LENGTH = 20


def has_required_fields(record):
    """
    Check that a record contains all required fields.

    Returns a list of missing field names.
    If the list is empty, then all fields are present.
    """
    missing = []

    for field in REQUIRED_FIELDS:
        if field not in record or record[field] is None:
            missing.append(field)

    return missing


def is_valid_url(url_text):
    """
    Check if a string looks like a valid URL.

    For beginners, we keep this simple:
    - It must start with http:// or https://
    - It must have a network location (like example.com)
    """
    if not isinstance(url_text, str):
        return False

    url_text = url_text.strip()
    if not url_text:
        return False

    # Basic check for scheme
    if not (url_text.startswith("http://") or url_text.startswith("https://")):
        return False

    # Use urlparse for a simple structure check
    parsed = urlparse(url_text)
    if not parsed.netloc:
        return False

    return True


def check_length_requirements(record):
    """
    Check that title and content meet the minimum length rules.

    Returns a list of error messages. If the list is empty,
    then the length requirements are satisfied.
    """
    errors = []

    title = record.get("title", "")
    content = record.get("content", "")

    # Make sure we are working with strings
    title = "" if title is None else str(title)
    content = "" if content is None else str(content)

    if len(title.strip()) < MIN_TITLE_LENGTH:
        errors.append(
            "title is too short (minimum is " + str(MIN_TITLE_LENGTH) + " characters)"
        )

    if len(content.strip()) < MIN_CONTENT_LENGTH:
        errors.append(
            "content is too short (minimum is "
            + str(MIN_CONTENT_LENGTH)
            + " characters)"
        )

    return errors


# ---------------------------------------------------------------------------
# 2. Record-level validation
# ---------------------------------------------------------------------------

def validate_record(record):
    """
    Validate a single record and return a result dictionary.

    The result dictionary has this structure:
    {
        "record": <the original record>,
        "is_valid": True or False,
        "errors": [list of error messages]
    }
    """
    result = {
        "record": record,
        "is_valid": True,
        "errors": [],
    }

    # If the record is not a dictionary, it is invalid
    if not isinstance(record, dict):
        result["is_valid"] = False
        result["errors"].append("record is not a dictionary")
        return result

    # 1. Check required fields
    missing = has_required_fields(record)
    if missing:
        result["is_valid"] = False
        result["errors"].append(
            "missing required fields: " + ", ".join(missing)
        )

    # 2. Validate URL format (only if there is a url field)
    url_value = record.get("url")
    if url_value is None or url_value == "":
        # If url is missing or empty, we already catch this in required fields,
        # so we do not add another message here.
        pass
    else:
        if not is_valid_url(url_value):
            result["is_valid"] = False
            result["errors"].append("url is not a valid URL")

    # 3. Check content length rules
    length_errors = check_length_requirements(record)
    if length_errors:
        result["is_valid"] = False
        result["errors"].extend(length_errors)

    return result


def validate_records(records):
    """
    Validate a list of records.

    Returns two lists:
    - valid_records: list of records that passed all checks
    - invalid_results: list of validation result dictionaries for invalid records
    """
    valid_records = []
    invalid_results = []

    for record in records:
        result = validate_record(record)
        if result["is_valid"]:
            valid_records.append(record)
        else:
            invalid_results.append(result)

    return valid_records, invalid_results


# ---------------------------------------------------------------------------
# 3. Quality report generation
# ---------------------------------------------------------------------------

def calculate_completeness(records, fields):
    """
    Calculate completeness (how often a field is filled in) for each field.

    Completeness for a field is:
        non_empty_count / total_records * 100

    Empty means:
    - field is missing, or
    - field value is None, or
    - field value is an empty string after stripping.
    """
    totals = {}

    total_records = len(records)
    if total_records == 0:
        # If there are no records, all completeness values are 0
        for name in fields:
            totals[name] = 0
        return totals

    for name in fields:
        non_empty = 0
        for record in records:
            value = None
            if isinstance(record, dict):
                value = record.get(name)

            if value is None:
                continue

            text = str(value).strip()
            if text != "":
                non_empty += 1

        # Use integer percentage for simplicity
        percentage = int((non_empty * 100) / total_records)
        totals[name] = percentage

    return totals


def count_common_failures(invalid_results):
    """
    Count how often each validation error message appears.

    Returns a dictionary: {error_message: count}
    """
    counts = {}

    for item in invalid_results:
        errors = item.get("errors", [])
        for message in errors:
            current = counts.get(message, 0)
            counts[message] = current + 1

    return counts


def generate_quality_report(valid_records, invalid_results, path="./quality_report.txt"):
    """
    Generate a simple quality report and write it to a text file.

    The report includes:
    - Total records processed
    - Valid vs. invalid counts
    - Completeness percentage for each required field
    - Common validation failures (with counts)
    """
    total_processed = len(valid_records) + len(invalid_results)
    valid_count = len(valid_records)
    invalid_count = len(invalid_results)

    # For completeness, we consider all records: valid + invalid
    all_records = list(valid_records)
    for item in invalid_results:
        all_records.append(item.get("record"))

    completeness = calculate_completeness(all_records, REQUIRED_FIELDS)
    failure_counts = count_common_failures(invalid_results)

    lines = []
    lines.append("DATA QUALITY REPORT")
    lines.append("===================")
    lines.append("")
    lines.append("Total records processed: " + str(total_processed))
    lines.append("Valid records: " + str(valid_count))
    lines.append("Invalid records: " + str(invalid_count))
    lines.append("")
    lines.append("Field completeness (percentage of records where the field is filled):")

    for field_name in REQUIRED_FIELDS:
        value = completeness.get(field_name, 0)
        lines.append("  - " + field_name + ": " + str(value) + "%")

    if failure_counts:
        lines.append("")
        lines.append("Common validation failures:")
        for message, count in failure_counts.items():
            lines.append("  - " + message + ": " + str(count) + " occurrences")

    # Write the report to the text file
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
    except OSError as e:
        # If we cannot write the report, print a simple message so the user knows.
        print("Could not write quality report to", path, "-", str(e))


# ---------------------------------------------------------------------------
# 4. File-level helper and main function
# ---------------------------------------------------------------------------

def load_cleaned_data(path="./cleaned_output.json"):
    """
    Load cleaned data from a JSON file.

    This function expects the JSON to contain either:
    - a list of records, or
    - a single record (dictionary), which will be wrapped into a list.
    """
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if isinstance(data, dict):
        return [data]
    elif isinstance(data, list):
        return data
    else:
        # Unexpected structure: wrap so it can still be validated
        return [data]


def validate_file(path="./cleaned_output.json"):
    """
    Convenience function:
    - Loads cleaned data from the given file
    - Runs validation on all records
    - Returns (valid_records, invalid_results)

    This function is safe to import and call from other modules.
    """
    try:
        records = load_cleaned_data(path)
    except FileNotFoundError:
        # If the file does not exist, return empty results
        return [], [
            {
                "record": None,
                "is_valid": False,
                "errors": ["input file not found: " + path],
            }
        ]
    except json.JSONDecodeError as e:
        # If JSON is invalid, also return this as a single invalid result
        return [], [
            {
                "record": None,
                "is_valid": False,
                "errors": ["could not read JSON from " + path + ": " + str(e)],
            }
        ]

    return validate_records(records)


def main():
    """
    Main function for running validation as a script.

    - Loads data from ./cleaned_output.json
    - Validates all records
    - Prints a short summary to the console
    - Generates a quality report in ./quality_report.txt
    """
    valid, invalid = validate_file("./cleaned_output.json")

    total = len(valid) + len(invalid)
    print("Total records:", total)
    print("Valid records:", len(valid))
    print("Invalid records:", len(invalid))

    # Also write the quality report to a text file so that
    # another module can read and display or analyse it.
    generate_quality_report(valid, invalid, "./quality_report.txt")

    # If you want to see reasons for invalid records during manual runs,
    # you can uncomment the lines below.
    #
    # for index, item in enumerate(invalid):
    #     print("Invalid record", index, "- reasons:", item["errors"])


if __name__ == "__main__":
    main()

