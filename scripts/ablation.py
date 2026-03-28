"""
Ablation Study: Evaluate model performance with different persona components
Tests the contribution of each persona component to survey prediction accuracy
"""

import json
import os
import sys
import argparse
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
from collections import defaultdict
from typing import Dict, Any, Optional, List

from src.llm_client import LLMClient
from src.reasoner import infer_survey_responses
from src.survey_questions import get_question_names_by_category, SURVEY_QUESTIONS
from experiment import compare_responses, get_comparable_questions
import experiment


# Define ablation configurations
ABLATION_CONFIGS = {
    # "full": {
    #     "description": "Full persona with all components",
    #     "components": ["big5", "worldbeliefs", "values", "experiences", "opinions", "interaction"],
    # },
    # "no_big5": {
    #     "description": "Remove Big Five personality traits",
    #     "components": ["worldbeliefs", "values", "experiences", "opinions", "interaction"],
    # },
    # "no_worldbeliefs": {
    #     "description": "Remove primal world beliefs (26 dimensions)",
    #     "components": ["big5", "values", "experiences", "opinions", "interaction"],
    # },
    # "psychological_only": {
    #     "description": "Personality + world beliefs (psychological traits)",
    #     "components": ["big5", "worldbeliefs"],
    # },
    # "full_with_demographic": {
    #     "description": "Full persona (all components) + demographic information from gold standard",
    #     "components": ["big5", "worldbeliefs", "values", "experiences", "opinions", "interaction", "demographics"],
    #     "special": "use_gold_demographics_full"  # Use gold demographics with full persona
    # },
    "demographic_only": {
        "description": "Only demographic information from gold standard",
        "components": ["demographics"],
        "special": "use_gold_demographics"  # Special flag to use gold standard demographics
    },
}


def get_demographic_question_ids() -> List[str]:
    """
    Get the list of demographic question IDs from the survey questions.
    """
    demographic_questions = get_question_names_by_category().get("demographics", [])
    return demographic_questions


def get_non_demographic_questions(question_ids: List[str]) -> List[str]:
    """
    Filter out demographic questions from the list of question IDs.
    
    Args:
        question_ids: All comparable question IDs
        
    Returns:
        List of question IDs excluding demographics
    """
    demographic_q_ids = set(get_demographic_question_ids())
    return [q for q in question_ids if q not in demographic_q_ids]


def create_minimal_demographics_profile(user_gold: pd.Series, full_profile: Dict[str, Any]) -> Dict[str, Any]:
    """
    Create a minimal persona containing ONLY key demographic information from gold standard.
    Focuses on: age, gender, race/ethnicity, income, and state.
    
    Args:
        user_gold: Gold standard Series for one user
        full_profile: Full persona profile to get context from
        
    Returns:
        Minimal profile with demographic description as a paragraph
    """
    # Key demographic question IDs to extract
    key_demographics = {
        'PPAGE': 'age',  # Age is numeric
        'PPGENDER': 'gender', 
        'PPETHM': 'race_ethnicity',
        'PPINC7': 'income',
        'PPREG4': 'state'
    }
    
    demo_info = {}
    
    for q_id, demo_type in key_demographics.items():
        if q_id in user_gold.index:
            value = user_gold[q_id]
            if pd.notna(value):
                # Age is numeric, others have labels
                if q_id == 'PPAGE':
                    demo_info[demo_type] = str(int(value))
                else:
                    question_info = SURVEY_QUESTIONS.get(q_id, {})
                    label = None
                    
                    # Get the response label
                    for resp in question_info.get("responses", []):
                        if resp.get("value") == int(value):
                            label = resp.get("label")
                            break
                    
                    if label:
                        demo_info[demo_type] = label
    
    # Format as a structured paragraph
    parts = []
    if 'age' in demo_info:
        parts.append(f"{demo_info['age']} years old")
    if 'gender' in demo_info:
        parts.append(demo_info['gender'].lower())
    if 'race_ethnicity' in demo_info:
        parts.append(demo_info['race_ethnicity'])
    if 'income' in demo_info:
        parts.append(f"household income: {demo_info['income']}")
    if 'state' in demo_info:
        parts.append(f"living in {demo_info['state']}")
    
    demographic_description = "This person is " + ", ".join(parts) + "."
    
    minimal_profile = {
        "demographics": {
            "description": demographic_description,
            "structured_data": demo_info
        }
    }
    
    return minimal_profile


def extract_component_from_profile(profile: Dict[str, Any], components: List[str]) -> Dict[str, Any]:
    """
    Extract only specified components from a full persona profile.
    
    Args:
        profile: Full UserProfile dict
        components: List of component names to keep
        
    Returns:
        Filtered profile dict with only specified components
    """
    filtered_profile = {}
    component_map = {
        "big5": "personality_big5",
        "worldbeliefs": "primal_world_beliefs",
        "values": "values_and_identities",
        "experiences": "life_experiences",
        "opinions": "opinions_and_beliefs",
        "interaction": "interaction_style",
        "demographics": "demographics",  # If available in profile
    }
    
    for component in components:
        key = component_map.get(component)
        if key and key in profile:
            filtered_profile[key] = profile[key]
    
    # Always include meta for context
    if "meta" in profile:
        filtered_profile["meta"] = profile["meta"]
    
    return filtered_profile


def format_profile_for_reasoning(profile: Dict[str, Any], config_name: str) -> str:
    """
    Format a profile (full or ablated) as a text description for reasoning.
    
    Args:
        profile: Profile dict (full or ablated)
        config_name: Name of ablation config
        
    Returns:
        Formatted text description of the persona
    """
    lines = []
    
    lines.append(f"[Profile Type: {config_name}]")
    lines.append("")
    
    # Big Five
    if "personality_big5" in profile:
        lines.append("PERSONALITY (Big Five):")
        for trait, details in profile["personality_big5"].items():
            level = details.get("approx_level", "unknown")
            confidence = details.get("confidence", "unknown")
            lines.append(f"  {trait.replace('_', ' ').title()}: {level} (confidence: {confidence})")
        lines.append("")
    
    # Primal World Beliefs
    if "primal_world_beliefs" in profile:
        lines.append("WORLD BELIEFS (Primal Dimensions):")
        for belief, details in profile["primal_world_beliefs"].items():
            value = details.get("value", "unknown")
            confidence = details.get("confidence", "unknown")
            lines.append(f"  {belief.replace('_', ' ').title()}: {value} (confidence: {confidence})")
        lines.append("")
    
    # Values and Identities
    if "values_and_identities" in profile:
        lines.append("VALUES AND IDENTITIES:")
        if "salient_identities" in profile["values_and_identities"]:
            lines.append("  Identities:")
            for identity in profile["values_and_identities"]["salient_identities"][:3]:  # Limit to 3
                lines.append(f"    - {identity.get('identity', 'unknown')}")
        if "core_values" in profile["values_and_identities"]:
            lines.append("  Values:")
            for value in profile["values_and_identities"]["core_values"][:3]:  # Limit to 3
                lines.append(f"    - {value.get('value_label', 'unknown')}")
        lines.append("")
    
    # Life Experiences
    if "life_experiences" in profile:
        lines.append("LIFE EXPERIENCES:")
        for category in ["education_and_work", "family_and_relationships", "turning_points_or_themes"]:
            if category in profile["life_experiences"]:
                lines.append(f"  {category.replace('_', ' ').title()}:")
                for exp in profile["life_experiences"][category][:2]:  # Limit to 2
                    summary = exp.get("summary", "unknown")
                    lines.append(f"    - {summary}")
        lines.append("")
    
    # Opinions and Beliefs
    if "opinions_and_beliefs" in profile:
        lines.append("OPINIONS AND BELIEFS:")
        for category in ["politics_and_society", "work_and_career", "technology_and_social_media"]:
            if category in profile["opinions_and_beliefs"]:
                lines.append(f"  {category.replace('_', ' ').title()}:")
                for opinion in profile["opinions_and_beliefs"][category][:2]:  # Limit to 2
                    stance = opinion.get("stance_summary", "unknown")
                    lines.append(f"    - {stance}")
        lines.append("")
    
    # Interaction Style
    if "interaction_style" in profile:
        lines.append("INTERACTION STYLE:")
        for style, details in profile["interaction_style"].items():
            value = details.get("value", "unknown") if isinstance(details, dict) else str(details)
            lines.append(f"  {style.replace('_', ' ').title()}: {value}")
        lines.append("")
    
    # Demographics (if included)
    if "demographics" in profile:
        lines.append("DEMOGRAPHICS:")
        if isinstance(profile["demographics"], dict):
            if "description" in profile["demographics"]:
                lines.append(f"  {profile['demographics']['description']}")
            else:
                # Fallback for old format
                for key, value in profile["demographics"].items():
                    if key != "structured_data":
                        lines.append(f"  {key}: {value}")
        lines.append("")
    
    return "\n".join(lines)


def run_ablation_study(
    case_ids: Optional[List[int]] = None,
    num_users: int = -1,
    platform: str = "twitter",
    configs_to_test: Optional[List[str]] = None,
    max_retries: int = 3,
    batch_size: int = 20,
    provider: str = "openai",
    model: str = "gpt-5-mini",
    vllm_url: Optional[str] = None,
    save_prompts: bool = True,
):
    """
    Run ablation study on specified users and configurations.
    
    Args:
        case_ids: Specific case IDs to test (if None, use num_users)
        num_users: Number of users to test (-1 for all)
        platform: Data platform (reddit, twitter, combined)
        configs_to_test: List of ablation config names (if None, test all)
        max_retries: Max retries for LLM calls
        batch_size: Batch size for survey inference
        provider: LLM provider (openai, anthropic, google, vllm)
        model: Model name
        vllm_url: vLLM server URL (only used if provider=vllm)
        save_prompts: Whether to save prompts in results
    """
    
    # Load data
    print(f"Loading {platform} data...")
    data_path = "data"
    social_media_df = experiment.load_social_media_data(data_path, platform)
    gold_standard = experiment.load_gold_standard_data(data_path)
    
    # Get comparable question IDs (excluding demographics)
    all_question_ids = get_comparable_questions(gold_standard)
    demo_question_ids = [
    'E104_FREELANC', 'E104_INTERN', 'E104_RET', 'E104_STAYHOM', 'E104_STUD', 
    'E140', 'MilVet_1', 'MilVet_2', 'MilVet_3', 'PPEDUC5', 'PPEDUCAT', 
    'PPEMPLOY', 'PPETHM', 'PPGENDER', 'PPHHSIZE', 'PPHOUSE4', 'PPINC7', 
    'PPKID017', 'PPMARIT5', 'PPREG4', 'PPRENT', 'PPT18OV', 'partyid7', 'ppcm0160', 'ppcm1301', 'ppfsasset', 'ppp20197', 
    'pppa1648', "XPPHISCAL"
    ]
    question_ids = [q for q in all_question_ids if q not in demo_question_ids]
    print(f"Using {len(question_ids)} comparable survey questions (excluding {len(all_question_ids) - len(question_ids)} demographics)")
    print(f"Demographic questions excluded: {demo_question_ids}")
    
    # Get user case IDs
    if case_ids:
        users_to_process = case_ids
    else:
        users_to_process = social_media_df["case_id"].unique().tolist()
        if num_users > 0:
            users_to_process = users_to_process[:num_users]
    
    print(f"Processing {len(users_to_process)} users")
    print(f"Ablation configs: {configs_to_test or list(ABLATION_CONFIGS.keys())}")
    
    # Create output directory with platform, provider, and model info
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    # Determine provider suffix
    provider_suffix = provider
    if provider == "vllm" and vllm_url:
        provider_suffix = f"vllm_{model.replace('/', '_')}"
    
    folder_name = f"ablation_{timestamp}_{platform}_{provider_suffix}_{model.replace('/', '_')}"
    output_dir = Path("ablation_results") / folder_name
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Initialize results storage
    all_results = {
        "timestamp": timestamp,
        "platform": platform,
        "provider": provider,
        "model": model,
        "vllm_url": vllm_url if provider == "vllm" else None,
        "num_users": len(users_to_process),
        "configs_tested": configs_to_test or list(ABLATION_CONFIGS.keys()),
        "results_by_config": {},
    }
    
    # Initialize detailed results storage (for per-case analysis)
    detailed_results = {}
    
    configs = configs_to_test or list(ABLATION_CONFIGS.keys())
    
    for config_name in configs:
        if config_name not in ABLATION_CONFIGS:
            print(f"Warning: Unknown config {config_name}, skipping")
            continue
        
        config = ABLATION_CONFIGS[config_name]
        print(f"\n{'='*80}")
        print(f"Testing: {config_name} - {config['description']}")
        print(f"{'='*80}")
        
        config_results = {
            "description": config["description"],
            "components": config["components"],
            "per_user": [],
            "summary": {},
        }
        
        # Store detailed per-case data for this config
        config_case_details = []
        
        accuracy_scores = []
        offby1_scores = []
        failed_users = []
        
        for idx, case_id in enumerate(users_to_process, 1):
            user_data = social_media_df[social_media_df["case_id"] == case_id]
            if user_data.empty:
                print(f"  [{idx}/{len(users_to_process)}] Case {case_id}: NOT FOUND")
                continue
            
            # Load full persona from previous experiment results
            # Use platform-specific experiment directory
            persona_file = None
            exp_dir = Path(f"/home/maolee/projects/user-persona/experiments/experiment_{platform}")
            
            if exp_dir.exists():
                candidate = exp_dir / f"user_{int(case_id)}_results.json"
                if candidate.exists():
                    persona_file = candidate
            
            if not persona_file or not persona_file.exists():
                print(f"  [{idx}/{len(users_to_process)}] Case {case_id}: No persona found")
                failed_users.append(case_id)
                continue
            
            try:
                with open(persona_file, 'r') as f:
                    persona_data = json.load(f)
                profile = persona_data.get("profile", {})
                narrative = persona_data.get("narrative", "")
            except Exception as e:
                print(f"  [{idx}/{len(users_to_process)}] Case {case_id}: Error loading persona: {e}")
                failed_users.append(case_id)
                continue
            
            # Extract ablated components
            ablated_profile = extract_component_from_profile(profile, config["components"])
            
            # Get gold standard for this user
            user_gold_df = gold_standard[gold_standard["case_id"] == case_id]
            if user_gold_df.empty:
                print(f"  [{idx}/{len(users_to_process)}] Case {case_id}: No gold standard")
                failed_users.append(case_id)
                continue
            
            # Convert DataFrame row to Series
            user_gold = user_gold_df.iloc[0]
            
            try:
                # Special handling for demographic_only: use gold standard demographics
                if config.get("special") == "use_gold_demographics":
                    # Create minimal profile with ONLY demographics from gold standard
                    ablated_profile = create_minimal_demographics_profile(user_gold, profile)
                    # Use empty narrative for demographic-only
                    narrative = ""
                elif config.get("special") == "use_gold_demographics_full":
                    # Use full persona but replace demographics with gold standard demographics
                    ablated_profile = extract_component_from_profile(profile, config["components"])
                    # Replace the demographics with gold standard demographics
                    gold_demographics = create_minimal_demographics_profile(user_gold, profile)
                    ablated_profile["demographics"] = gold_demographics["demographics"]
                    # Keep the narrative as is for full persona
                
                # Format profile and narrative as prompt (for recording purposes)
                if save_prompts:
                    profile_prompt = format_profile_for_reasoning(ablated_profile, config_name)
                    request_prompt = f"Narrative:\n{narrative}\n\nPlease answer the survey questions based on this persona."
                
                # Run inference with ablated profile - only infer NON-DEMOGRAPHIC questions
                print(f"  [{idx}/{len(users_to_process)}] Case {case_id}: Inferring with {ablated_profile}...")
                # Create client with vllm support
                client_kwargs = {"provider": provider, "model": model}
                if provider == "vllm" and vllm_url:
                    client_kwargs["base_url"] = vllm_url
                survey_responses, raw_interactions = infer_survey_responses(
                    client=LLMClient(**client_kwargs),
                    profile=ablated_profile,
                    narrative=narrative,
                    question_ids=question_ids,  # Only infer the 56 non-demographic questions
                    batch_size=batch_size,
                    max_retries=max_retries,
                )
                
                # Compare with gold standard (using the same 56 questions)
                comparison = compare_responses(
                    inferred=survey_responses,
                    gold_standard=user_gold,
                    question_ids=question_ids
                )
                
                accuracy = comparison["accuracy"]
                offby1 = comparison["off_by_one_rate"]
                
                accuracy_scores.append(accuracy)
                offby1_scores.append(offby1)
                
                user_result = {
                    "case_id": case_id,
                    "accuracy": accuracy,
                    "off_by_one_rate": offby1,
                }
                config_results["per_user"].append(user_result)
                
                # Store detailed results for this case
                case_detail = {
                    "case_id": case_id,
                    "accuracy": accuracy,
                    "off_by_one_rate": offby1,
                    "question_details": comparison.get("question_details", []),
                    "gpt_interactions": raw_interactions,  # Full request/response logs
                }
                
                if save_prompts:
                    case_detail["profile_text"] = profile_prompt
                    case_detail["request_text"] = request_prompt
                    case_detail["ablated_profile"] = ablated_profile
                
                config_case_details.append(case_detail)
                with open(output_dir / f"user_{case_id}_{config_name}_results.json", 'w') as f:
                    json.dump(case_detail, f, indent=2)
                
                print(f"  [{idx}/{len(users_to_process)}] Case {case_id}: "
                      f"Accuracy={accuracy:.1%}, Off-by-one={offby1:.1%}")
                
            except Exception as e:
                print(f"  [{idx}/{len(users_to_process)}] Case {case_id}: Inference error: {e}")
                failed_users.append(case_id)
                continue
        
        # Summarize results for this config
        if accuracy_scores:
            config_results["summary"] = {
                "mean_accuracy": float(np.mean(accuracy_scores)),
                "std_accuracy": float(np.std(accuracy_scores)),
                "mean_offby1": float(np.mean(offby1_scores)),
                "std_offby1": float(np.std(offby1_scores)),
                "num_successful": len(accuracy_scores),
                "num_failed": len(failed_users),
            }
            print(f"\n  Summary for {config_name}:")
            print(f"    Mean Accuracy: {config_results['summary']['mean_accuracy']:.1%}")
            print(f"    Std Dev: {config_results['summary']['std_accuracy']:.4f}")
            print(f"    Mean Off-by-one: {config_results['summary']['mean_offby1']:.1%}")
            print(f"    Successful: {len(accuracy_scores)}/{len(users_to_process)}")
        
        all_results["results_by_config"][config_name] = config_results
        detailed_results[config_name] = config_case_details
    
    # Save results
    results_file = output_dir / "ablation_results.json"
    with open(results_file, 'w') as f:
        json.dump(all_results, f, indent=2)
    print(f"\nResults saved to {results_file}")
    
    # Save detailed results with per-case comparisons and prompts (always save if there are results)
    if detailed_results:
        detailed_file = output_dir / "ablation_detailed_results.json"
        with open(detailed_file, 'w') as f:
            json.dump(detailed_results, f, indent=2)
        print(f"Detailed results saved to {detailed_file}")
    
    # Also save per-case results in separate files for easier access
    cases_dir = output_dir / "cases"
    if detailed_results:
        cases_dir.mkdir(exist_ok=True)
        for config_name, cases_list in detailed_results.items():
            for case_detail in cases_list:
                case_id = case_detail["case_id"]
                case_file = cases_dir / f"case_{case_id}_{config_name}.json"
                with open(case_file, 'w') as f:
                    json.dump(case_detail, f, indent=2)
        print(f"Per-case results saved to {cases_dir}/")
    
    # Generate comparison report
    generate_ablation_report(all_results, output_dir)


def generate_ablation_report(results: Dict[str, Any], output_dir: Path):
    """
    Generate a summary report comparing ablation configurations.
    """
    report_file = output_dir / "ablation_report.txt"
    
    with open(report_file, 'w') as f:
        f.write("="*80 + "\n")
        f.write("ABLATION STUDY REPORT\n")
        f.write("="*80 + "\n\n")
        
        f.write(f"Timestamp: {results['timestamp']}\n")
        f.write(f"Platform: {results['platform']}\n")
        f.write(f"Users Tested: {results['num_users']}\n\n")
        
        # Create comparison table
        f.write("CONFIGURATION COMPARISON\n")
        f.write("-"*80 + "\n")
        f.write(f"{'Config':<20} {'Accuracy':<15} {'Off-by-one':<15} {'Successful':<15}\n")
        f.write("-"*80 + "\n")
        
        for config_name in results["configs_tested"]:
            if config_name in results["results_by_config"]:
                config = results["results_by_config"][config_name]
                summary = config.get("summary", {})
                
                acc = summary.get("mean_accuracy", 0)
                offby1 = summary.get("mean_offby1", 0)
                successful = summary.get("num_successful", 0)
                
                f.write(f"{config_name:<20} {acc:>6.1%} (±{summary.get('std_accuracy', 0):.4f})  "
                       f"{offby1:>6.1%} (±{summary.get('std_offby1', 0):.4f})  "
                       f"{successful:>3}/{results['num_users']}\n")
        
        f.write("\n" + "="*80 + "\n")
        f.write("DETAILED CONFIGURATIONS\n")
        f.write("="*80 + "\n\n")
        
        for config_name in results["configs_tested"]:
            if config_name in results["results_by_config"]:
                config = results["results_by_config"][config_name]
                f.write(f"\n{config_name.upper()}\n")
                f.write(f"Description: {config['description']}\n")
                f.write(f"Components: {', '.join(config['components'])}\n")
                f.write(f"Summary: {config.get('summary', {})}\n")
    
    print(f"Report saved to {report_file}")
    
    # Also generate CSV for easy comparison
    csv_file = output_dir / "ablation_comparison.csv"
    rows = []
    for config_name in results["configs_tested"]:
        if config_name in results["results_by_config"]:
            config = results["results_by_config"][config_name]
            summary = config.get("summary", {})
            rows.append({
                "Config": config_name,
                "Description": config["description"],
                "Components": ", ".join(config["components"]),
                "Mean_Accuracy": summary.get("mean_accuracy", 0),
                "Std_Accuracy": summary.get("std_accuracy", 0),
                "Mean_OffByOne": summary.get("mean_offby1", 0),
                "Std_OffByOne": summary.get("std_offby1", 0),
                "Successful": summary.get("num_successful", 0),
                "Failed": summary.get("num_failed", 0),
            })
    
    df = pd.DataFrame(rows)
    df.to_csv(csv_file, index=False)
    print(f"CSV report saved to {csv_file}")


def main():
    parser = argparse.ArgumentParser(description="Ablation study for persona components")
    parser.add_argument("--case-ids", type=int, nargs="+", help="Specific case IDs to test")
    parser.add_argument("--num-users", type=int, default=10, help="Number of users to test (-1 for all)")
    parser.add_argument("--platform", default="reddit", choices=["reddit", "twitter", "combined"],
                       help="Data platform to use")
    parser.add_argument("--provider", default="openai", choices=["openai", "anthropic", "google", "vllm"],
                       help="LLM provider to use")
    parser.add_argument("--model", default="gpt-5-mini", help="Model name")
    parser.add_argument("--vllm-url", type=str, default=None,
                       help="vLLM server URL (only used if provider=vllm)")
    parser.add_argument("--configs", type=str, nargs="+", default=["demographic_only"],
                       help="Specific ablation configs to test")
    parser.add_argument("--max-retries", type=int, default=3, help="Max retries for LLM calls")
    parser.add_argument("--batch-size", type=int, default=20, help="Batch size for survey inference")
    parser.add_argument("--save-prompts", dest="save_prompts", action="store_true", default=True,
                       help="Save profile and request prompts in detailed results (default: True)")
    parser.add_argument("--no-save-prompts", dest="save_prompts", action="store_false",
                       help="Do not save prompts in detailed results")
    
    args = parser.parse_args()
    
    run_ablation_study(
        case_ids=args.case_ids,
        num_users=args.num_users,
        platform=args.platform,
        configs_to_test=args.configs,
        max_retries=args.max_retries,
        batch_size=args.batch_size,
        provider=args.provider,
        model=args.model,
        vllm_url=args.vllm_url,
        save_prompts=args.save_prompts,
    )


if __name__ == "__main__":
    main()
