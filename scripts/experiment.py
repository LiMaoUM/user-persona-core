"""
experiment.py - Experiment script for persona-based survey inference

This script:
1. Generates personas from social media posts using the Painter module
2. Infers survey responses using the Reasoner module
3. Compares inferred responses with gold standard self-reported survey data
4. Generates accuracy metrics and detailed comparison reports
"""

import argparse
import json
import pandas as pd
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
import numpy as np
from dotenv import load_dotenv
load_dotenv()

from src.llm_client import LLMClient
from src.painter import build_user_profile_from_posts
from src.reasoner import infer_survey_responses, infer_survey_by_category
from src.survey_questions import SURVEY_QUESTIONS, get_question_names_by_category


def load_social_media_data(data_path: str, platform: str = "reddit") -> pd.DataFrame:
    """Load social media posts data.
    
    Args:
        data_path: Path to data directory
        platform: "reddit", "twitter", or "both" (concatenates posts from both platforms)
    
    Returns:
        DataFrame with case_id and profile_timeline_string columns
    """
    if platform == "both":
        # Load both platforms and concatenate posts for users in both
        reddit_path = Path(data_path) / "ipsos_reddit_user_profiles_posts.csv"
        twitter_path = Path(data_path) / "ipsos_twitter_user_profiles_posts.csv"
        
        print(f"Loading Reddit data from {reddit_path}...")
        reddit_df = pd.read_csv(reddit_path)
        print(f"Loaded {len(reddit_df)} Reddit users")
        
        print(f"Loading Twitter data from {twitter_path}...")
        twitter_df = pd.read_csv(twitter_path)
        print(f"Loaded {len(twitter_df)} Twitter users")
        
        # Find users in both datasets
        reddit_cases = set(reddit_df['case_id'].unique())
        twitter_cases = set(twitter_df['case_id'].unique())
        common_cases = reddit_cases & twitter_cases
        
        print(f"\nFound {len(common_cases)} users in both Reddit and Twitter")
        
        # Filter to only users with both platforms
        reddit_df = reddit_df[reddit_df['case_id'].isin(common_cases)].copy()
        twitter_df = twitter_df[twitter_df['case_id'].isin(common_cases)].copy()
        
        # Sort both by case_id to ensure alignment
        reddit_df = reddit_df.sort_values('case_id').reset_index(drop=True)
        twitter_df = twitter_df.sort_values('case_id').reset_index(drop=True)
        
        # Concatenate posts: Reddit first, then Twitter
        combined_df = reddit_df[['case_id']].copy()
        combined_df['profile_timeline_string'] = (
            "=== REDDIT POSTS ===\n" + reddit_df['profile_timeline_string'].astype(str) + 
            "\n\n=== TWITTER POSTS ===\n" + twitter_df['profile_timeline_string'].astype(str)
        )
        
        print(f"Combined {len(combined_df)} users with posts from both platforms")
        return combined_df
    
    elif platform == "reddit":
        file_path = Path(data_path) / "ipsos_reddit_user_profiles_posts.csv"
    elif platform == "twitter":
        file_path = Path(data_path) / "ipsos_twitter_user_profiles_posts.csv"
    else:
        raise ValueError(f"Unknown platform: {platform}. Use 'reddit', 'twitter', or 'both'")
    
    print(f"Loading social media data from {file_path}...")
    df = pd.read_csv(file_path)
    print(f"Loaded {len(df)} users")
    return df


def load_gold_standard_data(data_path: str) -> pd.DataFrame:
    """Load gold standard survey responses."""
    file_path = Path(data_path) / "ipsos_survey_data" / "ipsos_dataV2.csv"
    print(f"Loading gold standard data from {file_path}...")
    df = pd.read_csv(file_path)
    print(f"Loaded {len(df)} survey responses")
    
    # Check what the ID column is called
    print(f"Gold standard columns: {df.columns.tolist()[:10]}...")  # Show first 10 columns
    
    # Try to identify the case ID column
    possible_id_cols = ['case_id', 'caseid', 'CaseID', 'CASEID', 'respondent_id', 'id']
    id_col = None
    for col in possible_id_cols:
        if col in df.columns:
            id_col = col
            break
    
    if id_col and id_col != 'case_id':
        # Rename to standard 'case_id'
        df = df.rename(columns={id_col: 'case_id'})
        print(f"Renamed ID column '{id_col}' to 'case_id'")
    elif id_col is None:
        # If no ID column found, create one from index
        print("Warning: No case_id column found. Using row index as case_id.")
        df['case_id'] = df.index
    
    return df


def get_comparable_questions(gold_standard_df: pd.DataFrame) -> List[str]:
    """
    Identify which survey questions are available in both our question set
    and the gold standard data.
    """
    available_vars = set(gold_standard_df.columns)
    our_vars = set(SURVEY_QUESTIONS.keys())
    comparable = list(available_vars & our_vars)
    
    # Exclude non-survey columns
    exclude_cols = {'case_id', 'caseid', 'CaseID', 'CASEID', 'respondent_id', 'id', 
                    'profile_timeline_string', 'QFLAG', 'weight', 'sample_id'}
    comparable = [v for v in comparable if v not in exclude_cols]
    
    print(f"\nFound {len(comparable)} comparable survey variables")
    return comparable


def compare_responses(
    inferred: Dict[str, Dict[str, Any]],
    gold_standard: pd.Series,
    question_ids: List[str],
    use_ordinal_simplification: bool = False
) -> Dict[str, Any]:
    """
    Compare inferred survey responses with gold standard.
    
    Args:
        inferred: Dict mapping question IDs to inferred responses
        gold_standard: Series with gold standard values
        question_ids: List of question IDs to compare
        use_ordinal_simplification: Whether to simplify ordinal values for comparison
    
    Returns:
        {
            "total_questions": int,
            "answered_questions": int,
            "exact_matches": int,
            "accuracy": float,
            "off_by_one": int,
            "off_by_one_rate": float,
            "question_details": [...]
        }
    """
    from src.ordinal_mapping import simplify_ordinal_value, ORDINAL_VARIABLES
    
    results = {
        "total_questions": len(question_ids),
        "answered_questions": 0,
        "exact_matches": 0,
        "off_by_one": 0,
        "question_details": []
    }
    
    for var_name in question_ids:
        gold_value = gold_standard.get(var_name)
        
        # Skip if gold standard value is missing
        if pd.isna(gold_value):
            continue
        
        gold_value = int(gold_value)
        
        # Get gold standard label
        question_info = SURVEY_QUESTIONS.get(var_name)
        if not question_info:
            continue
        
        gold_label = None
        for resp in question_info["responses"]:
            if resp["value"] == gold_value:
                gold_label = resp["label"]
                break
        
        # Get inferred response
        inferred_resp = inferred.get(var_name)
        if not inferred_resp:
            continue
        
        results["answered_questions"] += 1
        
        inferred_value = inferred_resp.get("value")
        inferred_label = inferred_resp.get("label", "")
        confidence = inferred_resp.get("confidence", "unknown")
        reasoning = inferred_resp.get("reasoning", "")
        
        # Ensure inferred_value is scalar (not pandas Series)
        try:
            # Convert Series to scalar if necessary
            if isinstance(inferred_value, pd.Series):
                inferred_value = inferred_value.iloc[0] if len(inferred_value) > 0 else None
            elif hasattr(inferred_value, 'item'):
                inferred_value = inferred_value.item()
        except (ValueError, TypeError, AttributeError, IndexError):
            pass
        
        # Skip if inferred_value is still problematic
        if isinstance(inferred_value, pd.Series):
            continue
        
        # Apply ordinal simplification if enabled and applicable
        compare_gold = gold_value
        compare_inferred = inferred_value
        
        if use_ordinal_simplification and var_name in ORDINAL_VARIABLES:
            compare_gold = simplify_ordinal_value(var_name, gold_value)
            compare_inferred = simplify_ordinal_value(var_name, inferred_value) if inferred_value is not None else None
        
        # Ensure all values are scalar (not pandas Series)
        try:
            if isinstance(compare_gold, pd.Series):
                compare_gold = compare_gold.iloc[0] if len(compare_gold) > 0 else None
            elif hasattr(compare_gold, 'item'):
                compare_gold = compare_gold.item()
            
            if compare_inferred is not None:
                if isinstance(compare_inferred, pd.Series):
                    compare_inferred = compare_inferred.iloc[0] if len(compare_inferred) > 0 else None
                elif hasattr(compare_inferred, 'item'):
                    compare_inferred = compare_inferred.item()
            
            # Additional safety: convert to native python int if still numpy type
            compare_gold = int(compare_gold) if compare_gold is not None else None
            compare_inferred = int(compare_inferred) if compare_inferred is not None else None
        except (ValueError, TypeError, AttributeError, IndexError):
            continue
        
        # Skip if either value is still a Series
        if isinstance(compare_gold, pd.Series) or isinstance(compare_inferred, pd.Series):
            continue
        
        # Calculate match and distance
        if compare_inferred is None or compare_gold is None:
            match = False
            distance = None
        else:
            try:
                # Convert to native Python int to avoid numpy boolean issues
                compare_inferred_val = int(compare_inferred)
                compare_gold_val = int(compare_gold)
                match = (compare_inferred_val == compare_gold_val)
                distance = abs(compare_inferred_val - compare_gold_val)
            except (TypeError, ValueError):
                match = False
                distance = None
        
        if match:
            results["exact_matches"] += 1
        
        if distance == 1:
            results["off_by_one"] += 1
        
        results["question_details"].append({
            "variable": var_name,
            "question": question_info["question"],
            "gold_value": gold_value,
            "gold_label": gold_label,
            "inferred_value": inferred_value,
            "inferred_label": inferred_label,
            "compare_gold": compare_gold,
            "compare_inferred": compare_inferred,
            "match": match,
            "distance": distance,
            "confidence": confidence,
            "reasoning": reasoning,
            "is_ordinal": var_name in ORDINAL_VARIABLES,
        })
    
    # Calculate metrics
    if results["answered_questions"] > 0:
        results["accuracy"] = results["exact_matches"] / results["answered_questions"]
        results["off_by_one_rate"] = results["off_by_one"] / results["answered_questions"]
    else:
        results["accuracy"] = 0.0
        results["off_by_one_rate"] = 0.0
    
    return results


def run_experiment(
    client: LLMClient,
    social_media_df: pd.DataFrame,
    gold_standard_df: pd.DataFrame,
    question_ids: List[str],
    case_ids: Optional[List[int]] = None,
    output_dir: Path = Path("experiments"),
    batch_size: int = 20,
    max_retries: int = 3,
    provider_suffix: Optional[str] = None,
    model_name: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Run the complete experiment pipeline.
    
    Returns aggregate results across all users.
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Build folder suffix: provider and model name
    suffix_parts = []
    if provider_suffix:
        suffix_parts.append(provider_suffix)
    if model_name:
        # Replace / with _ for folder-safe name (e.g., google/gemma-3-27b-it -> gemma-3-27b-it)
        safe_model_name = model_name.split('/')[-1]  # Take last part after /
        suffix_parts.append(safe_model_name)
    
    suffix = f"_{'_'.join(suffix_parts)}" if suffix_parts else ""
    experiment_dir = output_dir / f"experiment_{timestamp}{suffix}"
    experiment_dir.mkdir(parents=True, exist_ok=True)
    
    # Select cases to process
    if case_ids:
        cases = case_ids
    else:
        cases = social_media_df['case_id'].unique().tolist()
    
    print(f"\n{'='*60}")
    print(f"Running experiment on {len(cases)} users")
    print(f"Output directory: {experiment_dir}")
    print(f"{'='*60}\n")
    
    all_results = []
    aggregate_stats = {
        "total_users": len(cases),
        "successful_users": 0,
        "failed_users": 0,
        "total_questions": 0,
        "total_answered": 0,
        "total_exact_matches": 0,
        "total_off_by_one": 0,
    }
    
    for idx, case_id in enumerate(cases, 1):
        print(f"\n[{idx}/{len(cases)}] Processing case_id: {case_id}")
        
        # Create user-specific folder
        user_dir = experiment_dir / f"user_{case_id}"
        user_dir.mkdir(parents=True, exist_ok=True)
        
        try:
            # Get user's posts
            user_data = social_media_df[social_media_df['case_id'] == case_id]
            if user_data.empty:
                print(f"  ⚠️  No social media data found for case_id {case_id}")
                aggregate_stats["failed_users"] += 1
                continue
            
            posts = user_data.iloc[0]['profile_timeline_string']
            
            # Save user's posts
            with open(user_dir / "posts.txt", 'w') as f:
                f.write(posts)
            
            # Get gold standard responses
            gold_data = gold_standard_df[gold_standard_df['case_id'] == case_id]
            if gold_data.empty:
                print(f"  ⚠️  No gold standard data found for case_id {case_id}")
                aggregate_stats["failed_users"] += 1
                continue
            
            gold_responses = gold_data.iloc[0]
            
            # Step 1: Generate persona
            print("  📝 Generating persona...")
            persona_result = build_user_profile_from_posts(
                client=client,
                posts=posts,
                max_retries=max_retries
            )
            profile = persona_result["profile_json"]
            narrative = persona_result["narrative"]
            posts_truncated = persona_result.get("posts_truncated", False)
            
            # Save persona result immediately
            with open(user_dir / "persona.json", 'w') as f:
                json.dump({
                    "profile": profile,
                    "narrative": narrative,
                    "posts_truncated": posts_truncated,
                    "raw_response": persona_result.get("raw_response", "")
                }, f, indent=2)
            
            if posts_truncated:
                print("  ⚠️  Posts were truncated due to token limit")
            
            # Step 2: Infer survey responses
            print(f"  🔮 Inferring survey responses ({len(question_ids)} questions)...")
            inferred_responses, raw_interactions = infer_survey_responses(
                client=client,
                profile=profile,
                narrative=narrative,
                question_ids=question_ids,
                batch_size=batch_size,
                max_retries=max_retries
            )
            
            # Save inferred responses immediately (even before comparison)
            with open(user_dir / "inferred_responses.json", 'w') as f:
                json.dump(inferred_responses, f, indent=2)
            
            # Save raw LLM interactions
            with open(user_dir / "raw_interactions.json", 'w') as f:
                json.dump(raw_interactions, f, indent=2)
            
            # Step 3: Compare with gold standard
            print("  📊 Comparing with gold standard...")
            comparison = compare_responses(
                inferred=inferred_responses,
                gold_standard=gold_responses,
                question_ids=question_ids
            )
            
            # Save comparison results
            with open(user_dir / "comparison.json", 'w') as f:
                json.dump(comparison, f, indent=2)
            
            # Print summary
            accuracy = comparison["accuracy"] * 100
            print(f"  ✅ Accuracy: {accuracy:.1f}% ({comparison['exact_matches']}/{comparison['answered_questions']})")
            print(f"  📈 Off-by-one: {comparison['off_by_one_rate']*100:.1f}%")
            
            # Update aggregate stats
            aggregate_stats["successful_users"] += 1
            aggregate_stats["total_questions"] += comparison["total_questions"]
            aggregate_stats["total_answered"] += comparison["answered_questions"]
            aggregate_stats["total_exact_matches"] += comparison["exact_matches"]
            aggregate_stats["total_off_by_one"] += comparison["off_by_one"]
            
            # Save individual results (combined file for backward compatibility)
            user_result = {
                "case_id": int(case_id),
                "profile": profile,
                "narrative": narrative,
                "inferred_responses": inferred_responses,
                "comparison": comparison,
                "posts_truncated": posts_truncated
            }
            
            with open(user_dir / "results.json", 'w') as f:
                json.dump(user_result, f, indent=2)
            
            all_results.append(user_result)
            
        except Exception as e:
            print(f"  ❌ Error processing case_id {case_id}: {e}")
            aggregate_stats["failed_users"] += 1
            
            # Log error in user's folder
            with open(user_dir / "error.txt", 'w') as f:
                f.write(f"Error processing case_id {case_id}\n")
                f.write(f"Timestamp: {datetime.now()}\n")
                f.write(f"Error: {str(e)}\n")
                
                import traceback
                f.write(f"\nTraceback:\n{traceback.format_exc()}")
            continue
    
    # Calculate overall metrics
    if aggregate_stats["total_answered"] > 0:
        aggregate_stats["overall_accuracy"] = aggregate_stats["total_exact_matches"] / aggregate_stats["total_answered"]
        aggregate_stats["overall_off_by_one_rate"] = aggregate_stats["total_off_by_one"] / aggregate_stats["total_answered"]
    else:
        aggregate_stats["overall_accuracy"] = 0.0
        aggregate_stats["overall_off_by_one_rate"] = 0.0
    
    # Generate summary report
    print(f"\n{'='*60}")
    print("EXPERIMENT SUMMARY")
    print(f"{'='*60}")
    print(f"Total users: {aggregate_stats['total_users']}")
    print(f"Successful: {aggregate_stats['successful_users']}")
    print(f"Failed: {aggregate_stats['failed_users']}")
    print(f"Total questions compared: {aggregate_stats['total_answered']}")
    print(f"Overall accuracy: {aggregate_stats['overall_accuracy']*100:.2f}%")
    print(f"Overall off-by-one rate: {aggregate_stats['overall_off_by_one_rate']*100:.2f}%")
    print(f"{'='*60}\n")
    
    # Save aggregate results
    summary = {
        "timestamp": timestamp,
        "aggregate_stats": aggregate_stats,
        "per_user_results": all_results
    }
    
    summary_file = experiment_dir / "experiment_summary.json"
    with open(summary_file, 'w') as f:
        json.dump(summary, f, indent=2)
    
    # Generate detailed CSV report
    generate_detailed_report(all_results, experiment_dir)
    
    return summary


def generate_detailed_report(all_results: List[Dict], output_dir: Path):
    """Generate detailed CSV reports for analysis."""
    
    if not all_results:
        print("No results to generate reports from.")
        return
    
    # Question-level accuracy report
    question_stats = {}
    
    for user_result in all_results:
        for detail in user_result["comparison"]["question_details"]:
            var = detail["variable"]
            if var not in question_stats:
                question_stats[var] = {
                    "variable": var,
                    "question": detail["question"],
                    "total_responses": 0,
                    "exact_matches": 0,
                    "off_by_one": 0,
                    "avg_distance": []
                }
            
            stats = question_stats[var]
            stats["total_responses"] += 1
            if detail["match"]:
                stats["exact_matches"] += 1
            if detail["distance"] == 1:
                stats["off_by_one"] += 1
            if detail["distance"] is not None:
                stats["avg_distance"].append(detail["distance"])
    
    # Calculate averages
    question_report = []
    for var, stats in question_stats.items():
        if stats["total_responses"] > 0:
            accuracy = stats["exact_matches"] / stats["total_responses"]
            off_by_one_rate = stats["off_by_one"] / stats["total_responses"]
            avg_dist = np.mean(stats["avg_distance"]) if stats["avg_distance"] else 0
            
            question_report.append({
                "variable": var,
                "question": stats["question"][:100],  # Truncate long questions
                "total_responses": stats["total_responses"],
                "exact_matches": stats["exact_matches"],
                "accuracy": accuracy,
                "off_by_one": stats["off_by_one"],
                "off_by_one_rate": off_by_one_rate,
                "avg_distance": avg_dist
            })
    
    question_df = pd.DataFrame(question_report)
    question_df = question_df.sort_values("accuracy", ascending=False)
    question_df.to_csv(output_dir / "question_accuracy_report.csv", index=False)
    print(f"Saved question-level report to {output_dir / 'question_accuracy_report.csv'}")
    
    # User-level accuracy report
    user_report = []
    for user_result in all_results:
        comparison = user_result["comparison"]
        user_report.append({
            "case_id": user_result["case_id"],
            "total_questions": comparison["total_questions"],
            "answered_questions": comparison["answered_questions"],
            "exact_matches": comparison["exact_matches"],
            "accuracy": comparison["accuracy"],
            "off_by_one": comparison["off_by_one"],
            "off_by_one_rate": comparison["off_by_one_rate"]
        })
    
    user_df = pd.DataFrame(user_report)
    user_df = user_df.sort_values("accuracy", ascending=False)
    user_df.to_csv(output_dir / "user_accuracy_report.csv", index=False)
    print(f"Saved user-level report to {output_dir / 'user_accuracy_report.csv'}")


def main():
    parser = argparse.ArgumentParser(description="Run persona-based survey inference experiment")
    parser.add_argument("--provider", default="openai", choices=["openai", "anthropic", "google", "vllm"])
    parser.add_argument("--model", default='gpt-5.2', help="Model name (uses provider default if not specified)")
    parser.add_argument("--base-url", default=None, help="Base URL for vLLM server (e.g., http://localhost:8000/v1)")
    parser.add_argument("--platform", default="twitter", choices=["reddit", "twitter", "both"])
    parser.add_argument("--data-path", default="data", help="Path to data directory")
    parser.add_argument("--output-dir", default="experiments", help="Output directory for results")
    parser.add_argument("--case-ids", nargs="+", type=int, help="Specific case IDs to process")
    parser.add_argument("--num-users", type=int, default=-1, help="Number of users to process. Use -1 or 0 for all users (if case-ids not specified)")
    parser.add_argument("--batch-size", type=int, default=20, help="Number of questions per LLM batch")
    parser.add_argument("--max-retries", type=int, default=3, help="Max retries for validation errors")
    parser.add_argument("--categories", nargs="+", help="Survey categories to include (e.g., voting politics health)")
    
    args = parser.parse_args()
    
    # Initialize LLM client
    client = LLMClient(provider=args.provider, model=args.model, base_url=args.base_url)
    
    # Load data
    social_media_df = load_social_media_data(args.data_path, args.platform)
    gold_standard_df = load_gold_standard_data(args.data_path)
    
    # Determine which questions to compare
    if args.categories:
        category_map = get_question_names_by_category()
        question_ids = []
        for cat in args.categories:
            if cat in category_map:
                question_ids.extend(category_map[cat])
        print(f"\nUsing {len(question_ids)} questions from categories: {args.categories}")
    else:
        question_ids = get_comparable_questions(gold_standard_df)
    
    # Select cases
    if args.case_ids:
        case_ids = args.case_ids
    else:
        # Get users with both social media and survey data
        available_cases = set(social_media_df['case_id'].unique()) & set(gold_standard_df['case_id'].unique())
        available_cases = list(available_cases)
        
        # Select number of users
        if args.num_users <= 0:
            # Process all available users
            case_ids = available_cases
            print(f"\nProcessing ALL {len(case_ids)} available users")
        else:
            # Process specified number of users
            case_ids = available_cases[:args.num_users]
            print(f"\nProcessing {len(case_ids)} users (out of {len(available_cases)} available)")
    
    print(f"Provider: {args.provider}")
    print(f"Model: {args.model or 'default'}")
    print(f"Platform: {args.platform}")
    
    # Run experiment
    results = run_experiment(
        client=client,
        social_media_df=social_media_df,
        gold_standard_df=gold_standard_df,
        question_ids=question_ids,
        case_ids=case_ids,
        output_dir=Path(args.output_dir),
        batch_size=args.batch_size,
        max_retries=args.max_retries,
        provider_suffix=args.provider,
        model_name=args.model,
    )
    
    print(f"\n✅ Experiment complete! Results saved to {args.output_dir}")


if __name__ == "__main__":
    main()