# Project Structure

This project is organized into clear, logical sections:

```
user-persona-core/
├── src/                          ⭐ Core Library (Always Needed)
│   ├── __init__.py
│   ├── llm_client.py             # Multiple LLM vendor interfaces (OpenAI, Claude, Gemini, vLLM)
│   ├── painter.py                # Extract comprehensive personas from text
│   ├── reasoner.py               # Answer survey questions using personas
│   ├── schemas.py                # Pydantic data models (Big5, 26 worldview beliefs, etc.)
│   ├── survey_questions.py       # Complete IPSOS survey definition
│   ├── external_survey.py        # External survey framework
│   ├── batch_client.py           # OpenAI Batch API (handle 1000+ users, 50% cheaper)
│   ├── batch_reasoner.py         # Batch personas reasoning
│   └── ordinal_mapping.py        # Survey response mapping tool
│
├── scripts/                      ⭐ Executable Research Scripts
│   ├── experiment.py             # [Core] posts → personas → survey → accuracy
│   ├── ablation.py               # Test component importance (remove Big5? remove worldbeliefs?)
│   ├── external_survey_inference_v2.py  # Answer external survey (+information search)
│   ├── external_survey_study.py  # Comprehensive survey (Epstein + direct questions)
│   ├── venezuela_information_search.py  # Venezuela topic research
│   ├── venezuela_information_search_vllm.py # Venezuela research + local vLLM
│   ├── epstein_information_search.py # Epstein case research (standalone)
│   ├── venezuela_survey_questions.py # Venezuela-specific questions
│   ├── survey_question.py        # Survey question utility functions
│   └── standalone_demographic_test.py # Baseline using only demographic information
│
├── main.py                       # ⭐ Quick Start Example (in root for easy execution)
│
├── data/                         # Your input data goes here
│   └── (your CSV files)
│
├── requirements.txt              # Python dependencies
├── pyproject.toml                # Project metadata
├── .env.template                 # API key template (copy as .env)
└── README.md (etc)               # Documentation
```

---

## 📚 Src/ Module Documentation

### Essential Core Library (Always Needed)

| Module | Size | Purpose | Dependencies |
|--------|------|---------|----------|
| **llm_client.py** | 8.2KB | LLM interface | openai, anthropic, google |
| **painter.py** | 18KB | Extract personas | llm_client, schemas |
| **reasoner.py** | 13KB | Infer survey | llm_client, survey_questions |
| **schemas.py** | 3.1KB | Data models | pydantic |
| **survey_questions.py** | 35KB | Survey definition | - |

### Support Modules

| Module | Size | Purpose |
|--------|------|---------|
| **external_survey.py** | 5.0KB | External survey framework |
| **batch_client.py** | 7.5KB | Batch API handle 1000+ |
| **batch_reasoner.py** | 5.6KB | Batch personas reasoning |
| **ordinal_mapping.py** | 13KB | Data mapping tool |

---

## 🚀 Scripts/ Script Documentation

### Main Scripts

| Script | Size | Purpose | Input | Output |
|--------|------|---------|-------|--------|
| **experiment.py** | 26KB | Full experiment | Posts + gold standard survey | Accuracy metrics |
| **ablation.py** | 28KB | Component testing | Same as above | Ablation results |
| **main.py** | 3.6KB | Simple example | CSV posts | Persona JSON |

### Survey Scripts

- **external_survey_inference_v2.py** (18KB) - Answer external survey + web search
- **external_survey_study.py** (30KB) - Comprehensive survey research
- **venezuela_survey_questions.py** (5.2KB) - Venezuela question definition
- **survey_question.py** (3.8KB) - Question utility functions

### Topic-Specific Research

- **venezuela_information_search.py** (20KB) - Venezuela research + information search
- **venezuela_information_search_vllm.py** (34KB) - Same but using local vLLM
- **epstein_information_search.py** (17KB) - Epstein case standalone research

### Baseline/Testing

- **standalone_demographic_test.py** (36KB) - Baseline using only demographics

---

## 💡 Common Workflows

### 0️⃣ Quick Start Example
```bash
python main.py --provider openai --model gpt-4o-mini
```

### 1️⃣ Extract Single Persona
```python
from src.llm_client import LLMClient
from src.painter import build_user_profile_from_posts

client = LLMClient(provider="openai", model="gpt-4o-mini")
persona = build_user_profile_from_posts(client, posts)
```

### 2️⃣ Full Experiment (10-100 users)
```bash
python scripts/experiment.py --platform reddit --nrows 100
```

### 3️⃣ Ablation Study (test component importance)
```bash
python scripts/ablation.py --config demographic_only
```

### 4️⃣ Topic-Specific Research
```bash
python scripts/venezuela_information_search.py
python scripts/epstein_information_search.py
```

### 5️⃣ Large-Scale Processing (1000+ users)
```python
from src.batch_client import BatchAPIClient

batch_client = BatchAPIClient()
batch_id = batch_client.submit_batch(messages_list)
# ... wait ...
results = batch_client.retrieve_batch_results(output_file_id)
```

---

## 📊 Import Examples

### Basic Usage
```python
from src.llm_client import LLMClient
from src.painter import build_user_profile_from_posts
from src.reasoner import reason_from_persona

client = LLMClient(provider="openai", model="gpt-4o-mini")
```

### In Scripts
```python
# In scripts/experiment.py
from src.llm_client import LLMClient
from src.painter import build_user_profile_from_posts
from src.reasoner import infer_survey_responses
from src.survey_questions import SURVEY_QUESTIONS
```

### Why This Organization?

✅ **src/** - Library code (can import in any script)
✅ **scripts/** - Execution scripts (run specific research)
✅ **main.py** - Root (fast prototyping)
✅ **data/** - Your input data

---

## 🔗 Module Dependency Relationships

```
experiment.py
├── src.painter (requires: llm_client, schemas)
├── src.reasoner (requires: llm_client, survey_questions, schemas)
└── src.survey_questions

ablation.py
├── experiment
└── src.reasoner

external_survey_inference_v2.py
├── src.llm_client
└── src.external_survey

venezuela_information_search.py
└── src.llm_client

Batch processing
├── src.batch_client
└── src.batch_reasoner
```

---

## 📝 File Size Statistics

```
src/              ~108 KB (10 files)
  ├─ painter.py   18 KB
  ├─ survey_questions.py  35 KB
  ├─ reasoner.py  13 KB
  └─ others

scripts/          ~260 KB (10 files)
  ├─ experiment.py  26 KB
  ├─ ablation.py    28 KB
  └─ others

Total            ~436 KB (22 files)
```

---

## ✅ Quick Reference

| I want to... | Use | Location |
|----------|-----|----------|
| Quick learning | main.py | root |
| Extract personas | painter.py | src/ |
| Answer survey | reasoner.py | src/ |
| Full experiment | experiment.py | scripts/ |
| Test components | ablation.py | scripts/ |
| Information search effects | venezuela_information_search.py | scripts/ |
| Handle 1000+ users | batch_client.py | src/ |

---

Clear organization, easy imports, solid structure! 👍
