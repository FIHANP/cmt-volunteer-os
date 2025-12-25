import sqlite3
import json
import logging
from .config import DB_PATH

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    c = conn.cursor()
    
    # Enable foreign keys
    c.execute("PRAGMA foreign_keys = ON;")
    
    # Members Table
    c.execute('''
    CREATE TABLE IF NOT EXISTS members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        bio TEXT,
        last_active_date TEXT,
        persona TEXT,
        confidence_score REAL,
        raw_hash TEXT UNIQUE,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Skills Table
    c.execute('''
    CREATE TABLE IF NOT EXISTS skills (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        member_id INTEGER,
        skill_name TEXT,
        FOREIGN KEY(member_id) REFERENCES members(id) ON DELETE CASCADE,
        UNIQUE(member_id, skill_name)
    )
    ''')
    
    conn.commit()
    conn.close()
    logging.info("Database initialized.")

def upsert_member(member_data, enriched_data):
    conn = get_db_connection()
    c = conn.cursor()
    
    name = member_data['name']
    bio = member_data['bio']
    # Simple hash for idempotency/deduplication on raw data
    raw_hash = f"{name}|{bio}"
    
    try:
        # Upsert Member
        c.execute('''
        INSERT INTO members (name, bio, last_active_date, persona, confidence_score, raw_hash)
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(raw_hash) DO UPDATE SET
            last_active_date=excluded.last_active_date,
            persona=excluded.persona,
            confidence_score=excluded.confidence_score,
            updated_at=CURRENT_TIMESTAMP
        ''', (
            name, 
            bio, 
            member_data.get('last_active_date'),
            enriched_data.get('persona'),
            enriched_data.get('confidence_score'),
            raw_hash
        ))
        
        # Get Member ID (whether new or updated)
        c.execute("SELECT id FROM members WHERE raw_hash = ?", (raw_hash,))
        member_id = c.fetchone()[0]
        
        # Update Skills (delete all and re-insert for simplicity and correctness)
        c.execute("DELETE FROM skills WHERE member_id = ?", (member_id,))
        
        skills = enriched_data.get('skills', [])
        for skill in skills:
            c.execute("INSERT OR IGNORE INTO skills (member_id, skill_name) VALUES (?, ?)", (member_id, skill))
            
        conn.commit()
    except Exception as e:
        logging.error(f"DB Error processing {name}: {e}")
        conn.rollback()
    finally:
        conn.close()
