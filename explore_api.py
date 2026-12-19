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


# --- Build document dictionary ---
def make_doc(park, text, category):
    """
    Build one document dict from a park record, text, and category.
    """
    return {
        "text": text,
        "park_code": park["parkCode"],
        "park_name": park["fullName"],
        "category": category,
        "url": park["url"],
    }


# --- Build entrance fee documents ---
def build_fee_docs(park):
    """
    Turn one park record's entrance fees into a list of document dicts.
    """
    docs = []
    for fee in park["entranceFees"]:
        text = f"{park['fullName']}, {fee['title']} ${fee['cost']}. {fee['description']}"
        doc = make_doc(park, text, "entrance_fees")
        docs.append(doc)
    return docs


# --- Build park description documents ---
def build_description_docs(park):
    """
    Turn one park record's description into a list of document dicts.
    """
    docs = []
    text = f"{park['fullName']}: {park['description']}"
    doc = make_doc(park, text, "description")
    docs.append(doc)
    return docs


def main():
    print("\nexplore_api.py: main()")
    # # Entrance Fee Documents
    # fee_docs = build_fee_docs(park)
    # print(f"Built {len(fee_docs)} entrance fee documents")
    #
    # # Description Doc
    # desc_docs = build_description_docs(park)
    # print(f"Built {len(desc_docs)} description documents")
    # print(desc_docs[0]["text"])



if __name__ == "__main__":
    main()
