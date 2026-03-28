# User Persona Analysis Kit

A complete, reproducible research codebase for analyzing user personas from social media posts and inferring survey responses using LLMs.

## 🎯 What This Does

Extract comprehensive personas from social media posts (Reddit, Twitter, etc) and use them to predict survey responses, measure accuracy, and run research studies at scale.

**Key capabilities:**
- ✅ Extract Big Five personality traits, worldview beliefs, values, identities
- ✅ Predict survey responses with confidence scoring
- ✅ Test component importance (ablation studies)
- ✅ Simulate information search effects
- ✅ Scale to 1000+ users efficiently

## 📦 What's Included

### Core Library (src/)
10 modules providing all fundamental functionality:
- `llm_client.py` - Multi-provider LLM interface
- `painter.py` - Extract personas from text
- `reasoner.py` - Survey response inference
- `schemas.py` - Type-safe Pydantic models
- `survey_questions.py` - IPSOS survey definitions
- 5 more supporting modules...

### Research Scripts (scripts/)
11 executable scripts for different studies:
- `experiment.py` - Full workflow: posts → personas → survey → accuracy
- `ablation.py` - Test component importance
- `venezuela_information_search.py` - Information search effects
- `epstein_information_search.py` - Topic-specific study
- 7 more scripts...

### Documentation
- `STRUCTURE.md` - Complete directory breakdown
- `README.md` - This file
- Additional guides...

## 📁 Project Structure

```
user-persona-core/
├── src/                    Core library modules (import these)
│   ├── llm_client.py
│   ├── painter.py
│   ├── reasoner.py
│   ├── schemas.py
│   ├── survey_questions.py
│   └── 5 more...
│
├── scripts/                Research scripts (run these)
│   ├── experiment.py
│   ├── ablation.py
│   ├── venezuela_information_search.py
│   ├── epstein_information_search.py
│   └── 7 more...
│
├── main.py                 Quick start example (root level)
├── data/                   Input data directory (your CSVs)
│
├── requirements.txt        Python dependencies
├── .env.template           API keys template
└── STRUCTURE.md            Detailed directory guide
```

## 🚀 Quick Start (5 min)

### 1. Setup
```bash
tar -xzf user-persona-core.tar.gz
cd user-persona-core

python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure
```bash
cp .env.template .env
# Edit .env and add OPENAI_API_KEY, etc.
```

### 3. Prepare Data
Create CSV with columns: `case_id, profile_timeline_string`
```csv
1,"Post 1. Post 2. Post 3..."
2,"Post A. Post B. Post C..."
```
Place in `data/` directory.

### 4. Run
```bash
# Simple example
python main.py

# Full experiment
python scripts/experiment.py --platform reddit

# Component ablation
python scripts/ablation.py --config demographic_only
```

## 💡 Common Workflows

### Extract One Persona
```python
from src.llm_client import LLMClient
from src.painter import build_user_profile_from_posts

client = LLMClient(provider="openai", model="gpt-4o-mini")
posts = "I love hiking. Technology interests me..."

result = build_user_profile_from_posts(client, posts)
print(result["profile_json"])      # Structured traits
print(result["narrative"])         # Human description
```

### Ask Persona Questions
```python
from src.reasoner import reason_from_persona

response = reason_from_persona(
    client,
    profile_json,
    narrative,
    "What's your opinion on government regulation?"
)
print(response["response"])
```

### Run Full Experiment
```bash
python scripts/experiment.py \
  --platform reddit \
  --model gpt-4o-mini \
  --data_path ./data
```

Workflow:
1. Load social media posts
2. Build personas (using painter.py)
3. Infer survey responses (using reasoner.py)
4. Compare to gold standard (if available)
5. Calculate accuracy metrics

### Test Component Importance
```bash
python scripts/ablation.py --config demographic_only
```

Test: What happens without Big Five? Without worldview beliefs?

### Study Information Search Effects
```bash
python scripts/venezuela_information_search.py
python scripts/epstein_information_search.py
```

## 🔑 Key Modules

### src/llm_client.py
Initialize LLM connection:
```python
client = LLMClient(provider="openai", model="gpt-4o-mini")
# or: "anthropic", "google", "vllm"
```

### src/painter.py
Extract comprehensive persona:
```python
result = build_user_profile_from_posts(client, posts_text)
# Returns: profile_json, narrative, confidence scores
```

### src/reasoner.py
Infer survey responses:
```python
responses = infer_survey_responses(client, profile_json, narrative, SURVEY_QUESTIONS)
# Returns: {question_id: {value, confidence, reasoning}}
```

### src/survey_questions.py
IPSOS survey definitions:
```python
from src.survey_questions import SURVEY_QUESTIONS
# Complete survey structure with 400+ questions
```

## ⚙️ Configuration

### Environment Variables
```bash
# Required
OPENAI_API_KEY=sk-...

# Optional - other providers
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_API_KEY=AIza...
TAVILY_API_KEY=tvly-...  # For web search

# Local vLLM
VLLM_API_KEY=token-vllm-local
VLLM_BASE_URL=http://localhost:8000/v1
```

### LLM Providers
Use `--provider` flag with any script:

```bash
# OpenAI (default)
--provider openai --model gpt-4o-mini

# Claude
--provider anthropic --model claude-3-5-sonnet-20241022

# Gemini
--provider google --model gemini-3-pro-preview

# Local vLLM
--provider vllm --model meta-llama/Llama-2-70b-hf
```

## 📊 Data Formats

### Input (CSV)
```csv
case_id,profile_timeline_string
1,"First post here. Second post. Third post."
2,"User 2 post content..."
```

### Output (Persona JSON)
```json
{
  "profile_json": {
    "personality_big5": {
      "openness": {"approx_level": "high", "confidence": "high", "rationale": "..."},
      "conscientiousness": {...},
      "extraversion": {...},
      "agreeableness": {...},
      "neuroticism": {...}
    },
    "primal_world_beliefs": {...},
    "values_and_identities": {...}
  },
  "narrative": "This person is...",
  "posts_analyzed": 150
}
```

### Output (Survey Response)
```json
{
  "VARIABLE_NAME_1": {
    "value": 4,
    "label": "Strongly agree",
    "confidence": "high",
    "reasoning": "Based on their values..."
  }
}
```

## 🎓 Use Cases

### Academic Research
- Validate persona extraction accuracy
- Study personality prediction from text
- Analyze information search effects on opinions

### Survey Research
- Predict missing survey responses
- Study non-response bias
- Large-scale data collection

### Topic Analysis
- Venezuela political knowledge
- Epstein case awareness
- Custom topics with information search

### Component Analysis
- Ablation studies
- Identify most important persona components
- Understand Big Five vs. worldview beliefs

## ⚡ Performance & Cost

### Cost Estimation
- ~ $0.01 per user with gpt-4o-mini
- ~ $0.05 per user with gpt-4-turbo
- Use Batch API for 50% cost reduction on 1000+ requests

### Speed
- Single persona extraction: 20-30 seconds
- Survey inference: 10-15 seconds per persona
- Batch processing: Asynchronous, 24-hour turnaround

### Scaling
```python
# For 1000+ users, use Batch API:
from src.batch_client import BatchAPIClient

batch_client = BatchAPIClient()
batch_id = batch_client.submit_batch(messages_list)
# Monitor and retrieve results later
```

## 🐛 Troubleshooting

### API Key Not Found
```bash
# Check .env exists
ls -la .env

# Or set directly
export OPENAI_API_KEY=sk-...
```

### Out of Memory
- Use smaller models
- Process fewer users
- Use Batch API (async processing)

### Rate Limiting
- Add delays between calls
- Use Batch API
- Upgrade API tier

## 📚 Documentation

See `STRUCTURE.md` for:
- Detailed directory breakdown
- Module dependency map
- Import examples
- Quick reference table

## 🔄 Typical Research Workflow

```
1. Collect social media posts (CSV)
         ↓
2. Run: python scripts/experiment.py
         ↓
3. Get: Personas (JSON) + Survey predictions
         ↓
4. Compare to gold standard (if available)
         ↓
5. Analyze: Accuracy metrics + Component importance
         ↓
6. Iterate: Ablation studies, topic variations
```

## ✅ What You Can Do

- ✅ Extract personas with confidence scores
- ✅ Predict survey responses
- ✅ Measure accuracy vs. gold standard
- ✅ Test which components matter (Big Five? Beliefs? Demographics?)
- ✅ Study information search effects
- ✅ Run on different topics (Venezuela, Epstein, custom)
- ✅ Use different LLMs (OpenAI, Claude, Gemini, local)
- ✅ Scale to thousands of users

## ❌ What's NOT Included

Intentionally excluded to keep project lean:
- Analysis scripts (analyze_*.py, calculate_*.py, compare_*.py)
- Result directories (experiments/, ablation_results/)
- Data files (bring your own)
- Generated outputs (JSON, CSV, logs)
- Notebooks (.ipynb)

Start fresh with your own analysis pipeline.

## 📝 License

[Add your license]

## 🤝 Citation

```bibtex
@software{user_persona_2024,
  title={User Persona Analysis Kit},
  year={2024}
}
```

---

## Next Steps

1. **Extract the archive**
   ```bash
   tar -xzf user-persona-core.tar.gz
   cd user-persona-core
   ```

2. **Read the structure**
   ```bash
   cat STRUCTURE.md
   ```

3. **Setup environment**
   ```bash
   python3.12 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

4. **Configure API keys**
   ```bash
   cp .env.template .env
   # Edit .env
   ```

5. **Run your first analysis**
   ```bash
   python main.py
   ```

6. **Check scripts/ for research studies**
   ```bash
   python scripts/experiment.py
   ```

**Ready to analyze personas?** 🚀
