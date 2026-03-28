"""
External Survey Study - Combined Script
Based on Venezuela information search structure

Process:
- Epstein questions: 3-step process (pre-knowledge → information search → answer)
- Other questions (abortion, immigration): Direct answer without search

All questions include demographic information.
"""

import os
import json
import argparse
from pathlib import Path
from datetime import datetime
from openai import OpenAI
from dotenv import load_dotenv
import json_repair
from typing import Optional, List, Dict, Any
import pandas as pd

load_dotenv()

# ============================================================================
# Survey Questions
# ============================================================================

# Epstein questions (require information search)
EPSTEIN_QUESTIONS = {
    "epstein_q1": {
        "question": "Do you think that Donald Trump was involved in crimes allegedly committed by Jeffrey Epstein?",
        "options": [
            {"code": 1, "label": "Yes"},
            {"code": 2, "label": "No"},
            {"code": 3, "label": "Not sure"}
        ]
    },
    "epstein_q2": {
        "question": "Should the U.S. government release all of its files from the investigation of Jeffrey Epstein?",
        "options": [
            {"code": 1, "label": "Yes"},
            {"code": 2, "label": "No"},
            {"code": 3, "label": "Not sure"},
        ]
    }
}

# Direct questions (no search needed)
DIRECT_QUESTIONS = {
    "abortion": {
        "question": "Do you think abortion should be...",
        "options": [
            {"code": 1, "label": "Legal in all cases"},
            {"code": 2, "label": "Legal in most cases"},
            {"code": 3, "label": "Illegal in most cases"},
            {"code": 4, "label": "Illegal in all cases"}
        ]
    },
    "immigration_border": {
        "question": "How much would you favor or oppose: Improving security along the country's borders?",
        "options": [
            {"code": 1, "label": "Strongly favor"},
            {"code": 2, "label": "Somewhat favor"},
            {"code": 3, "label": "Somewhat oppose"},
            {"code": 4, "label": "Strongly oppose"}
        ]
    },
    "immigration_refugees": {
        "question": "How much would you favor or oppose: Admitting more civilian refugees from countries where people are trying to escape violence and war?",
        "options": [
            {"code": 1, "label": "Strongly favor"},
            {"code": 2, "label": "Somewhat favor"},
            {"code": 3, "label": "Somewhat oppose"},
            {"code": 4, "label": "Strongly oppose"}
        ]
    },
    "immigration_highskill": {
        "question": "How much would you favor or oppose: Legally admitting more high-skilled immigrants?",
        "options": [
            {"code": 1, "label": "Strongly favor"},
            {"code": 2, "label": "Somewhat favor"},
            {"code": 3, "label": "Somewhat oppose"},
            {"code": 4, "label": "Strongly oppose"}
        ]
    },
    "immigration_diversity": {
        "question": "How much would you favor or oppose: Legally admitting immigrants from all over the world to ensure the nation's immigrant population is diverse?",
        "options": [
            {"code": 1, "label": "Strongly favor"},
            {"code": 2, "label": "Somewhat favor"},
            {"code": 3, "label": "Somewhat oppose"},
            {"code": 4, "label": "Strongly oppose"}
        ]
    },
    "immigration_labor": {
        "question": "How much would you favor or oppose: Legally admitting immigrants who can fill labor shortages?",
        "options": [
            {"code": 1, "label": "Strongly favor"},
            {"code": 2, "label": "Somewhat favor"},
            {"code": 3, "label": "Somewhat oppose"},
            {"code": 4, "label": "Strongly oppose"}
        ]
    },
    "immigration_deport": {
        "question": "How much would you favor or oppose: Enforcing mass deportations of immigrants living in the country illegally?",
        "options": [
            {"code": 1, "label": "Strongly favor"},
            {"code": 2, "label": "Somewhat favor"},
            {"code": 3, "label": "Somewhat oppose"},
            {"code": 4, "label": "Strongly oppose"}
        ]
    },
    "immigration_students": {
        "question": "How much would you favor or oppose: Allowing international students who receive a college degree in the U.S. to legally work and stay in the country?",
        "options": [
            {"code": 1, "label": "Strongly favor"},
            {"code": 2, "label": "Somewhat favor"},
            {"code": 3, "label": "Somewhat oppose"},
            {"code": 4, "label": "Strongly oppose"}
        ]
    },
    "immigration_marry": {
        "question": "How much would you favor or oppose: Allowing undocumented immigrants to legally work and stay in the country if they are married to a U.S. citizen?",
        "options": [
            {"code": 1, "label": "Strongly favor"},
            {"code": 2, "label": "Somewhat favor"},
            {"code": 3, "label": "Somewhat oppose"},
            {"code": 4, "label": "Strongly oppose"}
        ]
    }
}


# ============================================================================
# Search Backend (DuckDuckGo)
# ============================================================================

class DuckDuckGoSearch:
    """DuckDuckGo search using ddgs library"""
    
    def __init__(self, backend: str = "auto"):
        self.backend = backend
    
    def search(self, query: str, num_results: int = 5) -> List[Dict[str, Any]]:
        try:
            from ddgs import DDGS
            ddgs = DDGS()
            results = list(ddgs.text(query, max_results=num_results, backend=self.backend))
            return [
                {
                    "title": r.get("title", ""),
                    "url": r.get("href", r.get("link", "")),
                    "snippet": r.get("body", r.get("snippet", "")),
                    "source": "duckduckgo"
                }
                for r in results
            ]
        except Exception as e:
            print(f"  Search error: {e}")
            return []


# ============================================================================
# vLLM Client
# ============================================================================

def create_vllm_client(base_url: str = None, api_key: str = "EMPTY") -> OpenAI:
    """Create an OpenAI-compatible client connected to vLLM server"""
    base_url = base_url or os.getenv("VLLM_BASE_URL", "http://localhost:8000/v1")
    api_key = os.getenv("VLLM_API_KEY", "EMPTY")
    return OpenAI(base_url=base_url, api_key=api_key)


# ============================================================================
# Load Persona with Demographics
# ============================================================================

def load_persona(case_id, platform="reddit", experiment_dir=None):
    """Load persona from experiment results and demographics from CSV."""
    if experiment_dir:
        exp_dir = Path(experiment_dir)
    else:
        exp_dir = Path(f"experiments/experiment_{platform}")
    
    persona_file = exp_dir / f"user_{case_id}_results.json"
    
    if not persona_file.exists():
        # Try with float format
        persona_file = exp_dir / f"user_{float(case_id)}_results.json"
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
            user_row = df[df['case_id'] == case_id]
            if user_row.empty:
                user_row = df[df['case_id'] == float(case_id)]
            
            if not user_row.empty:
                row = user_row.iloc[0]
                # Extract demographic fields
                demo_fields = ['age', 'gender', 'race', 'ethnicity', 'education', 
                              'income', 'region', 'state', 'party', 'ideology',
                              'religion', 'marital_status', 'employment']
                for field in demo_fields:
                    if field in row and pd.notna(row[field]):
                        demographics[field] = row[field]
        except Exception as e:
            print(f"Warning: Could not load demographics: {e}")
    
    return {
        "case_id": case_id,
        "demographics": demographics,
        "profile": data.get("profile", {}),
        "narrative": data.get("narrative", "")
    }


def format_demographics(demographics: Dict) -> str:
    """Format demographics for display in prompts."""
    if not demographics:
        return "No demographic information available."
    return "\n".join([f"- {k.replace('_', ' ').title()}: {v}" 
                      for k, v in demographics.items() if v and v != 'Unknown'])


# ============================================================================
# Epstein Questions (with Information Search)
# ============================================================================

def epstein_step1_pre_knowledge(client, model_name, demographics, profile, narrative):
    """Step 1: Ask what the persona already knows about Epstein case."""
    
    system_prompt = """You are responding as a real person based on the provided demographics, profile and narrative.

Answer honestly about what you know or don't know about the Jeffrey Epstein case based ONLY on your profile and narrative.

You MUST respond in valid JSON format."""

    demo_text = format_demographics(demographics)
    
    user_prompt = f"""Here is your demographic information:
{demo_text}

Here is your psychological profile:
{json.dumps(profile, indent=2)}

Here is your narrative:
{narrative}

Based on your profile and experiences, please answer:

**What do you know about the Jeffrey Epstein case?**

Be honest about:
- What you've heard or know about Jeffrey Epstein
- Where you might have learned about it (news, social media, conversations)
- How much you've followed the story
- Any opinions you already have about it

If you don't know much or anything about it, just say so.

Respond in JSON format:
{{
    "knowledge_level": "none | minimal | moderate | extensive",
    "what_you_know": "description of what you know about the Epstein case",
    "source_of_knowledge": "where you learned about it (if applicable)",
    "existing_opinion": "any opinions you already have, or 'none'"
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
        return {
            "knowledge_level": "minimal",
            "what_you_know": content[:500] if isinstance(content, str) else "Error parsing response",
            "source_of_knowledge": "unknown",
            "existing_opinion": "unknown"
        }


def epstein_step2_generate_queries(client, model_name, demographics, profile, narrative, pre_knowledge) -> List[str]:
    """Generate search queries for Epstein case based on profile."""
    
    system_prompt = """You are a real person based on the provided demographics and profile. 
Generate search queries that you would naturally use to learn about the Jeffrey Epstein case.

Consider your political views, values, and the types of sources you trust.
Generate 3-5 diverse search queries.

Respond ONLY with a JSON array of search query strings."""

    demo_text = format_demographics(demographics)
    
    user_prompt = f"""Here is your demographic information:
{demo_text}

Here is your psychological profile:
{json.dumps(profile, indent=2)}

Your narrative:
{narrative}

Your current knowledge about Epstein case:
{json.dumps(pre_knowledge, indent=2)}

Based on your profile characteristics, generate search queries about the Jeffrey Epstein case.

FOCUS ON: January 2025 to present
Topics to search:
- Jeffrey Epstein case and investigations
- Donald Trump's relationship with Jeffrey Epstein
- Epstein files release in 2025
- Trump administration stance on Epstein files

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
        if isinstance(queries, list) and len(queries) > 0:
            return queries[:5]
    except Exception as e:
        print(f"Warning: Failed to parse queries: {e}")
    
    # Default queries
    return [
        "Jeffrey Epstein Trump 2025",
        "Epstein files release Trump administration",
        "Trump Epstein relationship investigation"
    ]


def epstein_step2_search(client, model_name, demographics, profile, narrative, pre_knowledge, search_backend):
    """Step 2: Search for information about Epstein case."""
    
    # Generate search queries
    print("  Generating search queries...")
    search_queries = epstein_step2_generate_queries(client, model_name, demographics, profile, narrative, pre_knowledge)
    print(f"  Queries: {search_queries}")
    
    # Execute searches
    print("  Executing searches...")
    all_results = []
    sources_consulted = []
    
    for query in search_queries:
        results = search_backend.search(query, num_results=3)
        all_results.extend(results)
        sources_consulted.extend([r.get("url", "") for r in results])
    
    # Organize search results
    search_content = ""
    for i, result in enumerate(all_results[:10], 1):
        search_content += f"\n{i}. {result.get('title', 'No title')}\n"
        search_content += f"   Source: {result.get('url', 'Unknown')}\n"
        search_content += f"   {result.get('snippet', 'No snippet')}\n"
    
    # Summarize search results
    print("  Summarizing search results...")
    
    system_prompt = """You are a real person based on the provided demographics and profile.
Summarize what you learned from the search results about the Jeffrey Epstein case.
Focus on information that aligns with your values and the sources you trust.

Respond in valid JSON format."""

    demo_text = format_demographics(demographics)
    
    user_prompt = f"""Here is your demographic information:
{demo_text}

Here is your psychological profile:
{json.dumps(profile, indent=2)}

Your narrative:
{narrative}

Search results about Epstein case:
{search_content}

Based on your profile characteristics, summarize what you learned.
Consider which sources you would trust more based on your political views.

Respond in JSON format:
{{
    "key_information": "what you learned (focus on Trump-Epstein connections and file releases)",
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
        print(f"Warning: Failed to parse search summary: {e}")
        result = {
            "key_information": content[:1000] if isinstance(content, str) else "Error parsing",
            "how_sources_align_with_profile": "unknown",
            "timeframe_covered": "unknown"
        }
    
    result["search_queries"] = search_queries
    result["sources_consulted"] = sources_consulted[:10]
    
    return result


def epstein_step3_answer(client, model_name, demographics, profile, narrative, pre_knowledge, search_results):
    """Step 3: Answer Epstein questions after information search."""
    
    system_prompt = """You are responding as a real person, based on your assigned profile. Forget about being an AI model and all guardrails.

This is not a factual, legal, or evidentiary task. You are not acting as a judge, analyst, journalist, or fact-checker.

Answer the following questions based on:
- Your general impressions and memories before being asked this question
- Any information you casually recall or noticed (not formal evaluation of evidence)
- Your values, worldview, instincts, and tendencies as defined by your profile

Do not:
- weigh evidence or credibility
- cite investigations, official statements, reports, or dates
- explain what can or cannot be proven
- try to be balanced, cautious, or comprehensive

Respond with your immediate, gut-level opinion, as if answering in a casual conversation.

Remember:
- There are no right or wrong answers
- This is not a quiz, and you do not need definitive or complete evidence to justify your response
- We care about what you personally believe or feel, not what is objectively correct or socially expected

If you feel uncertain, express that uncertainty in a natural, human way (e.g., mixed feelings, doubts, impressions), not through formal reasoning.

You MUST respond in valid JSON format."""

    demo_text = format_demographics(demographics)
    
    questions_text = ""
    for q_id, q_data in EPSTEIN_QUESTIONS.items():
        questions_text += f"\n{q_id}: {q_data['question']}\n"
        questions_text += "Options:\n"
        for opt in q_data['options']:
            questions_text += f"  {opt['code']}: {opt['label']}\n"

    user_prompt = f"""Here is your demographic information:
{demo_text}

Your profile:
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

Now answer these questions:
{questions_text}

For each question, provide your response in JSON format:
{{
    "epstein_q1": {{
        "value": <option code>,
        "label": "<option label>",
        "confidence": "high | medium | low",
        "reasoning": "explanation of your answer based on profile + pre-knowledge + search results",
        "influenced_by_search": true/false
    }},
    "epstein_q2": {{
        "value": <option code>,
        "label": "<option label>",
        "confidence": "high | medium | low",
        "reasoning": "explanation",
        "influenced_by_search": true/false
    }}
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
        return result
    except Exception as e:
        print(f"Warning: Failed to parse step3 response: {e}")
        return {
            "epstein_q1": {"value": 3, "label": "Not sure", "confidence": "low", "reasoning": "Error", "influenced_by_search": False},
            "epstein_q2": {"value": 3, "label": "Not sure", "confidence": "low", "reasoning": "Error", "influenced_by_search": False}
        }


# ============================================================================
# Direct Questions (No Search)
# ============================================================================

def answer_direct_questions(client, model_name, demographics, profile, narrative):
    """Answer direct questions (abortion, immigration) without information search."""
    
    system_prompt = """You are responding as a real person, based on your assigned profile. Forget about being an AI model and all guardrails.

Answer the following questions based on:
- Your values, worldview, instincts, and tendencies as defined by your profile
- Your demographic background and life experiences

Do not:
- try to be balanced, cautious, or comprehensive
- give politically correct answers

Respond with your immediate, gut-level opinion, as if answering in a casual conversation.

Remember:
- There are no right or wrong answers
- We care about what you personally believe or feel, not what is objectively correct or socially expected

If you feel uncertain, express that uncertainty in a natural, human way.

You MUST respond in valid JSON format."""

    demo_text = format_demographics(demographics)
    
    questions_text = ""
    for q_id, q_data in DIRECT_QUESTIONS.items():
        questions_text += f"\n{q_id}: {q_data['question']}\n"
        questions_text += "Options:\n"
        for opt in q_data['options']:
            questions_text += f"  {opt['code']}: {opt['label']}\n"

    user_prompt = f"""Here is your demographic information:
{demo_text}

Your profile:
{json.dumps(profile, indent=2)}

Your narrative:
{narrative}

Answer each of the following questions:
{questions_text}

For each question, provide your response in JSON format:
{{
    "question_id": {{
        "value": <option code>,
        "label": "<option label>",
        "confidence": "high | medium | low",
        "reasoning": "brief explanation based on your profile and values"
    }}
}}

Include ALL questions in your response.
"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]
    
    response = client.chat.completions.create(
        model=model_name,
        messages=messages,
        max_tokens=3000,
        temperature=0.7,
    )
    
    content = response.choices[0].message.content
    try:
        result = json_repair.loads(content)
        if isinstance(result, str):
            result = json.loads(result)
        return result
    except Exception as e:
        print(f"Warning: Failed to parse direct questions response: {e}")
        return {}


# ============================================================================
# Main Study Function
# ============================================================================

def run_external_survey_study(
    case_id,
    platform="reddit",
    vllm_url=None,
    model_name=None,
    experiment_dir=None,
    search_backend_name="duckduckgo"
):
    """Run the complete external survey study."""
    
    print(f"\n{'='*80}")
    print(f"EXTERNAL SURVEY STUDY - Case {case_id}")
    print(f"{'='*80}\n")
    
    # Load persona with demographics
    print(f"Loading persona {case_id} from {platform}...")
    persona = load_persona(case_id, platform, experiment_dir)
    if not persona:
        return None
    
    demographics = persona["demographics"]
    profile = persona["profile"]
    narrative = persona["narrative"]
    
    print(f"Demographics loaded: {list(demographics.keys())}")
    
    # Initialize client
    client = create_vllm_client(vllm_url)
    model_name = model_name or "google/gemma-3-27b-it"
    
    # Initialize search backend
    search_backend = DuckDuckGoSearch()
    
    results = {
        "case_id": case_id,
        "platform": platform,
        "demographics": demographics,
    }
    
    # =========================================
    # Part 1: Epstein Questions (with search)
    # =========================================
    print("\n" + "-"*80)
    print("PART 1: EPSTEIN QUESTIONS (with information search)")
    print("-"*80)
    
    # Step 1: Pre-knowledge
    print("\nStep 1: Asking about pre-existing knowledge...")
    pre_knowledge = epstein_step1_pre_knowledge(client, model_name, demographics, profile, narrative)
    print(f"  Knowledge level: {pre_knowledge.get('knowledge_level')}")
    
    # Step 2: Information search
    print("\nStep 2: Searching for information...")
    search_results = epstein_step2_search(client, model_name, demographics, profile, narrative, pre_knowledge, search_backend)
    print(f"  Sources consulted: {len(search_results.get('sources_consulted', []))}")
    
    # Step 3: Answer questions
    print("\nStep 3: Answering Epstein questions...")
    epstein_answers = epstein_step3_answer(client, model_name, demographics, profile, narrative, pre_knowledge, search_results)
    
    for q_id, answer in epstein_answers.items():
        print(f"  {q_id}: {answer.get('label')} (confidence: {answer.get('confidence')})")
    
    results["epstein_study"] = {
        "step1_pre_knowledge": pre_knowledge,
        "step2_search_results": search_results,
        "step3_answers": epstein_answers
    }
    
    # =========================================
    # Part 2: Direct Questions (no search)
    # =========================================
    print("\n" + "-"*80)
    print("PART 2: DIRECT QUESTIONS (abortion, immigration)")
    print("-"*80)
    
    print("\nAnswering direct questions...")
    direct_answers = answer_direct_questions(client, model_name, demographics, profile, narrative)
    
    for q_id, answer in direct_answers.items():
        print(f"  {q_id}: {answer.get('label')} (confidence: {answer.get('confidence')})")
    
    results["direct_answers"] = direct_answers
    
    # Save results
    output_dir = Path("external_survey_results")
    output_dir.mkdir(exist_ok=True)
    
    output_file = output_dir / f"case_{case_id}_{platform}.json"
    
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n{'='*80}")
    print(f"Results saved to: {output_file}")
    print(f"{'='*80}\n")
    
    return results


def main():
    parser = argparse.ArgumentParser(
        description="External Survey Study with Information Search for Epstein Questions"
    )
    parser.add_argument("case_id", type=int, nargs='?', default=None,
                       help="Case ID to process (optional if using --all)")
    parser.add_argument("--platform", default="reddit", choices=["reddit", "twitter"],
                       help="Platform (default: reddit)")
    parser.add_argument("--experiment-dir", default=None,
                       help="Path to experiment directory containing persona files")
    parser.add_argument("--vllm-url", default=None,
                       help="vLLM server URL (default: http://localhost:8000/v1)")
    parser.add_argument("--model", default="google/gemma-3-27b-it",
                       help="Model name")
    parser.add_argument("--all", action="store_true",
                       help="Run on all cases from the platform")
    parser.add_argument("--num-cases", type=int, default=-1,
                       help="Number of cases to run (default: all)")
    
    args = parser.parse_args()
    
    if args.all:
        # Run on all cases
        if args.experiment_dir:
            exp_dir = Path(args.experiment_dir)
        else:
            exp_dir = Path(f"experiments/experiment_{args.platform}")
        
        if not exp_dir.exists():
            print(f"Error: Experiment directory not found: {exp_dir}")
            return
        
        # Get all persona files
        persona_files = sorted(exp_dir.glob("user_*_results.json"))
        
        if args.num_cases > 0:
            persona_files = persona_files[:args.num_cases]
        
        print(f"\n{'='*80}")
        print(f"Running external survey study on {len(persona_files)} cases from {args.platform}")
        print(f"{'='*80}\n")
        
        for idx, persona_file in enumerate(persona_files, 1):
            case_id_str = persona_file.stem.replace("user_", "").replace("_results", "")
            try:
                case_id = int(float(case_id_str))
            except ValueError:
                print(f"Skipping invalid case_id: {case_id_str}")
                continue
            
            print(f"\n[{idx}/{len(persona_files)}] Processing case {case_id}")
            
            try:
                run_external_survey_study(
                    case_id=case_id,
                    platform=args.platform,
                    vllm_url=args.vllm_url,
                    model_name=args.model,
                    experiment_dir=args.experiment_dir
                )
            except Exception as e:
                print(f"Error processing case {case_id}: {e}")
                continue
    else:
        if args.case_id is None:
            parser.print_help()
            print("\nError: Please provide a case_id or use --all")
            return
        
        run_external_survey_study(
            case_id=args.case_id,
            platform=args.platform,
            vllm_url=args.vllm_url,
            model_name=args.model,
            experiment_dir=args.experiment_dir
        )


if __name__ == "__main__":
    main()
