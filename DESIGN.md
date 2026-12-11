# Design Doc: NPS Park Assistant
 
**Author:** Jory Pitts

**Status:** In progress (Milestone 1 complete)

**Last updated:** December 11, 2026

---
## 1. Goal

Build a question-answering assistant for Utah's five national parks that answers visitor questions using official National Park Service data, cites its sources, and says "I don't know" when the data does not contain the answer.
 
The aim of this project is to demonstrate the following skills:
1. Building an LLM-powered application
2. Building a search and retrieval pipeline (retrieval-augmented generation, or RAG)
3. Measuring quality with an evaluation framework
 
---
## 2. Scope

### In scope
| Park | NPS park code |
|---|---|
| Zion National Park | `zion` |
| Bryce Canyon National Park | `brca` |
| Arches National Park | `arch` |
| Canyonlands National Park | `cany` |
| Capitol Reef National Park | `care` |
 
### Out of scope (this version)
- Parks outside Utah
- Live booking or campsite availability
- Multi-day trip planning
- Fine-tuning the LLM
- Agents or tool calling
 
Anything out of scope goes in Future Improvements, not into this version.

---
## 3. Data Source

**NPS Data API** (`https://developer.nps.gov/api/v1`), free with a registered API key.
 
Planned endpoints:
 
| Endpoint | What it provides | Example questions it answers |
|---|---|---|
| `/parks` | Descriptions, fees, hours, directions, weather info | "What is the entrance fee for Arches?" |
| `/thingstodo` | Hikes, scenic drives, activities | "What are good short hikes in Bryce?" |
| `/campgrounds` | Campground details and reservation info | "Which campgrounds in Zion take reservations?" |
| `/visitorcenters` | Locations, hours | "When is the Capitol Reef visitor center open?" |
| `/alerts` | Closures, dangers, current conditions | "Are any roads closed in Canyonlands?" |
 
**Note:** alerts change often. The data snapshot date will be recorded so evaluation results can be tied to a specific version of the data.

---
## 4. Architecture
 
```
NPS API
   |
   v
[1. Collect]   Pull JSON for each park and endpoint, save to data/raw/
   |
   v
[2. Clean]     Extract useful text fields, keep source metadata (park, endpoint, title, URL)
   |
   v
[3. Chunk]     Split text into chunks of a set size, with overlap
   |
   v
[4. Embed]     Convert each chunk to a vector with an embedding model
   |
   v
[5. Store]     Save vectors and metadata in a vector database
   |
   v
[6. Retrieve]  Embed the user's question, find the top-k most similar chunks
   |
   v
[7. Generate]  Send the question and chunks to the LLM with instructions to
               answer only from the chunks and cite sources
   |
   v
[8. Evaluate]  Run the test set and score retrieval and answers
   |
   v
[9. App]       Streamlit interface
```

---
## 5. Technical Choices
 
| Component | Choice | Status | Reason |
|---|---|---|---|
| Language | Python 3.13 | Decided | Current version with broad library support |
| HTTP | `requests` | Decided | Standard, simple |
| Secrets | `python-dotenv` + `.env` | Decided | Keeps the API key out of code and Git |
| LLM | `llama3.1:8b` via Ollama | Decided | Runs locally on GPU (RTX 5070 Ti, 16 GB), no API costs, no data leaves the machine |
| LLM context window | 4096 tokens (Ollama default) | Decided for now | Limits how much retrieved text fits in one prompt |
| Embedding model | To be decided | Open | Candidates: a small sentence-transformers model, or an embedding model served by Ollama |
| Vector store | To be decided | Open | Candidates: FAISS or Chroma |
| App | Streamlit | Decided | Same tool as the D&D CR Predictor; free deployment |
 
**Design rule:** the LLM call lives in one function, so the model or backend can be swapped without changing the rest of the code.

---
## 6. Prompt Design

The generation prompt will instruct the model to:
1. Answer only using the provided context
2. Cite the source (park and endpoint, or page title) for each answer
3. Say it does not know if the context does not contain the answer
4. Keep answers short and factual

---
## 7. Evaluation Plan
 
### Test set
- About 50 **answerable** questions, each with a known correct answer and the source it comes from
- About 10 **unanswerable** questions, where the data does not contain the answer (tests hallucination)
- Questions spread across all 5 parks and all endpoints
 
### Metrics
| Metric | What it measures |
|---|---|
| Retrieval hit rate @ k | Did the correct source appear in the top-k retrieved chunks? |
| Answer accuracy | Was the final answer correct? |
| Abstention rate | On unanswerable questions, did the model correctly say it does not know? |
 
### Grading
Start with manual grading. Consider adding automated grading later if the test set grows.

---
## 8. Experiment Plan
 
Change one variable at a time so each change in results can be explained.
 
| Run | Chunk size | Top-k | Embedding model | Retrieval hit rate | Answer accuracy | Abstention rate |
|---|---|---|---|---|---|---|
| Baseline | TBD | TBD | TBD | | | |
| Exp 1 | changed | same | same | | | |
| Exp 2 | best so far | changed | same | | | |
| Exp 3 | best so far | best so far | changed | | | |

---
## 9. Risks
 
| Risk | Mitigation |
|---|---|
| Model makes up answers | Strict prompt, unanswerable test questions, abstention metric |
| Context window too small | Tune chunk size and top-k; measure the tradeoff |
| Data goes stale (especially alerts) | Record the data snapshot date; refresh script can be rerun |
| Small test set gives noisy results | Report results honestly; note the test set size |
| API key leaked | `.env` in `.gitignore`; verified before first commit |

---
## 10. Milestones
 
- [x] **M1. Setup:** repo, Python 3.13 environment, NPS API key in `.env`, Ollama with `llama3.1:8b` running on GPU
- [ ] **M2. Data collection:** script to pull and save data for all 5 parks and endpoints
- [ ] **M3. Indexing:** clean, chunk, embed, and store the data
- [ ] **M4. Question answering:** retrieval plus generation with citations
- [ ] **M5. Evaluation:** test set and scoring script
- [ ] **M6. Experiments:** controlled runs, results table
- [ ] **M7. App and write-up:** Streamlit app, README results, development log, Future Improvements
 
**Finish line:** M1 through M7. Nothing else is added until these are done.

---
## 11. Future Improvements
 
- Add more parks
- Scheduled data refresh for alerts
- Automated answer grading
- Trip planning across multiple parks