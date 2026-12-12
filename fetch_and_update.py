#!/usr/bin/env python3
"""
Fetch ratings from Parajuli API and save as JSON file
"""

import requests
import json
import os
from datetime import datetime
from collections import defaultdict
import sys

API_URL = "https://parajuliassociates.com/apps/ratings/?action=data"
DATA_FILE = "data/ratings.json"

def log(msg):
    """Simple logging"""
    print(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - {msg}")
    sys.stdout.flush()

def fetch_data():
    """Fetch ratings from API"""
    try:
        log(f"Fetching from {API_URL}")
        response = requests.get(API_URL, timeout=30)
        response.raise_for_status()
        data = response.json()
        log(f"✅ Fetched {len(data)} records")
        return data
    except Exception as e:
        log(f"❌ Error fetching data: {e}")
        raise

def calculate_stats(records):
    """Calculate statistics from records"""
    stats = {
        "bySource": defaultdict(int),
        "byDate": defaultdict(int),
        "byCompany": defaultdict(int)
    }
    
    for record in records:
        stats["bySource"][record.get("src", "unknown")] += 1
        stats["byDate"][record.get("date", "unknown")] += 1
        stats["byCompany"][record.get("co", "unknown")[:20]] += 1
    
    return {
        "bySource": dict(stats["bySource"]),
        "byDate": dict(sorted(stats["byDate"].items(), reverse=True)[:10]),
        "byCompany": dict(sorted(stats["byCompany"].items(), key=lambda x: x[1], reverse=True)[:10])
    }

def save_data(records):
    """Save data as JSON file"""
    # Create data directory if it doesn't exist
    os.makedirs("data", exist_ok=True)
    
    # Prepare data structure
    data = {
        "metadata": {
            "lastUpdated": datetime.now().isoformat(),
            "totalRecords": len(records),
            "sources": sorted(set(r.get("src") for r in records if r.get("src")))
        },
        "records": records,
        "stats": calculate_stats(records)
    }
    
    # Write to file
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    log(f"✅ Saved {len(records)} records to {DATA_FILE}")
    

def main():
    """Main execution"""
    log("🚀 Starting ratings fetcher (GitHub storage mode)")
    
    try:
        records = fetch_data()
        if records:
            save_data(records)
            log("✅ Process completed successfully")
        else:
            log("⚠️ No records fetched")
    except Exception as e:
        log(f"❌ Fatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
