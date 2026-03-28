"""
External Survey Inference: Use existing personas to answer external survey questions
With optional information search simulation for filter bubble demonstration
"""

import json
import os
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional
import argparse

from src.llm_client import LLMClient
from src.external_survey import QUESTIONS

from dotenv import load_dotenv
load_dotenv()

def load_persona(persona_file: Path) -> Optional[Dict[str, Any]]:
    """
    Load a persona from a JSON file.
    
    Args:
        persona_file: Path to the persona JSON file
        
    Returns:
        Dictionary containing profile and narrative, or None if loading fails
    """
    try:
        with open(persona_file, 'r') as f:
            data = json.load(f)
        return {
            "profile": data.get("profile", {}),
            "narrative": data.get("narrative", ""),
            "case_id": data.get("case_id")
        }
    except Exception as e:
        print(f"Error loading {persona_file}: {e}")
        return None


def format_external_questions() -> str:
    """
    Format external survey questions into a text prompt.
    
    Returns:
        Formatted question text
    """
    lines = []
    
    for q in QUESTIONS:
        question_id = q.get("question_id")
        
        # Handle battery questions (multiple items with same response scale)
        if q.get("battery"):
            lines.append(f"\n{question_id} - {q['question_text']}")
            lines.append("\nResponse options:")
            for opt in q["response_categories"]:
                lines.append(f"  {opt['code']}: {opt['label']}")
            
            lines.append("\nItems:")
            for item in q["items"]:
                item_id = item["item_id"]
                full_id = f"{question_id}_{item_id}"
                lines.append(f"  {full_id}: {item['item_text']}")
        else:
            # Single question
            lines.append(f"\n{question_id}: {q['question_text']}")
            lines.append("Response options:")
            for opt in q["options"]:
                lines.append(f"  {opt['code']}: {opt['label']}")
    
    return "\n".join(lines)


def create_inference_prompt(profile: Dict[str, Any], narrative: str, enable_information_search: bool = False) -> List[Dict[str, str]]:
    """
    Create prompt for external survey inference.
    
    Args:
        profile: Persona profile dictionary
        narrative: Persona narrative text
        enable_information_search: Whether to enable information search simulation
        
    Returns:
        List of message dictionaries for LLM
    """
    
    if enable_information_search:
        system_prompt = """You are responding as a real person situated in a specific context.

You have access to web search capability. Use it to gather real information when answering questions.

This is a TWO-STAGE survey process to simulate realistic opinion formation:

STAGE 1 - INITIAL OPINION:
- First, answer each question based ONLY on your existing profile, narrative, and values
- Document your pre-existing knowledge and initial opinions
- Mark questions where you feel uncertain or lack information

STAGE 2 - INFORMATION SEARCH (if uncertain):
- For questions where you marked uncertainty, USE WEB SEARCH to find information
- Based on your profile characteristics (political views, values, demographics), search sources you would naturally consult
- Example search queries based on persona:
  * Conservative persona: "Fox News [topic]", "Newsmax [topic]", "Daily Wire [topic]"
  * Liberal persona: "New York Times [topic]", "CNN [topic]", "MSNBC [topic]"
  * Moderate persona: "Reuters [topic]", "NPR [topic]", "BBC [topic]"
- Actually read the real articles via web search
- Update your opinion based on the actual information found

Output format for EACH question:
{
    "QUESTION_ID": {
        "initial_response": {
            "value": <selected response code>,
            "label": "<response label>",
            "confidence": "high | medium | low",
            "reasoning": "Your initial reasoning based on existing knowledge"
        },
        "information_search": {
            "searched": true/false,
            "sources_consulted": ["Actual sources found via web search"],
            "key_information": "Summary of what you actually learned from web search",
            "source_reasoning": "Why you searched these sources based on your profile"
        },
        "final_response": {
            "value": <selected response code>,
            "label": "<response label>",
            "confidence": "high | medium | low",
            "reasoning": "Final reasoning after reading real web search results",
            "opinion_changed": true/false
        }
    }
}

IMPORTANT: 
- USE WEB SEARCH - this is real, not simulated
- Choose search queries that reflect your profile characteristics:
  * Political ideology influences which sources to prioritize
  * Age and demographics may influence source preferences
  * Values and worldviews shape what sources you trust
- Document the ACTUAL sources you found and what they said
- Update opinions based on REAL information, not assumptions

Examples of search queries:
- Conservative: "Fox News 2024 election", "Newsmax immigration policy"
- Liberal: "New York Times climate change", "CNN healthcare reform"
- Younger personas: Include social media, online news sites
- Older personas: Traditional news outlets
"""
    else:
        system_prompt = """You are responding as a real person situated in a specific context.

Base your answers only on the information provided in the profile, narrative, and question context. Do not rely on any external knowledge, general facts, societal norms, or previously held beliefs beyond what is explicitly given.

Treat the profile as the entirety of this person's experiences, values, and understanding at the moment of response.
Answer each question as this person would, given their limited information and perspective, even if that perspective is incomplete, inconsistent, or uncertain.

Remain fully in character and respond naturally, as a human would in a real survey setting.

For each question, output your response in the following JSON format:
{
    "QUESTION_ID": {
        "value": <selected response code>,
        "label": "<response label>",
        "confidence": "high | medium | low",
        "reasoning": "Brief explanation of why this persona would choose this answer"
    }
}
"""
    
    questions_text = format_external_questions()
    
    user_prompt = f"""Here is the persona profile (JSON):
{json.dumps(profile, indent=2)}

Here is the narrative description:
{narrative}

EXTERNAL SURVEY QUESTIONS:
Answer the following questions as the persona. For each question, select the most appropriate response and provide your reasoning.

{questions_text}

Output a JSON object where each key is the question ID (for battery questions use QUESTION_ID_ITEM_ID format) and the value is an object with:
- value: the response code (integer)
- label: the response label (string)
- confidence: your confidence level ("high", "medium", or "low")
- reasoning: a brief explanation of the persona's reasoning

Use the question IDs exactly as given above.
"""
    
    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]


def infer_external_survey(
    client: LLMClient,
    profile: Dict[str, Any],
    narrative: str,
    max_retries: int = 3,
    enable_information_search: bool = False
) -> Optional[Dict[str, Any]]:
    """
    Infer external survey responses for a persona.
    
    Args:
        client: LLM client
        profile: Persona profile
        narrative: Persona narrative
        max_retries: Maximum number of retries
        enable_information_search: Enable information search simulation
        
    Returns:
        Dictionary of responses or None if failed
    """
    messages = create_inference_prompt(profile, narrative, enable_information_search)
    
    for attempt in range(max_retries):
        try:
            print(f"  Attempt {attempt + 1}/{max_retries}")
            
            response = client.generate(
                messages=messages,
                max_tokens=8192 if enable_information_search else 4096,
                json_mode=True,
                enable_search=enable_information_search  # Enable real web search when simulating information search
            )
            
            # Parse JSON response
            responses = json.loads(response)
            
            # Basic validation: check if we have responses
            if not responses or not isinstance(responses, dict):
                print(f"  Invalid response format, retrying...")
                continue
            
            print(f"  ✅ Successfully generated {len(responses)} responses")
            return responses
            
        except json.JSONDecodeError as e:
            print(f"  JSON decode error: {e}, retrying...")
            continue
        except Exception as e:
            print(f"  Error: {e}, retrying...")
            continue
    
    print(f"  ❌ Failed after {max_retries} attempts")
    return None


def run_external_survey_inference(
    platform: str = "reddit",
    case_ids: Optional[List[int]] = None,
    num_users: int = -1,
    provider: str = "openai",
    model: str = "gpt-4o-mini",
    max_retries: int = 3,
    enable_information_search: bool = False
):
    """
    Run external survey inference on existing personas.
    
    Args:
        platform: Platform to use (reddit or twitter)
        case_ids: Specific case IDs to process
        num_users: Number of users to process (-1 for all)
        provider: LLM provider
        model: Model name
        max_retries: Maximum retries per user
        enable_information_search: Enable information search simulation to demonstrate filter bubbles
    """
    # Setup paths
    exp_dir = Path(f"experiments/experiment_{platform}")
    if not exp_dir.exists():
        print(f"Error: Experiment directory {exp_dir} does not exist")
        return
    
    # Create output directory
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    suffix = "_with_search" if enable_information_search else ""
    output_dir = Path("external_survey_results") / f"survey_{platform}_{timestamp}{suffix}"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"Output directory: {output_dir}")
    print(f"Information search: {'ENABLED' if enable_information_search else 'DISABLED'}")
    
    # Get persona files
    persona_files = sorted(exp_dir.glob("user_*_results.json"))
    
    if case_ids:
        # Filter by case IDs
        persona_files = [f for f in persona_files 
                        if any(f"user_{int(cid)}_results.json" == f.name or 
                              f"user_{float(cid)}_results.json" == f.name 
                              for cid in case_ids)]
    
    if num_users > 0:
        persona_files = persona_files[:num_users]
    
    print(f"Processing {len(persona_files)} personas from {platform}")
    
    # Initialize LLM client
    client = LLMClient(provider=provider, model=model)
    
    # Process each persona
    results_summary = {
        "timestamp": timestamp,
        "platform": platform,
        "information_search_enabled": enable_information_search,
        "num_processed": 0,
        "num_failed": 0,
        "results": []
    }
    
    for idx, persona_file in enumerate(persona_files, 1):
        # Extract case_id from filename
        filename = persona_file.stem  # e.g., "user_1234_results"
        case_id_str = filename.replace("user_", "").replace("_results", "")
        
        print(f"\n[{idx}/{len(persona_files)}] Processing {filename} (case_id: {case_id_str})")
        
        # Load persona
        persona = load_persona(persona_file)
        if not persona:
            results_summary["num_failed"] += 1
            continue
        
        # Infer responses
        responses = infer_external_survey(
            client=client,
            profile=persona["profile"],
            narrative=persona["narrative"],
            max_retries=max_retries,
            enable_information_search=enable_information_search
        )
        
        if responses:
            # Save individual result
            result_data = {
                "case_id": case_id_str,
                "platform": platform,
                "information_search_enabled": enable_information_search,
                "responses": responses,
                "profile_summary": {
                    "has_big5": "personality_big5" in persona["profile"],
                    "has_worldbeliefs": "primal_world_beliefs" in persona["profile"],
                    "has_values": "values_and_identities" in persona["profile"],
                }
            }
            
            # If information search enabled, analyze source patterns
            if enable_information_search:
                sources_used = []
                opinion_changes = 0
                total_searches = 0
                
                for q_id, response in responses.items():
                    if isinstance(response, dict) and "information_search" in response:
                        info_search = response["information_search"]
                        if info_search.get("searched"):
                            total_searches += 1
                            sources = info_search.get("sources_consulted", [])
                            sources_used.extend(sources)
                        
                        if response.get("final_response", {}).get("opinion_changed"):
                            opinion_changes += 1
                
                result_data["information_search_analysis"] = {
                    "total_searches": total_searches,
                    "unique_sources": list(set(sources_used)),
                    "all_sources_consulted": sources_used,
                    "opinion_changes": opinion_changes,
                    "source_frequency": {source: sources_used.count(source) for source in set(sources_used)}
                }
                
                print(f"  📊 Searches: {total_searches}, Opinion changes: {opinion_changes}")
                if sources_used:
                    print(f"  📰 Sources: {', '.join(set(sources_used))}")
            
            output_file = output_dir / f"user_{case_id_str}_external_survey.json"
            with open(output_file, 'w') as f:
                json.dump(result_data, f, indent=2)
            
            results_summary["num_processed"] += 1
            results_summary["results"].append({
                "case_id": case_id_str,
                "num_responses": len(responses),
                "file": str(output_file)
            })
        else:
            results_summary["num_failed"] += 1
    
    # Save summary
    summary_file = output_dir / "survey_summary.json"
    with open(summary_file, 'w') as f:
        json.dump(results_summary, f, indent=2)
    
    print(f"\n{'='*80}")
    print(f"SUMMARY")
    print(f"{'='*80}")
    print(f"Total personas: {len(persona_files)}")
    print(f"Successfully processed: {results_summary['num_processed']}")
    print(f"Failed: {results_summary['num_failed']}")
    print(f"Information search: {'ENABLED' if enable_information_search else 'DISABLED'}")
    print(f"Results saved to: {output_dir}")
    print(f"Summary saved to: {summary_file}")


def main():
    parser = argparse.ArgumentParser(
        description="External survey inference using existing personas",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic inference (no information search)
  python external_survey_inference_v2.py --platform reddit --num-users 10
  
  # With information search to demonstrate filter bubbles
  python external_survey_inference_v2.py --platform reddit --num-users 10 --enable-information-search
  
  # Specific case IDs with search
  python external_survey_inference_v2.py --platform reddit --case-ids 1234 5678 --enable-information-search
"""
    )
    parser.add_argument("--platform", default="reddit", choices=["reddit", "twitter"],
                       help="Platform to use")
    parser.add_argument("--case-ids", type=int, nargs="+",
                       help="Specific case IDs to process")
    parser.add_argument("--num-users", type=int, default=-1,
                       help="Number of users to process (-1 for all)")
    parser.add_argument("--provider", default="openai", choices=["openai", "anthropic", "google"],
                       help="LLM provider")
    parser.add_argument("--model", default="gpt-4o-mini",
                       help="Model name")
    parser.add_argument("--max-retries", type=int, default=3,
                       help="Max retries per user")
    parser.add_argument("--enable-information-search", action="store_true",
                       help="Enable TWO-STAGE process: (1) initial opinion, (2) information search and opinion update. "
                            "Demonstrates filter bubbles by simulating persona-specific news source selection.")
    
    args = parser.parse_args()
    
    run_external_survey_inference(
        platform=args.platform,
        case_ids=args.case_ids,
        num_users=args.num_users,
        provider=args.provider,
        model=args.model,
        max_retries=args.max_retries,
        enable_information_search=args.enable_information_search
    )


if __name__ == "__main__":
    main()
