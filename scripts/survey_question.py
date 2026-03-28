"""
Survey Question Dictionary Generator
Parses variable_info_llm.csv and creates a structured dictionary of survey questions.
"""

import pandas as pd
import json
from collections import defaultdict
from typing import Dict, List, Any

def generate_survey_questions() -> Dict[str, Any]:
    """
    Parse the variable_info_llm.csv and generate a structured dictionary
    of survey questions with their possible responses.
    
    Returns:
        Dictionary mapping column names to question details
    """
    # Read the CSV
    df = pd.read_csv('data/ipsos_survey_data/variable_info_llm.csv')
    
    # Filter out rows with NA response values or 'none' explanation
    df_filtered = df[
        (df['response_values'] != 'NA') & 
        (df['response_explanation'] != 'none')
    ].copy()
    
    # Group by column name
    survey_dict = {}
    
    for colname, group in df_filtered.groupby('colname'):
        # Get the question label (should be same for all rows with this colname)
        question_label = group['label'].iloc[0]
        
        # Build response options
        responses = []
        for _, row in group.iterrows():
            response_value = row['response_values']
            response_text = row['response_explanation']
            
            # Skip metadata values like "Not asked", "Refused", "Not sure"
            if response_value in [-3, -2, -1, '-3', '-2', '-1']:
                continue
                
            responses.append({
                "value": response_value,
                "label": response_text
            })
        
        # Only add questions that have valid responses
        if responses:
            survey_dict[colname] = {
                "question": question_label,
                "responses": responses
            }
    
    return survey_dict


# Generate the survey questions dictionary
SURVEY_QUESTIONS = generate_survey_questions()


def get_question_prompt(questions_subset: List[str] = None) -> str:
    """
    Generate a formatted prompt for the LLM with survey questions.
    
    Args:
        questions_subset: Optional list of question column names to include.
                         If None, includes all questions.
    
    Returns:
        Formatted string with questions and response options
    """
    if questions_subset:
        questions = {k: v for k, v in SURVEY_QUESTIONS.items() if k in questions_subset}
    else:
        questions = SURVEY_QUESTIONS
    
    prompt = "Please answer the following survey questions based on the persona:\n\n"
    
    for colname, details in questions.items():
        prompt += f"**{details['question']}**\n"
        prompt += f"Variable: {colname}\n"
        prompt += "Response options:\n"
        for resp in details['responses']:
            prompt += f"  {resp['value']}: {resp['label']}\n"
        prompt += "\n"
    
    return prompt


def save_survey_questions_json(filepath: str = 'data/ipsos_survey_data/survey_questions.json'):
    """
    Save the survey questions dictionary to a JSON file.
    
    Args:
        filepath: Path where to save the JSON file
    """
    with open(filepath, 'w') as f:
        json.dump(SURVEY_QUESTIONS, f, indent=2)
    print(f"Survey questions saved to {filepath}")
    print(f"Total questions: {len(SURVEY_QUESTIONS)}")


if __name__ == "__main__":
    # Generate and save the survey questions
    save_survey_questions_json()
    
    # Print a sample
    print("\nSample questions:")
    for i, (colname, details) in enumerate(list(SURVEY_QUESTIONS.items())[:3]):
        print(f"\n{i+1}. {details['question']}")
        print(f"   Variable: {colname}")
        print(f"   Responses: {len(details['responses'])} options")
        for resp in details['responses'][:3]:
            print(f"   - {resp['value']}: {resp['label']}")