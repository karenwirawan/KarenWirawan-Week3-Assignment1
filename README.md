# KarenWirawan-Week3-Assignment1

Data cleaning and validation mini–pipeline for IIMT3688 Assignment 1.

## Overview

This project demonstrates a simple, beginner‑friendly data pipeline:

- `cleaner.py` reads raw JSON records, cleans text and dates, and writes cleaned data.  
- `validator.py` reads the cleaned data, validates each record, and generates a quality report.  
- `sample_data.json` contains example input records with a mix of clean and intentionally messy data.  
- `cleaned_output.json` is the cleaned output produced by the cleaner.  
- `quality_report.txt` is a plain‑text summary of validation results.  
- `prompt-log.md` records the AI‑assisted development steps used to build this project.

## Data model

Each record is expected to be a JSON object with at least these fields:

- `title` (string) – short title of the item.  
- `content` (string) – longer text body.  
- `url` (string) – HTTP/HTTPS URL pointing to the item.  
- `author` (string) – name of the author.  
- `published_date` (string, optional) – date the item was published.

## Cleaning (cleaner.py)

`cleaner.py` focuses only on **cleaning**, not validation or reporting. For each string field it:

- Removes HTML tags and extra whitespace.  
- Normalizes text encoding (Unicode NFKC).  
- Replaces common special characters (curly quotes, em/en dashes, ellipsis, non‑standard spaces).  
- Converts date‑like fields (keys containing `date`) into ISO format `YYYY-MM-DD` when possible.

Input and output paths:

- Input: `./sample_data.json`  
- Output: `./cleaned_output.json`

Run the cleaner:

```bash
python cleaner.py
```

## Validation and quality report (validator.py)

`validator.py` focuses only on **validation** and **reporting**, not cleaning. It:

- Checks required fields: `title`, `content`, `url`, `author`.  
- Validates that `url` looks like a proper HTTP/HTTPS URL.  
- Enforces minimum length for `title` and `content`.  
- Splits records into valid and invalid sets, with specific error messages for each invalid record.  
- Calculates:
  - total records processed  
  - counts of valid vs. invalid records  
  - completeness percentage for each required field  
  - most common validation failures  
- Writes a human‑readable report to `quality_report.txt`.

Run the validator (after running the cleaner):

```bash
python validator.py
```


## Workflow

1. Edit or replace `sample_data.json` with your own records following the data model above.  
2. Run `python cleaner.py` to produce `cleaned_output.json`.  
3. Run `python validator.py` to validate the cleaned data and generate `quality_report.txt`.  
4. Review `cleaned_output.json` and `quality_report.txt` to understand data quality issues.

