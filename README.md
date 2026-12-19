# NPS Park Assistant
 
A question-answering assistant for Utah's five national parks (Zion, Bryce Canyon, Arches, Canyonlands, and Capitol Reef). 
It answers user questions using official National Park Service data, cites its sources, and says when it does not know.
 
Built with retrieval-augmented generation (RAG) and a local LLM running on GPU, with an evaluation framework that 
measures retrieval quality, answer accuracy, and hallucination.

---
### **Status:** 

In progress: M2 (data collection)

See [DESIGN.md](DESIGN.md) for the full plan.

---
## Data Source and License
Data comes from the U.S. National Park Service Data API. Code is released under the MIT License.

---
## Data Quality Notes
Issues found in the NPS source data. These are documented rather than silently fixed, 
and some are used as evaluation questions.

- **Zion "Entrance - Snowmobile" ($20):** the description is copied from "Entrance - Per 
Person" (it mentions bicyclists, hikers, and pedestrians). 
  - To be used as an evaluation question 
to test whether the system repeats bad source data.
- **Repeated commercial fee definitions:** four commercial entrance fees share the same 
long definition
  - May produce near-duplicate chunks during retrieval.
- **Raw newlines:** some fee descriptions contain `\n\n`. 
  - To be handled during cleaning (M3).
- **Curly apostrophes:** some text uses `’` instead of `'` (e.g. "Zion’s").
  - To be normalized during cleaning (M3), so exact-match grading works.

---
## How It Works
 
1. **Collect** park data from the official NPS Data API
2. **Chunk and embed** the text into vectors
3. **Retrieve** the most relevant chunks for a question
4. **Generate** an answer with a local LLM, using only the retrieved text, with citations
5. **Evaluate** against a test set of answerable and unanswerable questions
 
---
## Tech Stack
- Python 3.13
- NPS Data API
- Ollama with `llama3.1:8b` (runs locally on GPU)
- Streamlit (planned)
- Embedding model and vector store: to be decided (see DESIGN.md)
 
---
## Progress
- [x] M1. Setup
- [ ] M2. Data collection
- [ ] M3. Indexing
- [ ] M4. Question answering
- [ ] M5. Evaluation
- [ ] M6. Experiments
- [ ] M7. App and write-up
 
---
## Setup
1. Clone the repo and create a virtual environment (Python 3.13)
2. Get a free API key at https://www.nps.gov/subjects/developer/
3. Create a `.env` file in the project root:
   ```
   NPS_API_KEY=your_key_here
   ```
4. Install Ollama from https://ollama.com and pull the model:
   ```
   ollama pull llama3.1:8b
   ```
5. Install dependencies (requirements file coming in M2)
 
---
## Development Log
### Session 0: Planning and Setup
**Date: December 11, 2026**

- Chose Utah's five national parks as the scope: enough data to be interesting, small enough to finish, and local 
enough to sanity-check answers
- Chose the official NPS Data API over web scraping for reliable structured public data
- Chose a local LLM (`llama3.1:8b` via Ollama) to avoid API costs and run evaluations freely; confirmed it runs 100% 
on GPU (5.3 GB of 16 GB VRAM)
- Noted the 4096-token default context window as a constraint for chunk size and number of retrieved chunks
- Wrote DESIGN.md with architecture, evaluation plan, and milestones

### Session 1: Data Collection
**Date: December 19, 2026**

- Explored the NPS `/parks` response for Zion: top-level keys are `total`, `limit`, 
`start`, and `data` (always a list, even for one park)
- Sorted fields into content for answering questions (description, entranceFees, 
operatingHours, weatherInfo, etc.), metadata for citations and filtering (fullName, 
parkCode, url), and fields to skip (images, ids, lat/long)
- Noted that endpoints like `/thingstodo` and `/alerts` need pagination (`start` offset) 
or data gets silently missed
- Turned each Zion entrance fee into a document: a standalone sentence that includes the 
park name, plus metadata (`park_code`, `park_name`, `category`, `url`). 10 documents built
- Found data quality issues in the NPS data (see Data Quality Notes)
- Wrapped fee logic in `build_fee_docs(park)` and added a `make_doc` helper so all
document dicts share one structure
- Generalized single-string fields (description, weatherInfo, directionsInfo) into one
`build_text_docs(park, field, category)` function; category is added to the text
prefix to help retrieval
- Found that passing a list field (operatingHours) to the string builder silently
produced raw Python list text; list fields need their own builders