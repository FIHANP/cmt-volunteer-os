# CMT Volunteer-First Operating System

A "Shadow Source of Truth" system for CMT Association to manage volunteer data. The system transforms messy CSV data into a structured SQLite database with AI-enriched attributes (Skills, Persona, Confidence) using Google Gemini or a robust Mock fallback.

## Features
- **ETL Layer**: Normalizes names, parses mixed date formats, and logs errors.
- **AI Enrichment**: Extracts structured skills and personas using LLM (Gemini) or a heuristic mock engine.
- **Persistence**: Idempotent storage in normalized SQLite tables.
- **CLI Interface**: Query engine to search and rank volunteers.

## Setup

1.  **Clone the repository**:
    ```bash
    git clone <repo_url>
    cd cmt
    ```

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configuration**:
    Create a `.env` file (optional, for Gemini API):
    ```env
    GEMINI_API_KEY=your_api_key_here
    ```
    *If no key is provided, the system runs in Mock Mode.*

## Usage

### 1. Process Data (Ingest -> Enrich -> Store)
Run the pipeline on the default data (`data/raw/members.csv`):
```bash
python -m src.main process
```
Or specify a custom file:
```bash
python -m src.main process --file path/to/data.csv
```

### 2. Query Data
Search for members with specific skills or characteristics:
```bash
# Show all members sorted by confidence
python -m src.main query

# Filter by skill (e.g., Python)
python -m src.main query --skill python

# Filter by skill and minimum confidence score
python -m src.main query --skill python --min-conf 0.8
```

## Architecture
- **src/etl.py**: Handles data cleaning and date normalization.
- **src/enrichment.py**: Manages LLM interaction and JSON parsing. Includes `mock_enrich` for offline testing.
- **src/db.py**: Manages SQLite connection and schema. Uses `ON CONFLICT` for idempotent updates.
- **src/main.py**: CLI entry point.

## Design Decisions
- **Dependency Isolation**: Core logic is separated into modules.
- **Resilience**: The system falls back to mock data if the API fails or is missing.
- **Data Integrity**: Uses `dateutil` for robust date parsing and normalized database tables.
