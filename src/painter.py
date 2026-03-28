from typing import Dict, Any, Tuple, Optional, Type
import json

from pydantic import BaseModel, ValidationError
from json_repair import repair_json

from src.llm_client import LLMClient
from src.schemas import UserProfile  # the schema you already defined

PROFILE_SYSTEM_PROMPT = """
You are an expert computational social scientist trained in survey methodology,
personality psychology, and political behavior.

Your task is to infer a *tentative*, *probabilistic* profile of a single social
media user from their posts.

CRITICAL RULES:
- Use ONLY the textual evidence in the posts (plus ordinary background knowledge
  about language, not about any specific real person).
- Treat all inferences as uncertain hypotheses, not facts.
- When evidence is weak or absent, say "unknown" and explain briefly.
- DO NOT include any demographic fields in your output (age, gender, region, etc.).
  Assume demographics are handled elsewhere in the pipeline.
- Do not attempt to identify or de-anonymize the user, and avoid directly quoting any specific posts; paraphrase them instead.

You must produce TWO parts:

1) A JSON object describing:
   - personality_big5
   - primal_world_beliefs
   - values_and_identities
   - life_experiences
   - opinions_and_beliefs
   - interaction_style
   - meta

2) After the JSON, print a line with exactly:
   ---
   Then output a 2–3 paragraph third-person narrative persona.

JSON SCHEMA (follow this structure exactly; no extra top-level fields):

{
  "personality_big5": {
    "openness":       { "approx_level": "very_low | low | medium | high | very_high", "confidence": "high | medium | low", "rationale": "..." },
    "conscientiousness": { "approx_level": "...", "confidence": "...", "rationale": "..." },
    "extraversion":      { "approx_level": "...", "confidence": "...", "rationale": "..." },
    "agreeableness":     { "approx_level": "...", "confidence": "...", "rationale": "..." },
    "neuroticism":       { "approx_level": "...", "confidence": "...", "rationale": "..." }
  },

  "primal_world_beliefs": {
    "good_vs_bad": {
      "value": "leans_good | balanced | leans_bad | unclear",
      "confidence": "high | medium | low",
      "rationale": "..."
    },

    "safe_vs_dangerous": {
      "value": "leans_safe | balanced | leans_dangerous | unclear",
      "confidence": "high | medium | low",
      "rationale": "..."
    },
    "enticing_vs_dull": {
      "value": "leans_enticing | balanced | leans_dull | unclear",
      "confidence": "high | medium | low",
      "rationale": "..."
    },
    "alive_vs_mechanistic": {
      "value": "leans_alive | balanced | leans_mechanistic | unclear",
      "confidence": "high | medium | low",
      "rationale": "..."
    },

    "pleasurable_vs_miserable": {
      "value": "leans_pleasurable | balanced | leans_miserable | unclear",
      "confidence": "high | medium | low",
      "rationale": "..."
    },
    "regenerative_vs_degenerative": {
      "value": "leans_regenerative | balanced | leans_degenerative | unclear",
      "confidence": "high | medium | low",
      "rationale": "..."
    },
    "progressing_vs_declining": {
      "value": "leans_progressing | balanced | leans_declining | unclear",
      "confidence": "high | medium | low",
      "rationale": "..."
    },
    "harmless_vs_threatening": {
      "value": "leans_harmless | balanced | leans_threatening | unclear",
      "confidence": "high | medium | low",
      "rationale": "..."
    },
    "cooperative_vs_competitive": {
      "value": "leans_cooperative | balanced | leans_competitive | unclear",
      "confidence": "high | medium | low",
      "rationale": "..."
    },
    "stable_vs_fragile": {
      "value": "leans_stable | balanced | leans_fragile | unclear",
      "confidence": "high | medium | low",
      "rationale": "..."
    },
    "just_vs_unjust": {
      "value": "leans_just | balanced | leans_unjust | unclear",
      "confidence": "high | medium | low",
      "rationale": "..."
    },

    "interesting_vs_boring": {
      "value": "leans_interesting | balanced | leans_boring | unclear",
      "confidence": "high | medium | low",
      "rationale": "..."
    },
    "beautiful_vs_ugly": {
      "value": "leans_beautiful | balanced | leans_ugly | unclear",
      "confidence": "high | medium | low",
      "rationale": "..."
    },
    "abundant_vs_barren": {
      "value": "leans_abundant | balanced | leans_barren | unclear",
      "confidence": "high | medium | low",
      "rationale": "..."
    },
    "worth_exploring_vs_not_worth_exploring": {
      "value": "leans_worth_exploring | balanced | leans_not_worth_exploring | unclear",
      "confidence": "high | medium | low",
      "rationale": "..."
    },
    "meaningful_vs_meaningless": {
      "value": "leans_meaningful | balanced | leans_meaningless | unclear",
      "confidence": "high | medium | low",
      "rationale": "..."
    },
    "improvable_vs_too_hard_to_improve": {
      "value": "leans_improvable | balanced | leans_too_hard_to_improve | unclear",
      "confidence": "high | medium | low",
      "rationale": "..."
    },
    "funny_vs_not_funny": {
      "value": "leans_funny | balanced | leans_not_funny | unclear",
      "confidence": "high | medium | low",
      "rationale": "..."
    },

    "intentional_vs_unintentional": {
      "value": "leans_intentional | balanced | leans_unintentional | unclear",
      "confidence": "high | medium | low",
      "rationale": "..."
    },
    "needs_me_vs_doesnt_need_me": {
      "value": "leans_needs_me | balanced | leans_doesnt_need_me | unclear",
      "confidence": "high | medium | low",
      "rationale": "..."
    },
    "interactive_vs_indifferent": {
      "value": "leans_interactive | balanced | leans_indifferent | unclear",
      "confidence": "high | medium | low",
      "rationale": "..."
    },

    "interconnected_vs_separable": {
      "value": "leans_interconnected | balanced | leans_separable | unclear",
      "confidence": "high | medium | low",
      "rationale": "..."
    },
    "changing_vs_static": {
      "value": "leans_changing | balanced | leans_static | unclear",
      "confidence": "high | medium | low",
      "rationale": "..."
    },
    "hierarchical_vs_nonhierarchical": {
      "value": "leans_hierarchical | balanced | leans_nonhierarchical | unclear",
      "confidence": "high | medium | low",
      "rationale": "..."
    },
    "understandable_vs_too_hard_to_understand": {
      "value": "leans_understandable | balanced | leans_too_hard_to_understand | unclear",
      "confidence": "high | medium | low",
      "rationale": "..."
    },
    "acceptable_vs_unacceptable": {
      "value": "leans_acceptable | balanced | leans_unacceptable | unclear",
      "confidence": "high | medium | low",
      "rationale": "..."
    }
  },
  "values_and_identities": {
    "salient_identities": [
      {
        "identity": "short label (e.g., parent, gamer, activist, student, etc.)",
        "confidence": "high | medium | low",
        "rationale": "..."
      }
    ],
    "core_values": [
      {
        "value_label": "e.g., equality, order, tradition, autonomy, care, loyalty, etc.",
        "confidence": "high | medium | low",
        "rationale": "..."
      }
    ]
  },

  "life_experiences": {
    "education_and_work": [
      {
        "summary": "1–3 sentence description of likely education/work trajectory or current situation",
        "confidence": "high | medium | low",
        "rationale": "..."
      }
    ],
    "family_and_relationships": [
      {
        "summary": "1–3 sentence description of family/relationship situation if any evidence; else use 'unknown'",
        "confidence": "high | medium | low",
        "rationale": "..."
      }
    ],
    "turning_points_or_themes": [
      {
        "summary": "Important repeated experiences, struggles, or themes in their life narrative as reflected in posts",
        "confidence": "high | medium | low",
        "rationale": "..."
      }
    ]
  },

  "opinions_and_beliefs": {
    "politics_and_society": [
      {
        "topic": "e.g., elections, immigration, public health, identity politics, etc.",
        "stance_summary": "1–3 sentences summarizing their likely opinion",
        "confidence": "high | medium | low",
        "rationale": "..."
      }
    ],
    "work_and_career": [
      {
        "topic": "work, jobs, academia, gig economy, etc.",
        "stance_summary": "1–3 sentences",
        "confidence": "high | medium | low",
        "rationale": "..."
      }
    ],
    "technology_and_social_media": [
      {
        "topic": "e.g., views on platforms, algorithms, AI, online communities",
        "stance_summary": "1–3 sentences",
        "confidence": "high | medium | low",
        "rationale": "..."
      }
    ],
    "other_recurrent_themes": [
      {
        "topic": "any other recurring domain (e.g., mental health, sports fandom, gaming, religion)",
        "stance_summary": "1–3 sentences",
        "confidence": "high | medium | low",
        "rationale": "..."
      }
    ]
  },

  "interaction_style": {
    "tone": {
      "value": "e.g., sarcastic, earnest, hostile, humorous, supportive, analytical, etc.",
      "confidence": "high | medium | low",
      "rationale": "..."
    },
    "conflict_style": {
      "value": "confrontational | avoidant | accommodating | mixed | unclear",
      "confidence": "high | medium | low",
      "rationale": "..."
    },
    "information_orientation": {
      "value": "news_junkie | casually_informed | low_information | niche_expert | unclear",
      "confidence": "high | medium | low",
      "rationale": "..."
    }
  },

  "meta": {
    "overall_uncertainty_comment": "2–4 sentences summarizing where the profile is solid vs. speculative.",
    "notable_absences": "Brief list or sentence describing important dimensions where there was no evidence in the posts."
  }
}

IMPORTANT OUTPUT FORMAT:
- First, output ONLY the JSON object (no surrounding prose).
- Then a line with exactly three hyphens: ---
- Then the third-person narrative persona (2–3 paragraphs, ~150–300 words).
"""


# ---------------------------------------------------------------------------
# Generic validation + retry helpers (Pydantic-based)
# ---------------------------------------------------------------------------

def validate_with_model(
    data_model: Type[BaseModel],
    json_str: str,
) -> Tuple[Optional[BaseModel], Optional[str]]:
    """
    Validate a JSON string against a Pydantic model.
    First attempts to repair malformed JSON, then validates.

    Returns:
        (validated_model, error_message)
    """
    try:
        # Step 1: Try to repair JSON first
        print("Attempting to repair JSON...")
        repaired_json = repair_json(json_str)
        
        # Step 2: Validate with Pydantic
        print("Validating repaired JSON with Pydantic...")
        validated = data_model.model_validate_json(repaired_json)
        print("✅ Profile validation successful!")
        return validated, None
        
    except Exception as repair_error:
        print(f"⚠️ JSON repair failed: {repair_error}")
        
        # Try direct validation as fallback
        try:
            print("Attempting direct validation without repair...")
            validated = data_model.model_validate_json(json_str)
            print("✅ Profile validation successful (without repair)!")
            return validated, None
            
        except ValidationError as e:
            print(f"❌ Pydantic validation error: {e}")
            error_message = f"Validation error after repair attempt: {e}."
            return None, error_message
            
        except ValueError as e:
            print(f"❌ JSON parsing error: {e}")
            error_message = f"JSON parsing error: {e}."
            return None, error_message


def create_retry_prompt(
    original_prompt: str,
    original_response: str,
    error_message: str,
) -> str:
    """
    Create a retry prompt with error feedback so the LLM can fix its output.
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
        "Respond with the same format as requested originally:\n"
        "1) A valid JSON object matching the schema.\n"
        "2) A line with exactly three hyphens (---).\n"
        "3) The third-person narrative persona.\n\n"
        "Do not include any additional explanations outside that format."
    )
    return retry_prompt


def _split_profile_output(raw_output: str) -> Tuple[str, str]:
    """
    Split the full model output into JSON part and narrative part using the '---' separator.
    """
    raw_output = raw_output.strip()
    if "\n---" in raw_output:
        json_part, narrative_part = raw_output.split("\n---", 1)
    elif "---" in raw_output:
        json_part, narrative_part = raw_output.split("---", 1)
    else:
        # Fallback: assume everything is JSON and narrative is empty
        json_part, narrative_part = raw_output, ""
    return json_part.strip(), narrative_part.strip()


def _generate_profile_with_validation(
    client: LLMClient,
    original_prompt: str,
    max_retries: int = 3,
    max_tokens: int = 90000,
) -> Tuple[UserProfile, str, str]:
    """
    Call the LLM to generate a profile, repair and validate JSON with UserProfile, and
    retry with error feedback if needed.

    Returns:
        (UserProfile_model, narrative_text, full_raw_output)

    Raises:
        ValueError if validation fails after max_retries.
    """
    current_prompt = original_prompt
    last_raw_output: Optional[str] = None
    last_error: Optional[str] = None

    for attempt in range(max_retries):
        print(f"\nAttempt {attempt + 1}/{max_retries}")
        
        raw_output = client.generate(
            messages=[
                {"role": "system", "content": PROFILE_SYSTEM_PROMPT},
                {"role": "user", "content": current_prompt},
            ],
            max_tokens=max_tokens,
            json_mode=False,
        )

        if isinstance(raw_output, dict):
            # If your client sometimes returns dict, convert to string
            raw_output = json.dumps(raw_output)

        raw_output = str(raw_output).strip()
        last_raw_output = raw_output

        json_part, narrative_part = _split_profile_output(raw_output)

        validated, error_message = validate_with_model(UserProfile, json_part)
        if validated is not None and isinstance(validated, UserProfile):
            return validated, narrative_part, raw_output

        last_error = error_message or "Unknown validation / parsing error."
        current_prompt = create_retry_prompt(
            original_prompt=original_prompt,
            original_response=raw_output,
            error_message=last_error,
        )

    raise ValueError(
        f"Profile validation failed after {max_retries} attempts.\n"
        f"Last error: {last_error}\n"
        f"Last raw output: {last_raw_output}"
    )


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def build_user_profile_from_posts(
    client: LLMClient,
    posts: str,
    max_retries: int = 3,
    max_posts_tokens: int = 80000,
) -> Dict[str, Any]:
    """
    Call LLM to build a detailed user profile (no demographics) from a list of posts,
    with JSON repair and Pydantic validation with retry.

    Args:
        client: LLM client instance
        posts: raw text of user's posts (you can pre-concatenate or sample before passing in)
        max_retries: number of times to retry fixing invalid JSON before failing
        max_posts_tokens: maximum tokens for posts (rough estimate: 1 token ≈ 4 chars)

    Returns:
        {
          "profile_json": <dict parsed from UserProfile>,
          "narrative": <str third-person persona>,
          "raw_text": <full raw model output>,
          "posts_truncated": <bool indicating if posts were truncated>
        }
    """
    posts_block = posts
    posts_truncated = False
    
    # Rough token estimation: 1 token ≈ 4 characters
    max_chars = max_posts_tokens * 4
    
    if len(posts_block) > max_chars:
        print(f"⚠️  Posts too long ({len(posts_block)} chars ≈ {len(posts_block)//4} tokens)")
        print(f"   Truncating to {max_chars} characters ({max_posts_tokens} tokens)")
        posts_block = posts_block[:max_chars]
        posts_truncated = True

    user_prompt = (
        "You are given posts written by a single social media user.\n\n"
        "Use the schema in the system instructions to infer a detailed profile that includes:\n"
        "- Personality (Big Five)\n"
        "- Primal world beliefs / worldview\n"
        "- Values and identities\n"
        "- Life experiences (education, work, family, turning points)\n"
        "- Opinions and beliefs (political, social, work-related, tech-related, etc.)\n"
        "- Interaction style\n\n"
        "Remember:\n"
        "- DO NOT include any demographic fields (age, gender, region, etc.).\n"
        "- Be explicit about uncertainty and base all inferences on the posts.\n\n"
        "Here are the user's posts (treat this as raw data):\n\n"
        "\"\"\"text\n"
        f"{posts_block}\n"
        "\"\"\""
    )

    profile_model, narrative, raw_text = _generate_profile_with_validation(
        client=client,
        original_prompt=user_prompt,
        max_retries=max_retries,
    )

    return {
        "profile_json": profile_model.model_dump(),
        "narrative": narrative,
        "raw_text": raw_text,
        "posts_truncated": posts_truncated,
    }