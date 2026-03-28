# Project Organization Summary

## ✅ Final Correct Structure

```
user-persona-core/
│
├── src/                           ⭐ Core Library Modules (10)
│   ├── __init__.py
│   ├── llm_client.py              ← Multiple LLM vendor interfaces
│   ├── painter.py                 ← Extract personas
│   ├── reasoner.py                ← Survey reasoning
│   ├── schemas.py                 ← Data models
│   ├── survey_questions.py        ← IPSOS survey
│   ├── external_survey.py         ← External survey framework
│   ├── batch_client.py            ← Batch API (1000+ users)
│   ├── batch_reasoner.py          ← Batch reasoning
│   └── ordinal_mapping.py         ← Data mapping tools
│
├── scripts/                       ⭐ Execution Scripts (10)
│   ├── experiment.py              ← [Main] Complete experiment pipeline
│   ├── ablation.py                ← Ablation study (component testing)
│   ├── external_survey_inference_v2.py  ← External survey (+search)
│   ├── external_survey_study.py   ← Comprehensive survey research
│   ├── venezuela_information_search.py  ← Venezuela research
│   ├── venezuela_information_search_vllm.py ← Same + local vLLM
│   ├── epstein_information_search.py ← Epstein case study
│   ├── venezuela_survey_questions.py ← Venezuela question definition
│   ├── survey_question.py         ← Question utility functions
│   └── standalone_demographic_test.py ← Demographic baseline
│
├── main.py                        ⭐ Quick Start Example
│
├── data/                          ⭐ Your Input CSV
│   └── (your_data.csv)
│
├── README.md                      📖 Quick Start Guide
├── STRUCTURE.md                   📖 Detailed Directory Description
├── requirements.txt               ⚙️ Python Dependencies
├── .env.template                  ⚙️ API Key Template
├── .gitignore                     ⚙️ Git Ignore Rules
└── pyproject.toml                 ⚙️ Project Metadata
```

---

## 📚 Core Modules Classification

### Essential Core Modules (5)
These 5 are always needed:

| Module | Responsibility | Input | Output |
|--------|---|---|---|
| **llm_client.py** | Connect to LLM service | Provider name | Text generation result |
| **painter.py** | Extract personas | Text/posts | JSON profile + narrative |
| **reasoner.py** | Survey reasoning | Profile + questionnaire | Answers + confidence |
| **schemas.py** | Data structures | - | Pydantic models |
| **survey_questions.py** | Questionnaire definition | - | Questionnaire structure |

### Support Modules (5)
Optional, for specific use cases:

| Module | Purpose |
|--------|---------|
| **external_survey.py** | Non-IPSOS questionnaires |
| **batch_client.py** | Handle 1000+ users (50% cheaper) |
| **batch_reasoner.py** | Batch personas reasoning |
| **ordinal_mapping.py** | Data mapping/scaling |

---

## 🚀 Execution Script Purposes

### Main Research Scripts (3)

**experiment.py** - Complete experiment pipeline
```
Input: Social media posts + gold standard survey
Processing:
  1. Build personas (painter.py)
  2. Infer survey responses (reasoner.py)
  3. Compare with gold standard data
  4. Calculate accuracy metrics
Output: Accuracy report
```

**ablation.py** - Component testing
```
Input: Same as above
Processing: Test different configuration combinations
  - Complete (all components)
  - Without Big5
  - Without worldbeliefs
  - Demographics only
Output: Component importance ranking
```

**main.py** - Quick example
```
Simple command-line example
For learning and rapid prototyping
```

### Survey Research Scripts (3)

- **external_survey_inference_v2.py** - External questionnaire + information search
- **external_survey_study.py** - Comprehensive survey (Epstein + direct questions)
- **venezuela_survey_questions.py** - Define Venezuela questions

### Information Search Research (2)

- **venezuela_information_search.py** - Venezuela research
- **venezuela_information_search_vllm.py** - Local vLLM version

### Standalone/Baseline Scripts (2)

- **epstein_information_search.py** - Standalone Epstein research
- **standalone_demographic_test.py** - Demographics only baseline

---

## 💡 Common Usage Patterns

### Import Pattern
```python
# Use core library in any script:
from src.llm_client import LLMClient
from src.painter import build_user_profile_from_posts
from src.reasoner import infer_survey_responses
from src.survey_questions import SURVEY_QUESTIONS

# No need for ../src/ since root is the package root
```

### Execution Pattern
```bash
# Run any script from project root:
python main.py
python scripts/experiment.py
python scripts/ablation.py
```

### Project Structure Benefits

✅ **Clear Separation** - Library code vs execution scripts
✅ **Easy Importing** - `from src.xxx import` is straightforward
✅ **Easy Execution** - All scripts in scripts/
✅ **Easy Sharing** - Complete self-contained project
✅ **Follows Convention** - Standard Python project structure

---

## 📊 File Statistics

| Category | Files | Size | Description |
|----------|-------|------|-------------|
| src/ (library) | 10 | 108 KB | Core functionality |
| scripts/ (scripts) | 10 | 220 KB | Execution research |
| root | 1 | 3.6 KB | main.py example |
| Documentation | 2 | 20 KB | README + STRUCTURE |
| Configuration | 4 | 2 KB | Dependencies and environment |
| **Total** | **27** | **420 KB** | Complete project |

---

## ✨ New Organization Structure Improvements

### Before ❌
```
Root directory/
├── src/
├── experiment.py  ← In root
├── ablation.py    ← In root
├── venezuela_information_search_vllm.py ← Messy!
└── ...
```

Problems:
- Root directory too cluttered
- Hard to distinguish libraries from scripts
- Difficult to maintain

### Now ✅
```
Root directory/
├── src/                 ← All library code (import these)
├── scripts/             ← All scripts (run these)
├── main.py              ← Only script in root
├── data/                ← Input data location
└── docs/
```

Benefits:
- Clear division of labor
- Easy to import and run
- Follows Python package standards
- Easy to share and version control

---

## 🎯 Quick Reference

### I want to...

| Goal | Use | Location |
|------|-----|----------|
| Learn about project | README.md | root |
| Study directory structure | STRUCTURE.md | root |
| Quick trial | main.py | root |
| Full experiment | scripts/experiment.py | scripts/ |
| Test components | scripts/ablation.py | scripts/ |
| Information search research | scripts/venezuela_*.py | scripts/ |
| Extract personas | src/painter.py | src/ |
| Reason about survey | src/reasoner.py | src/ |
| Handle 1000+ users | src/batch_client.py | src/ |

---

## 📝 Import Examples

Use anywhere:

```python
# In main.py
from src.llm_client import LLMClient
from src.painter import build_user_profile_from_posts

# In scripts/experiment.py
from src.llm_client import LLMClient
from src.painter import build_user_profile_from_posts
from src.reasoner import infer_survey_responses

# In your own script (in root)
from src.llm_client import LLMClient
```

All work because Python searches from root for src/

---

## ✅ Current Benefits

1. **Well Organized** - Library vs script separation is clear
2. **Easy Importing** - All imports use `from src.xxx`
3. **Easy Execution** - All scripts in scripts/
4. **Easy Extension** - Add new scripts to scripts/
5. **Follows Convention** - Standard Python project structure
6. **Version Control Friendly** - Clear dependency relationships

🎉 **Your project structure is now perfectly organized!**
