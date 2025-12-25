import pandas as pd
from dateutil import parser
import logging

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

def normalize_date(date_str):
    if pd.isna(date_str) or str(date_str).strip() == '':
        return None
    try:
        # dayfirst=True handles 12-06-2024 as June 12th appropriately for Indian context usually, 
        # but mixed formats are tricky. dateutil is generally robust.
        return parser.parse(str(date_str), dayfirst=True).date().isoformat()
    except (ValueError, TypeError):
        logging.warning(f"Could not parse date: {date_str}")
        return None

def run_etl(file_path):
    try:
        df = pd.read_csv(file_path)
    except FileNotFoundError:
        logging.error(f"File not found: {file_path}")
        return []

    processed_data = []
    for _, row in df.iterrows():
        name = str(row.get('member_name', '')).strip().title()
        last_active = normalize_date(row.get('last_active_date'))
        bio = str(row.get('bio_or_comment', '')).strip()

        if not name:
            logging.warning("Skipping record with empty name")
            continue

        processed_data.append({
            'name': name,
            'bio': bio,
            'last_active_date': last_active
        })
    
    logging.info(f"ETL Complete. Processed {len(processed_data)} records.")
    return processed_data
