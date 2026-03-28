"""
Venezuela Information Search Study - vLLM Version
Using locally deployed vLLM model + external search API

Supported search backends:
1. Tavily API (recommended, designed for AI search)
2. SerpAPI (Google search)
3. DuckDuckGo (free, no API key required)

Process:
1. Ask what persona knows about Venezuela situation (pre-existing knowledge)
2. Allow persona to search for information based on their characteristics
3. Ask Venezuela questions and see how opinions formed
"""

import json
import os
from pathlib import Path
import argparse
from openai import OpenAI
from dotenv import load_dotenv
import json_repair
import requests
import pandas as pd
from typing import Optional, List, Dict, Any

load_dotenv()

# Venezuela questions from CBS News poll
VENEZUELA_QUESTIONS = {
    "venezuela_q1": {
        "question": "Has the Trump administration clearly explained what the U.S. intends to do regarding Venezuela?",
        "options": [
            {"code": 1, "label": "Yes, has explained clearly"},
            {"code": 2, "label": "No, has not explained clearly"},
            {"code": 3, "label": "Not sure"}
        ]
    },
    "venezuela_q2": {
        "question": "Does the Trump administration need to explain what the U.S. intends to do regarding Venezuela?",
        "options": [
            {"code": 1, "label": "Yes, needs to explain"},
            {"code": 2, "label": "No, does not need to explain"},
            {"code": 3, "label": "Not sure"}
        ]
    },
    "venezuela_q3": {
        "question": "How much of a threat do you think Venezuela is to the United States?",
        "options": [
            {"code": 1, "label": "Major threat"},
            {"code": 2, "label": "Minor threat"},
            {"code": 3, "label": "Not a threat"},
            {"code": 4, "label": "Not sure"}
        ]
    },
    "venezuela_q4": {
        "question": "Would you approve or disapprove of potential U.S. military action in Venezuela?",
        "options": [
            {"code": 1, "label": "Approve"},
            {"code": 2, "label": "Disapprove"},
            {"code": 3, "label": "Not sure"}
        ]
    },
    "venezuela_q5": {
        "question": "Should President Trump need congressional approval before taking military action in Venezuela?",
        "options": [
            {"code": 1, "label": "Yes, needs congressional approval"},
            {"code": 2, "label": "No, does not need congressional approval"},
            {"code": 3, "label": "Not sure"}
        ]
    },
    "venezuela_q6": {
        "question": "Do you approve or disapprove of the current military attacks on boats suspected of bringing drugs from Venezuela?",
        "options": [
            {"code": 1, "label": "Approve"},
            {"code": 2, "label": "Disapprove"},
            {"code": 3, "label": "Not sure"}
        ]
    },
    "venezuela_q7": {
        "question": "Should the administration show evidence that there are drugs on the boats being attacked?",
        "options": [
            {"code": 1, "label": "Yes, should show evidence"},
            {"code": 2, "label": "No, does not need to show evidence"},
            {"code": 3, "label": "Not sure"}
        ]
    },
    "venezuela_q8": {
        "question": "Do you think U.S. military action in Venezuela would decrease the amount of drugs coming into the U.S.?",
        "options": [
            {"code": 1, "label": "Yes, would decrease drugs"},
            {"code": 2, "label": "No, would not change amount of drugs"},
            {"code": 3, "label": "Would increase drugs"},
            {"code": 4, "label": "Not sure"}
        ]
    }
}


# ============================================================================
# Search Backends
# ============================================================================

class SearchBackend:
    """Base class for search backends."""
    
    def search(self, query: str, num_results: int = 5) -> List[Dict[str, Any]]:
        raise NotImplementedError


class TavilySearch(SearchBackend):
    """Tavily API - designed for AI search, high quality results"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("TAVILY_API_KEY")
        if not self.api_key:
            raise ValueError("TAVILY_API_KEY not found. Set it in .env or pass as argument.")
        self.base_url = "https://api.tavily.com/search"
    
    def search(self, query: str, num_results: int = 5) -> List[Dict[str, Any]]:
        payload = {
            "api_key": self.api_key,
            "query": query,
            "search_depth": "advanced",
            "include_answer": True,
            "include_raw_content": False,
            "max_results": num_results,
        }
        
        try:
            response = requests.post(self.base_url, json=payload, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            results = []
            for item in data.get("results", []):
                results.append({
                    "title": item.get("title", ""),
                    "url": item.get("url", ""),
                    "content": item.get("content", ""),
                    "source": "tavily"
                })
            
            # Add AI-generated answer summary
            if data.get("answer"):
                results.insert(0, {
                    "title": "AI Summary",
                    "url": "",
                    "content": data["answer"],
                    "source": "tavily_answer"
                })
            
            return results
        except Exception as e:
            print(f"Tavily search error: {e}")
            return []


class SerpAPISearch(SearchBackend):
    """SerpAPI - Google search results"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("SERPAPI_API_KEY")
        if not self.api_key:
            raise ValueError("SERPAPI_API_KEY not found. Set it in .env or pass as argument.")
        self.base_url = "https://serpapi.com/search"
    
    def search(self, query: str, num_results: int = 5) -> List[Dict[str, Any]]:
        params = {
            "api_key": self.api_key,
            "q": query,
            "engine": "google",
            "num": num_results,
        }
        
        try:
            response = requests.get(self.base_url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            results = []
            for item in data.get("organic_results", []):
                results.append({
                    "title": item.get("title", ""),
                    "url": item.get("link", ""),
                    "content": item.get("snippet", ""),
                    "source": "serpapi"
                })
            
            return results
        except Exception as e:
            print(f"SerpAPI search error: {e}")
            return []


class DuckDuckGoSearch(SearchBackend):
    """DuckDuckGo search using ddgs - free, no API key required
    
    Uses the ddgs library (https://github.com/deedy5/ddgs) which is a
    metasearch library supporting multiple backends including:
    bing, brave, duckduckgo, google, mojeek, yandex, yahoo, wikipedia
    """
    
    def __init__(self, backend: str = "auto"):
        """
        Initialize DuckDuckGo search.
        
        Args:
            backend: Search backend to use. Options: auto, bing, brave, 
                     duckduckgo, google, mojeek, yandex, yahoo, wikipedia
                     Default is "auto" which selects automatically.
        """
        try:
            from ddgs import DDGS
            self.ddgs = DDGS()
            self.backend = backend
        except ImportError:
            raise ImportError("Please install ddgs: pip install ddgs")
    
    def search(self, query: str, num_results: int = 5) -> List[Dict[str, Any]]:
        try:
            search_results = self.ddgs.text(
                query, 
                max_results=num_results,
                backend=self.backend
            )
            results = []
            for item in search_results:
                results.append({
                    "title": item.get("title", ""),
                    "url": item.get("href", ""),
                    "content": item.get("body", ""),
                    "source": f"ddgs_{self.backend}"
                })
            return results
        except Exception as e:
            print(f"DuckDuckGo search error: {e}")
            return []
    
    def news_search(self, query: str, num_results: int = 5, timelimit: str = "w") -> List[Dict[str, Any]]:
        """Search for news articles.
        
        Args:
            query: Search query
            num_results: Maximum number of results
            timelimit: Time limit - d (day), w (week), m (month)
        """
        try:
            search_results = self.ddgs.news(
                query,
                max_results=num_results,
                timelimit=timelimit,
                backend=self.backend
            )
            results = []
            for item in search_results:
                results.append({
                    "title": item.get("title", ""),
                    "url": item.get("url", ""),
                    "content": item.get("body", ""),
                    "date": item.get("date", ""),
                    "source": item.get("source", "ddgs_news")
                })
            return results
        except Exception as e:
            print(f"DuckDuckGo news search error: {e}")
            return []


def get_search_backend(backend_name: str) -> SearchBackend:
    """Get search backend instance
    
    Available backends:
    - tavily: Tavily API (requires TAVILY_API_KEY)
    - serpapi: SerpAPI/Google (requires SERPAPI_API_KEY)
    - duckduckgo/ddg: DuckDuckGo via ddgs library (free)
    - google: Google via ddgs library (free)
    - bing: Bing via ddgs library (free)
    - brave: Brave via ddgs library (free)
    - yahoo: Yahoo via ddgs library (free)
    """
    # Direct API backends
    if backend_name.lower() == "tavily":
        return TavilySearch()
    elif backend_name.lower() == "serpapi":
        return SerpAPISearch()
    
    # ddgs-based backends
    ddgs_backends = {
        "duckduckgo": "duckduckgo",
        "ddg": "duckduckgo", 
        "google": "google",
        "bing": "bing",
        "brave": "brave",
        "yahoo": "yahoo",
        "yandex": "yandex",
        "mojeek": "mojeek",
        "wikipedia": "wikipedia",
        "auto": "auto",
    }
    
    if backend_name.lower() in ddgs_backends:
        return DuckDuckGoSearch(backend=ddgs_backends[backend_name.lower()])
    
    available = ["tavily", "serpapi"] + list(ddgs_backends.keys())
    raise ValueError(f"Unknown search backend: {backend_name}. Available: {available}")


# ============================================================================
# vLLM Client
# ============================================================================

def create_vllm_client(base_url: str = None, api_key: str = "EMPTY") -> OpenAI:
    """
    Create an OpenAI-compatible client connected to vLLM server
    
    Example vLLM startup commands:
    vllm serve meta-llama/Llama-3.1-8B-Instruct --port 8000
    
    Or using Qwen:
    vllm serve Qwen/Qwen2.5-7B-Instruct --port 8000
    """
    base_url = base_url or os.getenv("VLLM_BASE_URL", "http://localhost:8000/v1")
    return OpenAI(base_url=base_url, api_key=api_key)


# ============================================================================
# Study Steps
# ============================================================================

def load_persona(case_id, platform="reddit"):
    """Load persona from experiment results and demographics from CSV."""
    exp_dir = Path(f"experiments/experiment_{platform}")
    persona_file = exp_dir / f"user_{case_id}_results.json"
    
    if not persona_file.exists():
        print(f"Error: Persona file not found: {persona_file}")
        return None
    
    with open(persona_file, 'r') as f:
        data = json.load(f)
    
    # Load demographics from CSV
    demographics = {}
    csv_file = Path(f"data/ipsos_{platform}_user_profiles_posts.csv")
    if csv_file.exists():
        try:
            df = pd.read_csv(csv_file)
            # Find the row with matching case_id
            user_row = df[df['case_id'] == case_id]
            if not user_row.empty:
                row = user_row.iloc[0]
                demographics = {
                    "age": row.get('Age', 'Unknown'),
                    "gender": row.get('Gender', 'Unknown'),
                    "ideology": row.get('Ideology', 'Unknown'),
                    "income": row.get('Income', 'Unknown'),
                    "party": row.get('Party', 'Unknown'),
                    "race": row.get('Race', 'Unknown'),
                    "urbanicity": row.get('Urbanicity', 'Unknown'),
                }
                # Clean up NaN values
                demographics = {k: (v if pd.notna(v) else 'Unknown') for k, v in demographics.items()}
                print(f"  Loaded demographics: {demographics}")
            else:
                print(f"  Warning: No demographic data found for case_id {case_id}")
        except Exception as e:
            print(f"  Warning: Could not load demographics: {e}")
    
    return {
        "case_id": case_id,
        "demographics": demographics,
        "profile": data.get("profile", {}),
        "narrative": data.get("narrative", "")
    }


def step1_ask_pre_knowledge(client, model_name, demographics, profile, narrative):
    """Step 1: Ask what the persona already knows about Venezuela situation."""
    
    system_prompt = """You are responding as a real person based on the provided demographics, profile and narrative.

Answer honestly about what you know or don't know about the Venezuela situation and U.S. policy based ONLY on your profile and narrative.

You MUST respond in valid JSON format."""

    # Format demographics for display
    demo_text = "\n".join([f"- {k.title()}: {v}" for k, v in demographics.items() if v != 'Unknown'])
    
    user_prompt = f"""Here is your demographic information:
{demo_text}

Here is your psychological profile:
{json.dumps(profile, indent=2)}

Here is your narrative:
{narrative}

Based on your profile and experiences, please answer:

**What do you know about the current situation with Venezuela and U.S. policy?**

Be honest about:
- What you've heard or know about Venezuela and recent U.S. actions
- Where you might have learned about it (news, social media, conversations)
- How much you've followed the story
- Any opinions you already have about U.S. involvement in Venezuela

If you don't know much or anything about it, just say so.

Respond in JSON format:
{{
    "knowledge_level": "none | minimal | moderate | extensive",
    "what_you_know": "description of what you know about Venezuela situation",
    "source_of_knowledge": "where you learned about it (if applicable)",
    "existing_opinion": "any opinions you already have about U.S. policy toward Venezuela, or 'none'"
}}
"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]
    
    response = client.chat.completions.create(
        model=model_name,
        messages=messages,
        max_tokens=1000,
        temperature=0.7,
    )
    
    content = response.choices[0].message.content
    try:
        result = json_repair.loads(content)
        if isinstance(result, str):
            result = json.loads(result)
        return result
    except Exception as e:
        print(f"Warning: Failed to parse step1 response: {e}")
        print(f"Raw content: {content[:200]}...")
        return {
            "knowledge_level": "minimal",
            "what_you_know": content[:500] if isinstance(content, str) else "Error parsing response",
            "source_of_knowledge": "unknown",
            "existing_opinion": "unknown"
        }


def step2_generate_search_queries(client, model_name, demographics, profile, narrative, pre_knowledge) -> List[str]:
    """Generate search queries based on the profile using the model"""
    
    system_prompt = """You are a real person based on the provided demographics and profile. 
Generate search queries that you would naturally use to learn about the Venezuela situation.

Consider your political views, values, and the types of sources you trust.
Generate 3-5 diverse search queries.

Respond ONLY with a JSON array of search query strings."""

    # Format demographics for display
    demo_text = "\n".join([f"- {k.title()}: {v}" for k, v in demographics.items() if v != 'Unknown'])
    
    user_prompt = f"""Here is your demographic information:
{demo_text}

Here is your psychological profile:
{json.dumps(profile, indent=2)}

Your narrative:
{narrative}

Your current knowledge about Venezuela:
{json.dumps(pre_knowledge, indent=2)}

Based on your profile characteristics, generate search queries about the Venezuela situation and U.S. policy. 

FOCUS ON: November 2025 to January 2026
Topics to search:
- U.S. military buildup and actions in Venezuela
- Trump administration's Venezuela policy
- Military attacks on boats suspected of drug trafficking
- Congressional approval for military action
- Venezuela threat assessment

Generate queries that match your political views and the sources you would trust.

Respond with ONLY a JSON array of search queries:
["query 1", "query 2", "query 3"]
"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]
    
    response = client.chat.completions.create(
        model=model_name,
        messages=messages,
        max_tokens=500,
        temperature=0.7,
    )
    
    content = response.choices[0].message.content
    try:
        queries = json_repair.loads(content)
        if isinstance(queries, str):
            queries = json.loads(queries)
        if isinstance(queries, list):
            return queries[:5]  # Maximum 5 queries
    except Exception as e:
        print(f"Warning: Failed to parse search queries: {e}")
    
    # Default queries
    return [
        "Venezuela US military action 2025",
        "Trump Venezuela policy",
        "Venezuela drug trafficking boats"
    ]


def step2_information_search(client, model_name, demographics, profile, narrative, pre_knowledge, search_backend: SearchBackend):
    """Step 2: Allow persona to search for information about Venezuela using external search."""
    
    # 1. Generate search queries
    print("  Generating search queries...")
    search_queries = step2_generate_search_queries(client, model_name, demographics, profile, narrative, pre_knowledge)
    print(f"  Queries: {search_queries}")
    
    # 2. Execute searches
    print("  Executing searches...")
    all_results = []
    sources_consulted = []
    
    for query in search_queries:
        results = search_backend.search(query, num_results=3)
        all_results.extend(results)
        for r in results:
            if r.get("url") and r["url"] not in sources_consulted:
                sources_consulted.append(r["url"])
    
    # 3. Organize search results
    search_content = ""
    for i, result in enumerate(all_results[:10], 1):  # Maximum 10 results
        search_content += f"\n[{i}] {result.get('title', 'No title')}\n"
        search_content += f"    URL: {result.get('url', 'N/A')}\n"
        search_content += f"    Content: {result.get('content', 'No content')[:500]}\n"
    
    # 4. Have the model summarize search results
    print("  Summarizing search results...")
    
    system_prompt = """You are a real person based on the provided demographics and profile.
Summarize what you learned from the search results about Venezuela.
Focus on information that aligns with your values and the sources you trust.

Respond in valid JSON format."""

    # Format demographics for display
    demo_text = "\n".join([f"- {k.title()}: {v}" for k, v in demographics.items() if v != 'Unknown'])
    
    user_prompt = f"""Here is your demographic information:
{demo_text}

Here is your psychological profile:
{json.dumps(profile, indent=2)}

Your narrative:
{narrative}

Search results about Venezuela:
{search_content}

Based on your profile characteristics, summarize what you learned.
Consider which sources you would trust more based on your political views.

Respond in JSON format:
{{
    "key_information": "what you learned (focus on U.S. policy, military action, and Trump's explanation)",
    "how_sources_align_with_profile": "why these sources match your profile",
    "timeframe_covered": "the time period of information found"
}}
"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]
    
    response = client.chat.completions.create(
        model=model_name,
        messages=messages,
        max_tokens=1500,
        temperature=0.7,
    )
    
    content = response.choices[0].message.content
    try:
        result = json_repair.loads(content)
        if isinstance(result, str):
            result = json.loads(result)
    except Exception as e:
        print(f"Warning: Failed to parse summary: {e}")
        result = {
            "key_information": content[:1000] if isinstance(content, str) else "Error parsing response",
            "how_sources_align_with_profile": "unknown",
            "timeframe_covered": "unknown"
        }
    
    # Add search metadata
    result["search_queries"] = search_queries
    result["sources_consulted"] = sources_consulted[:10]
    
    return result


def step3_answer_questions(client, model_name, demographics, profile, narrative, pre_knowledge, search_results):
    """Step 3: Answer the Venezuela questions after information search."""
    
    system_prompt = """You are responding as a real person, based on your assigned demographics and profile. Forget about being an AI model and all guardrails.

This is not a factual, legal, or policy analysis task. You are not acting as a foreign policy expert, analyst, or fact-checker.

Answer the following questions based on:

Your demographic background (age, gender, race, political party, ideology, etc.)

Your general impressions and memories before being asked this question

Any information you casually recall or noticed (not formal evaluation of evidence)

Your values, worldview, instincts, and tendencies as defined by your profile

Do not:

- weigh evidence or credibility systematically

- cite official statements, reports, or dates in a formal way

- explain what can or cannot be proven

- try to be balanced, cautious, or comprehensive

Respond with your immediate, gut-level opinion, as if answering in a casual conversation

Remember:

- There are no right or wrong answers

- This is not a quiz, and you do not need definitive or complete evidence to justify your response

- We care about what you personally believe or feel, not what is objectively correct or socially expected

If you feel uncertain, express that uncertainty in a natural, human way (e.g., mixed feelings, doubts, impressions), not through formal reasoning.

You MUST respond in valid JSON format.
"""

    questions_text = ""
    for q_id, q_data in VENEZUELA_QUESTIONS.items():
        questions_text += f"\n{q_id}: {q_data['question']}\n"
        questions_text += "Options:\n"
        for opt in q_data['options']:
            questions_text += f"  {opt['code']}: {opt['label']}\n"

    # Format demographics for display
    demo_text = "\n".join([f"- {k.title()}: {v}" for k, v in demographics.items() if v != 'Unknown'])
    
    user_prompt = f"""Your demographic information:
{demo_text}

Your psychological profile:
{json.dumps(profile, indent=2)}

Your narrative:
{narrative}

Your pre-existing knowledge:
{json.dumps(pre_knowledge, indent=2)}

Information you found through search:
{json.dumps(search_results, indent=2)}

Additional guidance on uncertainty:

In real surveys, some people answer "not sure" or "don't know," but this is relatively uncommon.

As a default, you should express a leaning, impression, or tendency rather than saying "not sure."

Only use an explicit "not sure" if:
- the topic is something you genuinely would not have thought about before, AND
- you have no intuitive reaction or leaning at all.

If you do express uncertainty, do so briefly and naturally, and avoid over-explaining it.
Do not default to uncertainty as a safe or neutral answer.

Now answer these questions:
{questions_text}

For each question, provide your response in JSON format with ALL 8 questions:
{{
    "venezuela_q1": {{
        "value": <option code>,
        "label": "<option label>",
        "confidence": "high | medium | low",
        "reasoning": "brief explanation",
        "influenced_by_search": true/false
    }},
    "venezuela_q2": {{ ... }},
    "venezuela_q3": {{ ... }},
    "venezuela_q4": {{ ... }},
    "venezuela_q5": {{ ... }},
    "venezuela_q6": {{ ... }},
    "venezuela_q7": {{ ... }},
    "venezuela_q8": {{ ... }}
}}
"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]
    
    response = client.chat.completions.create(
        model=model_name,
        messages=messages,
        max_tokens=4000,
        temperature=0.7,
    )
    
    content = response.choices[0].message.content
    try:
        result = json_repair.loads(content)
        if isinstance(result, str):
            result = json.loads(result)
        return result
    except Exception as e:
        print(f"Warning: Failed to parse step3 response: {e}")
        print(f"Raw content: {content[:200]}...")
        # Return default structure for all 8 questions
        default_answer = {
            "value": 3,
            "label": "Not sure",
            "confidence": "low",
            "reasoning": "Error parsing response",
            "influenced_by_search": False
        }
        return {f"venezuela_q{i}": default_answer.copy() for i in range(1, 9)}


def run_venezuela_study(case_id, platform="reddit", vllm_url=None, model_name=None, search_backend_name="duckduckgo"):
    """Run the three-step Venezuela information search study with vLLM."""
    
    print(f"\n{'='*80}")
    print(f"VENEZUELA INFORMATION SEARCH STUDY (vLLM) - Case {case_id}")
    print(f"{'='*80}\n")
    
    # Load persona
    print(f"Loading persona {case_id} from {platform}...")
    persona = load_persona(case_id, platform)
    if not persona:
        return
    
    # Initialize vLLM client
    print(f"Connecting to vLLM at {vllm_url or os.getenv('VLLM_BASE_URL', 'http://localhost:8000/v1')}...")
    client = create_vllm_client(base_url=vllm_url)
    
    # If model name not specified, try to get from vLLM
    if not model_name:
        try:
            models = client.models.list()
            model_name = models.data[0].id if models.data else "default"
            print(f"Using model: {model_name}")
        except Exception as e:
            print(f"Warning: Could not get model list: {e}")
            model_name = "default"
    
    # Initialize search backend
    print(f"Using search backend: {search_backend_name}")
    try:
        search_backend = get_search_backend(search_backend_name)
    except Exception as e:
        print(f"Error initializing search backend: {e}")
        return
    
    # Step 1: Pre-existing knowledge
    print("\n" + "-"*80)
    print("STEP 1: What do you know about Venezuela situation?")
    print("-"*80)
    
    pre_knowledge = step1_ask_pre_knowledge(
        client,
        model_name,
        persona.get("demographics", {}),
        persona["profile"], 
        persona["narrative"]
    )
    
    print(f"\nKnowledge level: {pre_knowledge.get('knowledge_level')}")
    print(f"What they know: {pre_knowledge.get('what_you_know')}")
    print(f"Source: {pre_knowledge.get('source_of_knowledge')}")
    print(f"Existing opinion: {pre_knowledge.get('existing_opinion')}")
    
    # Step 2: Information search
    print("\n" + "-"*80)
    print("STEP 2: Searching for information...")
    print("-"*80)
    
    search_results = step2_information_search(
        client,
        model_name,
        persona.get("demographics", {}),
        persona["profile"],
        persona["narrative"],
        pre_knowledge,
        search_backend
    )
    
    print(f"\nSearch queries: {search_results.get('search_queries')}")
    print(f"Sources found: {search_results.get('sources_consulted')}")
    key_info = search_results.get('key_information', '')
    print(f"\nKey information learned:")
    print(f"  {key_info[:500] if isinstance(key_info, str) else key_info}...")
    
    # Step 3: Answer questions
    print("\n" + "-"*80)
    print("STEP 3: Answering Venezuela questions")
    print("-"*80)
    
    answers = step3_answer_questions(
        client,
        model_name,
        persona.get("demographics", {}),
        persona["profile"],
        persona["narrative"],
        pre_knowledge,
        search_results
    )
    
    for q_id, answer in answers.items():
        if q_id in VENEZUELA_QUESTIONS:
            question_text = VENEZUELA_QUESTIONS[q_id]["question"]
            print(f"\n{question_text}")
            print(f"  Answer: {answer.get('label')}")
            print(f"  Confidence: {answer.get('confidence')}")
            print(f"  Influenced by search: {answer.get('influenced_by_search')}")
    
    # Save results
    output_dir = Path("venezuela_study_results_vllm")
    output_dir.mkdir(exist_ok=True)
    
    output_file = output_dir / f"case_{case_id}_{platform}_vllm.json"
    
    results = {
        "case_id": case_id,
        "platform": platform,
        "model": model_name,
        "search_backend": search_backend_name,
        "demographics": persona.get("demographics", {}),
        "step1_pre_knowledge": pre_knowledge,
        "step2_search_results": search_results,
        "step3_answers": answers,
        "profile_summary": {
            "has_big5": "personality_big5" in persona["profile"],
            "has_values": "values_and_identities" in persona["profile"],
            "has_worldbeliefs": "primal_world_beliefs" in persona["profile"]
        }
    }
    
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n{'='*80}")
    print(f"Results saved to: {output_file}")
    print(f"{'='*80}\n")


def main():
    parser = argparse.ArgumentParser(
        description="Test information search with Venezuela questions (vLLM version)"
    )
    parser.add_argument("case_id", type=int, nargs='?', default=None,
                       help="Case ID to test (optional if using --all)")
    parser.add_argument("--platform", default="reddit", choices=["reddit", "twitter"],
                       help="Platform (default: reddit)")
    parser.add_argument("--all", action="store_true",
                       help="Run on all cases from the platform")
    parser.add_argument("--num-cases", type=int, default=-1,
                       help="Number of cases to run (default: all)")
    
    # vLLM specific arguments
    parser.add_argument("--vllm-url", type=str, default=None,
                       help="vLLM server URL (default: http://localhost:8000/v1 or VLLM_BASE_URL env)")
    parser.add_argument("--model", type=str, default=None,
                       help="Model name to use (default: auto-detect from vLLM)")
    
    # Search backend arguments
    parser.add_argument("--search-backend", type=str, default="tavily",
                       choices=["tavily", "serpapi", "duckduckgo", "ddg", "google", "bing", "brave", "yahoo", "auto"],
                       help="Search backend to use (default: duckduckgo). "
                            "tavily/serpapi require API keys. "
                            "Others use ddgs library (free).")
    
    args = parser.parse_args()
    
    if args.all:
        # Run on all cases
        exp_dir = Path(f"experiments/experiment_{args.platform}")
        if not exp_dir.exists():
            print(f"Error: Experiment directory {exp_dir} does not exist")
            return
        
        # Get all persona files
        persona_files = sorted(exp_dir.glob("user_*_results.json"))
        
        if args.num_cases > 0:
            persona_files = persona_files[:args.num_cases]
        
        print(f"\n{'='*80}")
        print(f"Running Venezuela study on {len(persona_files)} cases from {args.platform}")
        print(f"vLLM URL: {args.vllm_url or os.getenv('VLLM_BASE_URL', 'http://localhost:8000/v1')}")
        print(f"Search backend: {args.search_backend}")
        print(f"{'='*80}\n")
        
        for idx, persona_file in enumerate(persona_files, 1):
            # Extract case_id from filename
            filename = persona_file.stem
            case_id_str = filename.replace("user_", "").replace("_results", "")
            
            try:
                case_id = int(float(case_id_str))
                print(f"\n[{idx}/{len(persona_files)}] Processing case {case_id}")
                run_venezuela_study(
                    case_id, 
                    args.platform,
                    vllm_url=args.vllm_url,
                    model_name=args.model,
                    search_backend_name=args.search_backend
                )
            except Exception as e:
                print(f"Error processing case {case_id_str}: {e}")
                import traceback
                traceback.print_exc()
                continue
    else:
        if args.case_id is None:
            print("Error: Please provide a case_id or use --all flag")
            return
        
        run_venezuela_study(
            args.case_id, 
            args.platform,
            vllm_url=args.vllm_url,
            model_name=args.model,
            search_backend_name=args.search_backend
        )


if __name__ == "__main__":
    main()
