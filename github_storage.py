#!/usr/bin/env python3
"""
Complete solution: Fetch and store data on GitHub
"""

import requests
import json
import base64
import os
from datetime import datetime
from typing import Dict, List, Any

# Configuration
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "")
GITHUB_USERNAME = "your-username"  # CHANGE THIS
REPO_NAME = "ratings-api"          # CHANGE THIS
FILE_PATH = "data/ratings.json"

class GitHubStorage:
    def __init__(self, token: str = None):
        self.token = token or GITHUB_TOKEN
        self.base_url = "https://api.github.com"
        self.headers = {
            "Accept": "application/vnd.github.v3+json"
        }
        if self.token:
            self.headers["Authorization"] = f"token {self.token}"
    
    def get_file(self, path: str) -> Dict:
        """Get file from GitHub"""
        url = f"{self.base_url}/repos/{GITHUB_USERNAME}/{REPO_NAME}/contents/{path}"
        
        try:
            response = requests.get(url, headers=self.headers)
            
            if response.status_code == 404:
                return {"exists": False, "data": None}
            
            response.raise_for_status()
            content = response.json()
            
            # Decode base64 content
            decoded = base64.b64decode(content["content"]).decode("utf-8")
            return {
                "exists": True,
                "data": json.loads(decoded),
                "sha": content["sha"]
            }
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Error getting file: {e}")
            return {"exists": False, "data": None, "error": str(e)}
    
    def create_or_update_file(self, path: str, data: Dict) -> bool:
        """Create or update a file on GitHub"""
        url = f"{self.base_url}/repos/{GITHUB_USERNAME}/{REPO_NAME}/contents/{path}"
        
        # Check if file exists
        existing = self.get_file(path)
        
        # Prepare content
        content_str = json.dumps(data, indent=2, ensure_ascii=False)
        content_base64 = base64.b64encode(content_str.encode("utf-8")).decode("utf-8")
        
        payload = {
            "message": f"Update ratings data {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            "content": content_base64,
            "branch": "main"
        }
        
        # Include SHA if updating existing file
        if existing["exists"]:
            payload["sha"] = existing["sha"]
        
        try:
            response = requests.put(url, headers=self.headers, json=payload)
            response.raise_for_status()
            print(f"✅ File updated successfully: {path}")
            return True
        except requests.exceptions.RequestException as e:
            print(f"❌ Error updating file: {e}")
            if hasattr(e, 'response') and e.response:
                print(f"Response: {e.response.text}")
            return False

def fetch_ratings_from_api() -> List[Dict]:
    """Fetch data from Parajuli API"""
    url = "https://parajuliassociates.com/apps/ratings/?action=data"
    
    try:
        print(f"📡 Fetching from {url}")
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        data = response.json()
        print(f"✅ Fetched {len(data)} records")
        return data
    except Exception as e:
        print(f"❌ Error fetching: {e}")
        return []

def main():
    """Main execution"""
    print("=" * 50)
    print("🚀 GitHub Storage - Ratings Fetcher")
    print("=" * 50)
    
    # 1. Fetch data from API
    records = fetch_ratings_from_api()
    if not records:
        print("❌ No data fetched, exiting")
        return
    
    # 2. Prepare data structure
    data = {
        "metadata": {
            "lastUpdated": datetime.now().isoformat(),
            "totalRecords": len(records),
            "sources": sorted(set(r.get("src") for r in records if r.get("src")))
        },
        "records": records
    }
    
    # 3. Save to GitHub
    storage = GitHubStorage()
    success = storage.create_or_update_file(FILE_PATH, data)
    
    if success:
        print("\n✅ Data saved successfully!")
        print(f"📂 File: {FILE_PATH}")
        print(f"📊 Records: {len(records)}")
        
        # Get the raw URL (for public repos)
        raw_url = f"https://raw.githubusercontent.com/{GITHUB_USERNAME}/{REPO_NAME}/main/{FILE_PATH}"
        print(f"🔗 Raw URL: {raw_url}")
    else:
        print("❌ Failed to save data")

if __name__ == "__main__":
    main()
