from typing import Dict, Any, List, Optional, Literal, Tuple, Type
import json

from pydantic import BaseModel, ValidationError, RootModel
from json_repair import repair_json

from src.llm_client import LLMClient
from src.survey_questions import SURVEY_QUESTIONS, get_question_names_by_category


# ---------------------------------------------------------------------------
# System prompt
# ---------------------------------------------------------------------------

REASONER_SYSTEM_PROMPT = """
You are acting as a specific persona based on a provided profile.

Your task is to answer survey questions AS IF you were that person based STRICTLY on the provided information.

IMPORTANT INSTRUCTIONS:
- When no explicit information in the profile is directly relevant to a question, infer the response that the person would most likely give, based on their overall characteristics and context
- DO NOT use general population statistics or stereotypes
- If the profile lacks relevant information for a question, use "low" confidence and explain the uncertainty
- Your reasoning MUST based on specific information from the profile, not invented characteristics


For each question, output your response in the following JSON format:
{
    "variable_name": {
        "value": <selected response value>,
        "label": "<response label>",
        "confidence": "high | medium | low",
        "reasoning": "Brief explanation based ONLY on information in the profile"
    }
}
"""


# ---------------------------------------------------------------------------
# Pydantic models for LLM output
# ---------------------------------------------------------------------------

class QuestionResponse(BaseModel):
    value: int
    label: str
    confidence: Literal["high", "medium", "low"]
    reasoning: str


class SurveyResponse(RootModel[Dict[str, QuestionResponse]]):
    """Root model for survey responses - a dict mapping variable names to responses."""
    pass


# ---------------------------------------------------------------------------
# Validation + retry helpers
# ---------------------------------------------------------------------------

def validate_with_model(
    data_model: Type[BaseModel],
    llm_response: str,
) -> Tuple[Optional[BaseModel], Optional[str]]:
    """
    Validate a raw JSON string from the LLM against a Pydantic model.
    First attempts to repair malformed JSON, then validates.

    Returns:
        (validated_model, error_message)
        - validated_model: instance of data_model if validation succeeds, else None
        - error_message: error description if validation fails, else None
    """
    try:
        # Step 1: Try to repair JSON first
        print("Attempting to repair JSON...")
        repaired_json = repair_json(llm_response)
        
        # Step 2: Validate with Pydantic
        print("Validating repaired JSON with Pydantic...")
        validated_data = data_model.model_validate_json(repaired_json)
        print("✅ Data validation successful!")
        return validated_data, None
        
    except Exception as repair_error:
        print(f"⚠️ JSON repair failed: {repair_error}")
        
        # Try direct validation as fallback
        try:
            print("Attempting direct validation without repair...")
            validated_data = data_model.model_validate_json(llm_response)
            print("✅ Data validation successful (without repair)!")
            return validated_data, None
            
        except ValidationError as e:
            print(f"❌ Pydantic validation error: {e}")
            error_message = f"Validation error after repair attempt: {e}"
            return None, error_message
            
        except ValueError as e:
            print(f"❌ JSON parsing error: {e}")
            error_message = f"JSON parsing error: {e}"
            return None, error_message


def create_retry_prompt(
    original_prompt: str,
    original_response: str,
    error_message: str,
) -> str:
    """
    Create a retry prompt that includes the original prompt, the invalid response,
    and the validation error message, instructing the model to output only valid JSON.
    """
    retry_prompt = (
        "This is a request to fix an error in the structure of an llm_response.\n\n"
        "Here is the original request:\n"
        "<original_prompt>\n"
        f"{original_prompt}\n"
        "</original_prompt>\n\n"
        "Here is the original llm_response:\n"
        "<llm_response>\n"
        f"{original_response}\n"
        "</llm_response>\n\n"
        "This response generated an error:\n"
        "<error_message>\n"
        f"{error_message}\n"
        "</error_message>\n\n"
        "Compare the error message and the llm_response and identify what needs "
        "to be fixed or removed in the llm_response to resolve this error.\n"
        "Respond ONLY with valid JSON. Do not include any explanations or other "
        "text or formatting before or after the JSON string."
    )
    return retry_prompt


def _generate_with_validation(
    client: LLMClient,
    original_prompt: str,
    data_model: Type[SurveyResponse],
    max_retries: int = 3,
    max_tokens: int = 8192,
) -> Tuple[SurveyResponse, str, str]:
    """
    Call the LLM, validate its JSON against a Pydantic model, and retry with
    error feedback if validation fails.

    Returns:
        (validated_response, system_prompt, raw_response_json)
    
    Raises:
        ValueError: if validation fails after max_retries attempts.
    """
    current_prompt = original_prompt
    last_raw_response: Optional[str] = None
    last_error: Optional[str] = None

    for attempt in range(max_retries):
        print(f"\nAttempt {attempt + 1}/{max_retries}")
        
        content = client.generate(
            messages=[
                {"role": "system", "content": REASONER_SYSTEM_PROMPT},
                {"role": "user", "content": current_prompt},
            ],
            max_tokens=max_tokens,
            json_mode=True,
        )

        # Ensure we have a JSON string for validation
        if isinstance(content, str):
            raw_json = content
        else:
            raw_json = json.dumps(content)

        last_raw_response = raw_json

        validated, error_message = validate_with_model(data_model, raw_json)
        if validated is not None:
            # We know data_model is SurveyResponse here
            assert isinstance(validated, SurveyResponse)
            return validated, REASONER_SYSTEM_PROMPT, raw_json

        # Prepare for retry if validation failed
        last_error = error_message
        current_prompt = create_retry_prompt(
            original_prompt=original_prompt,
            original_response=raw_json,
            error_message=error_message or "Unknown validation error.",
        )

    # If we reach here, validation failed repeatedly
    raise ValueError(
        f"Validation failed after {max_retries} attempts.\n"
        f"Last error: {last_error}\n"
        f"Last raw response: {last_raw_response}"
    )


# ---------------------------------------------------------------------------
# Public API: reasoning for a single task
# ---------------------------------------------------------------------------

def reason_from_persona(
    client: LLMClient,
    profile: Dict[str, Any],
    narrative: str,
    task: str,
) -> Dict[str, Any]:
    """
    Ask the persona to reason about a specific task or scenario.

    This does not use Pydantic validation; it just returns parsed JSON.
    If you later define a schema for this, you can reuse _generate_with_validation.
    """
    user_prompt = (
        "Here is the persona profile (JSON):\n"
        f"{json.dumps(profile, indent=2)}\n\n"
        "Here is the narrative description:\n"
        f"{narrative}\n\n"
        "TASK / SCENARIO:\n"
        f"{task}\n\n"
        "Respond as the persona."
    )

    content = client.generate(
        messages=[
            {"role": "system", "content": REASONER_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        max_tokens=4096,
        json_mode=True,
    )

    if isinstance(content, str):
        return json.loads(content)

    return content


# ---------------------------------------------------------------------------
# Public API: infer survey responses
# ---------------------------------------------------------------------------

def infer_survey_responses(
    client: LLMClient,
    profile: Dict[str, Any],
    narrative: str,
    question_ids: Optional[List[str]] = None,
    batch_size: int = 20,
    max_retries: int = 3,
) -> Tuple[Dict[str, Dict[str, Any]], List[Dict[str, str]]]:
    """
    Infer survey responses for a persona, with JSON repair and Pydantic validation.

    Returns:
        (responses_dict, raw_interactions)
        - responses_dict: mapping variable_name -> response dict
        - raw_interactions: list of dicts with 'system_prompt', 'user_prompt', 'assistant_response' for each batch
    """
    # Select questions
    if question_ids:
        questions = {k: v for k, v in SURVEY_QUESTIONS.items() if k in question_ids}
    else:
        questions = SURVEY_QUESTIONS

    all_responses: Dict[str, Dict[str, Any]] = {}
    raw_interactions: List[Dict[str, str]] = []
    question_items = list(questions.items())

    # Process in batches
    for i in range(0, len(question_items), batch_size):
        batch = dict(question_items[i : i + batch_size])
        
        print(f"\n🔄 Processing batch {i//batch_size + 1} ({len(batch)} questions)...")

        # Build the questions text for the current batch
        questions_text = ""
        for var_name, details in batch.items():
            questions_text += f"\n{var_name}: {details['question']}\n"
            for resp in details["responses"]:
                questions_text += f"  {resp['value']}: {resp['label']}\n"

        user_prompt = (
            "Here is the persona profile (JSON):\n"
            f"{json.dumps(profile, indent=2)}\n\n"
            "Here is the narrative description:\n"
            f"{narrative}\n\n"
            "SURVEY QUESTIONS:\n"
            "Answer the following questions as the persona based STRICTLY on the provided profile information and infer the most likely responses. "
            "For each question, select the most appropriate response value and provide your reasoning.\n"
            f"{questions_text}\n\n"
            "Output a JSON object with the following structure:\n"
            "{\n"
            '  \"VARIABLE_NAME\": {\n'
            '    \"value\": <integer>,\n'
            '    \"label\": \"<response label>\",\n'
            '    \"confidence\": \"high|medium|low\",\n'
            '    \"reasoning\": \"brief explanation based on profile information\"\n'
            "  },\n"
            "  ...\n"
            "}\n"
            "Use the variable names exactly as given."
        )

        validated_batch, system_prompt, raw_response = _generate_with_validation(
            client=client,
            original_prompt=user_prompt,
            data_model=SurveyResponse,
            max_retries=max_retries,
            max_tokens=8192,
        )
        
        # Store raw interaction for logging
        raw_interactions.append({
            "system_prompt": system_prompt,
            "user_prompt": user_prompt,
            "assistant_response": raw_response
        })

        # SurveyResponse.root is Dict[str, QuestionResponse]
        batch_dict: Dict[str, QuestionResponse] = validated_batch.root

        # Convert QuestionResponse models to plain dicts for downstream use
        for var_name, resp_obj in batch_dict.items():
            all_responses[var_name] = resp_obj.model_dump()

    return all_responses, raw_interactions


def infer_survey_by_category(
    client: LLMClient,
    profile: Dict[str, Any],
    narrative: str,
    categories: Optional[List[str]] = None,
    batch_size: int = 20,
    max_retries: int = 3,
) -> Dict[str, Dict[str, Any]]:
    """
    Infer survey responses grouped by category.

    Args:
        client: LLM client instance
        profile: persona profile JSON
        narrative: persona narrative description
        categories: list of category names (as defined in get_question_names_by_category).
                    If None, all categories / questions are used.
        batch_size: number of questions per LLM call
        max_retries: maximum number of validation retries per batch

    Returns:
        Same structure as infer_survey_responses.
    """
    category_map = get_question_names_by_category()

    if categories:
        selected_questions: List[str] = []
        for cat in categories:
            if cat in category_map:
                selected_questions.extend(category_map[cat])
    else:
        selected_questions = None

    return infer_survey_responses(
        client=client,
        profile=profile,
        narrative=narrative,
        question_ids=selected_questions,
        batch_size=batch_size,
        max_retries=max_retries,
    )
