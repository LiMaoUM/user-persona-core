"""
Batch reasoning - process multiple users' survey inferences using OpenAI Batch API
Much faster than sequential API calls
"""

import json
from typing import List, Dict, Any, Optional, Tuple
from src.batch_client import BatchAPIClient
from src.schemas import SurveyResponse
from src.survey_questions import SURVEY_QUESTIONS
import logging

logger = logging.getLogger(__name__)


def build_survey_inference_prompt(profile: Dict[str, Any], narrative: str, question_ids: List[str]) -> str:
    """Build the prompt for survey inference (same as in reasoner.py)."""
    from src.painter import format_profile_text
    
    profile_text = format_profile_text(profile)
    
    # Build question context
    questions_text = "Survey Questions:\n"
    for q_id in question_ids:
        q_info = SURVEY_QUESTIONS.get(q_id, {})
        questions_text += f"\n{q_id}. {q_info.get('text', 'Unknown question')}\n"
        for resp in q_info.get("responses", []):
            questions_text += f"  {resp.get('value')}: {resp.get('label')}\n"
    
    prompt = f"""You are a survey response prediction system. Based on a user's profile, social media activity, and background, predict their responses to survey questions.

USER PROFILE:
{profile_text}

USER NARRATIVE:
{narrative}

{questions_text}

Your task: For each question, predict the most likely response based on the user profile and narrative. 

IMPORTANT: You MUST respond with a valid JSON object where keys are question IDs and values follow this structure:
{{
  "question_id": {{
    "value": <integer between 1-5 or appropriate range>,
    "label": "<exact label from options>",
    "confidence": "high|medium|low",
    "reasoning": "<brief explanation>"
  }}
}}

Respond with ONLY the JSON object, no additional text."""
    
    return prompt


def create_batch_inference_requests(users_data: List[Dict[str, Any]], 
                                   question_ids: List[str],
                                   batch_size: int = 30) -> List[List[Dict[str, str]]]:
    """
    Create batch requests for multiple users' survey inferences.
    
    Args:
        users_data: List of dicts with keys: profile, narrative, case_id
        question_ids: List of question IDs to predict
        batch_size: Questions per batch (to fit in token limit)
        
    Returns:
        List of message lists, one per user
    """
    messages_list = []
    
    for user_data in users_data:
        profile = user_data['profile']
        narrative = user_data['narrative']
        case_id = user_data['case_id']
        
        prompt = build_survey_inference_prompt(profile, narrative, question_ids)
        
        messages = [
            {
                "role": "system",
                "content": "You are a survey response prediction system that responds only with valid JSON."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
        
        messages_list.append(messages)
    
    return messages_list


def parse_batch_responses(responses: List[str], 
                         case_ids: List[str]) -> Dict[str, Tuple[Optional[Dict[str, Any]], Optional[str]]]:
    """
    Parse batch API responses.
    
    Args:
        responses: List of response strings (one per user)
        case_ids: List of case IDs corresponding to responses
        
    Returns:
        Dict mapping case_id to (parsed_response, error_message)
    """
    results = {}
    
    for case_id, response in zip(case_ids, responses):
        if response is None:
            results[case_id] = (None, "Batch API error")
            continue
        
        try:
            parsed = json.loads(response)
            results[case_id] = (parsed, None)
        except json.JSONDecodeError as e:
            results[case_id] = (None, f"JSON parse error: {str(e)}")
    
    return results


def infer_survey_responses_batch(batch_client: BatchAPIClient,
                                users_data: List[Dict[str, Any]],
                                question_ids: List[str],
                                model: str = "gpt-4o-mini") -> Dict[str, Dict[str, Any]]:
    """
    Infer survey responses for multiple users using Batch API.
    
    Args:
        batch_client: BatchAPIClient instance
        users_data: List of dicts with profile, narrative, case_id
        question_ids: List of question IDs to predict
        model: Model to use
        
    Returns:
        Dict mapping case_id to survey_responses dict
    """
    print(f"Processing {len(users_data)} users with Batch API...")
    
    # Create batch requests
    messages_list = create_batch_inference_requests(users_data, question_ids)
    case_ids = [u['case_id'] for u in users_data]
    
    # Submit and wait for batch
    responses = batch_client.process_batch_sync(
        messages_list,
        model=model,
        max_tokens=4096,
        json_mode=False,  # We handle JSON ourselves
    )
    
    # Parse responses
    parsed_results = parse_batch_responses(responses, case_ids)
    
    # Convert to SurveyResponse format for each user
    final_results = {}
    
    for case_id, (parsed_response, error) in parsed_results.items():
        if error:
            logger.error(f"Case {case_id}: {error}")
            final_results[case_id] = None
            continue
        
        # Validate with Pydantic
        try:
            survey_response = SurveyResponse(**parsed_response)
            final_results[case_id] = survey_response.model_dump()
        except Exception as e:
            logger.error(f"Case {case_id}: Validation error: {e}")
            final_results[case_id] = None
    
    return final_results
