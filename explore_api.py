"""
-------------------------------------------------------------------------------
Exploration script for the NPS Data API /parks endpoint.

Fetches Zion's park record, prints its structure, and turns each entrance fee
into a document dict (text plus metadata)for the RAG pipeline.

Exploration only. The final collection script will replace this.
-------------------------------------------------------------------------------
"""
# --- Imports ---
import os
import json

import requests
from dotenv import load_dotenv

# --- Configuration ---
load_dotenv()
API_KEY = os.getenv("NPS_API_KEY")

# Set to True to print the raw response and field listings
SHOW_RAW = False

# --- Fetch park data ---
response = requests.get(
    "https://developer.nps.gov/api/v1/parks",
    params={"parkCode": "zion", "api_key": API_KEY},
)
print("Status:", response.status_code)

data = response.json()
park = data["data"][0]  # data is always a list, even for one park

# --- Explore the response structure ---
if SHOW_RAW:
    print(json.dumps(data, indent=2)[:3000])

    print("\nFields:")
    for key in park.keys():
        print(" -", key)

    for field in ["entranceFees", "operatingHours", "fees"]:
        print(f"\n===== {field} =====")
        print(json.dumps(park[field], indent=2)[:1500])

# --- Build entrance fee documents ---
# One doc per fee. Park name goes in the text so each chunk makes sense on its
# own after retrieval
def build_fee_docs(park):
    """
    Turn one park record's entrance fees into a list of document dicts.
    """
    docs = []

    for fee in park["entranceFees"]:
        text = f"{park['fullName']}, {fee['title']} ${fee['cost']}. {fee['description']}"

        doc = {
            "text": text,
            "park_code": park["parkCode"],
            "park_name": park["fullName"],
            "category": "entrance_fees",
            "url": park["url"],
        }

        docs.append(doc)

    return docs

fee_docs = build_fee_docs(park)
print(f"Built {len(fee_docs)} entrance fee documents")

