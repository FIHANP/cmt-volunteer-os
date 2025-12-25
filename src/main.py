import argparse
import sys
import logging
from .etl import run_etl
from .enrichment import enrich_member_data
from .db import init_db, upsert_member, get_db_connection

def process_data(file_path):
    print("Initializing Database...")
    init_db()
    
    print(f"Processing {file_path}...")
    raw_records = run_etl(file_path)
    if not raw_records:
        print("No records found.")
        return

    print(f"Enriching and storing {len(raw_records)} records...")
    for record in raw_records:
        enriched = enrich_member_data(record)
        upsert_member(record, enriched)
        sys.stdout.write(".")
        sys.stdout.flush()
    print("\nProcessing Complete.")

def query_data(skill=None, min_conf=0.0):
    conn = get_db_connection()
    c = conn.cursor()
    
    query = """
    SELECT m.name, m.persona, m.confidence_score, m.last_active_date, GROUP_CONCAT(s.skill_name, ', ') as skills
    FROM members m
    LEFT JOIN skills s ON m.id = s.member_id
    """
    params = []
    conditions = []
    
    if min_conf > 0:
        conditions.append("m.confidence_score >= ?")
        params.append(min_conf)
        
    if skill:
        # Naive skill filtering (better would be separate join or subquery, but this is simple CLI)
        # However, since we are grouping, we can filter in Having or Where EXISTS
        conditions.append("m.id IN (SELECT member_id FROM skills WHERE skill_name LIKE ?)")
        params.append(f"%{skill}%")
    
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
        
    query += " GROUP BY m.id ORDER BY m.confidence_score DESC, m.last_active_date DESC"
    
    c.execute(query, params)
    results = c.fetchall()
    
    print(f"\nFound {len(results)} matches:")
    print(f"{'Name':<20} | {'Persona':<15} | {'Conf':<5} | {'Last Active':<12} | {'Skills'}")
    print("-" * 80)
    for r in results:
        skills_str = r['skills'] if r['skills'] else ""
        print(f"{r['name']:<20} | {r['persona']:<15} | {r['confidence_score']:<5} | {r['last_active_date'] or 'N/A':<12} | {skills_str}")
    
    conn.close()

from .config import RAW_DATA_PATH

def main():
    parser = argparse.ArgumentParser(description="CMT Volunteer OS CLI")
    subparsers = parser.add_subparsers(dest="command")
    
    p_proc = subparsers.add_parser("process")
    p_proc.add_argument("--file", default=RAW_DATA_PATH, help="Path to input CSV")
    
    p_query = subparsers.add_parser("query")
    p_query.add_argument("--skill", help="Filter by skill")
    p_query.add_argument("--min-conf", type=float, default=0.0, help="Minimum confidence score")
    
    args = parser.parse_args()
    
    if args.command == "process":
        process_data(args.file)
    elif args.command == "query":
        query_data(args.skill, args.min_conf)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
