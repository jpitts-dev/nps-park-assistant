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


# --- Build text documents ---
def build_text_docs(park, field, category):
    """
    Turn one single-string field of a park record into a list of document dicts.
    """
    docs = []
    text = f"{park['fullName']}, {category}: {park[field]}"
    doc = make_doc(park, text, category)
    docs.append(doc)
    return docs


def build_hours_docs(park):
    """
    Turn one park record's operating hours into a list of document dicts.
    """
    docs = []
    for entry in park["operatingHours"]:
        text = f"{park['fullName']}, hours: {entry['description']}"
        doc = make_doc(park, text, "hours")
        docs.append(doc)
    return docs



def main():
    # # Entrance Fee Documents
    # fee_docs = build_fee_docs(park)
    # print(f"Built {len(fee_docs)} entrance fee documents")
    #
    # # Text Documents
    # desc_docs = build_text_docs(park, field="description", category="description")
    # print(f"Built {len(desc_docs)} description documents")
    # print(desc_docs[0]["text"])
    #
    # weather_docs = build_text_docs(park, field="weatherInfo", category="weather")
    # print(f"Built {len(weather_docs)} weather documents")
    # print(weather_docs[0]["text"])
    #
    # directions_docs = build_text_docs(park, field="directionsInfo", category="directions")
    # print(f"Built {len(directions_docs)} directions documents")
    # print(directions_docs[0]["text"])

    hours_docs = build_hours_docs(park)
    print(f"Built {len(hours_docs)} hours documents")
    print(hours_docs[0]["text"])


if __name__ == "__main__":
    main()
