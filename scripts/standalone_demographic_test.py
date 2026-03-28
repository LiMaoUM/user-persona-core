#!/usr/bin/env python3
"""
Standalone demographic-only inference test.
No dependencies on existing modules except OpenAI API.
Tests all 56 non-demographic questions.
"""

import json
import os
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()
# Initialize OpenAI client
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

# Define the 56 non-demographic questions to test
TEST_QUESTIONS = {
    "pph10221": {
        "question": "Q37: Do you NOW smoke cigarettes?",
        "responses": [
            {"value": 1, "label": "Every day"},
            {"value": 2, "label": "Some days"},
            {"value": 3, "label": "Not at all"}
        ]
    },
    "ppsi1916": {
        "question": "Q210: Do you currently use marijuana…?",
        "responses": [
            {"value": 1, "label": "Every day"},
            {"value": 2, "label": "Some days"},
            {"value": 3, "label": "Not at all"}
        ]
    },
    "pph21906": {
        "question": "Q110: How often do you think vaccines have dangerous side effects?",
        "responses": [
            {"value": 1, "label": "Never"},
            {"value": 2, "label": "Rarely"},
            {"value": 3, "label": "Sometimes"},
            {"value": 4, "label": "Often"},
            {"value": 5, "label": "Very often"}
        ]
    },
    "pph21908": {
        "question": "Q130: Overall do you think",
        "responses": [
            {"value": 1, "label": "The benefits of childhood vaccines for measles, mumps and rubella outweigh the risks"},
            {"value": 2, "label": "The risks of childhood vaccines for measles, mumps and rubella outweigh the benefits"}
        ]
    },
    "pph20030": {
        "question": "Q49: Overall, how do you rate the quality of medical care received from your regular doctor in the past 12 months?",
        "responses": [
            {"value": 1, "label": "Excellent"},
            {"value": 2, "label": "Very good"},
            {"value": 3, "label": "Good"},
            {"value": 4, "label": "Fair"},
            {"value": 5, "label": "Poor"},
            {"value": 6, "label": "Have not seen my regular doctor/healthcare provider in the past 12 months"},
            {"value": 7, "label": "Do not have a regular doctor/healthcare provider"}
        ]
    },
    "pph20031": {
        "question": "Q50: Overall, how satisfied are you with your healthcare coverage?",
        "responses": [
            {"value": 1, "label": "Very satisfied"},
            {"value": 2, "label": "Moderately satisfied"},
            {"value": 3, "label": "Slightly satisfied"},
            {"value": 4, "label": "Not satisfied"}
        ]
    },
    "vote2024": {
        "question": "QPID600f: Did you happen to vote in the November 2024 elections for the U.S. President and Congress?",
        "responses": [
            {"value": 1, "label": "Yes"},
            {"value": 2, "label": "No"}
        ]
    },
    "candidate2024": {
        "question": "QPID600g: Which candidate did you vote for in the 2024 Presidential election?",
        "responses": [
            {"value": 1, "label": "Kamala Harris (Democrat)"},
            {"value": 2, "label": "Donald Trump (Republican)"},
            {"value": 3, "label": "Another candidate, please specify"}
        ]
    },
    "urb_sub_rur": {
        "question": "Urban/Suburban/Rural",
        "responses": [
            {"value": 1, "label": "Urban"},
            {"value": 2, "label": "Rural"},
            {"value": 3, "label": "Suburban"}
        ]
    },
    "pppa1640": {
        "question": "Q254: Have you ever been a member of the Reserve or National Guard?",
        "responses": [
            {"value": 1, "label": "Yes"},
            {"value": 2, "label": "No"}
        ]
    },
    "votereg_now": {
        "question": "Are you currently registered to vote in the U.S.?",
        "responses": [
            {"value": 1, "label": "Yes, I am registered to vote"},
            {"value": 3, "label": "No, I am not registered to vote"},
            {"value": 4, "label": "Not sure"},
            {"value": 5, "label": "No, I am not eligible to vote"}
        ]
    },
    "ppfs1482": {
        "question": "Q108: Where do you think your credit score falls",
        "responses": [
            {"value": 1, "label": "Very poor"},
            {"value": 2, "label": "Poor"},
            {"value": 3, "label": "Fair"},
            {"value": 4, "label": "Good"},
            {"value": 5, "label": "Excellent"},
            {"value": 6, "label": "Don't know"}
        ]
    },
    "pph10001": {
        "question": "Q1: In general, would you say your health is. . .?",
        "responses": [
            {"value": 1, "label": "Excellent"},
            {"value": 2, "label": "Very good"},
            {"value": 3, "label": "Good"},
            {"value": 4, "label": "Fair"},
            {"value": 5, "label": "Poor"}
        ]
    },
    "pph11301": {
        "question": "Q25_1: Are you a caregiver for one or more children under the age of 18?",
        "responses": [
            {"value": 1, "label": "Yes"},
            {"value": 2, "label": "No"}
        ]
    },
    "ppp10035": {
        "question": "Q16: In general, how interested are you in politics and public affairs?",
        "responses": [
            {"value": 1, "label": "Very interested"},
            {"value": 2, "label": "Somewhat interested"},
            {"value": 3, "label": "Slightly interested"},
            {"value": 4, "label": "Not at all interested"}
        ]
    },
    "ppc21505": {
        "question": "CU40: How concerned are you about providing personal information over the internet?",
        "responses": [
            {"value": 1, "label": "Not at all concerned"},
            {"value": 2, "label": "Slightly concerned"},
            {"value": 3, "label": "Somewhat concerned"},
            {"value": 4, "label": "Very concerned"}
        ]
    },
    "pph10301": {
        "question": "Q39: And finally, just a couple of questions about alcohol. Which of the following have you had to drink in the past month? [Beer]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Beer (any variety)"}
        ]
    },
    "pph10302": {
        "question": "Q39: And finally, just a couple of questions about alcohol. Which of the following have you had to drink in the past month? [Wine]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Wine (any variety, including port, champagne, etc.)"}
        ]
    },
    "pph10303": {
        "question": "Q39: And finally, just a couple of questions about alcohol. Which of the following have you had to drink in the past month? [Hard liquor]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Hard liquor (any variety, including mixed drinks, cocktails, shots, etc.)"}
        ]
    },
    "pph12242": {
        "question": "Q39: And finally, just a couple of questions about alcohol. Which of the following have you had to drink in the past month? [Malt Beverage or hard seltzer]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Malt Beverage or hard seltzer"}
        ]
    },
    "pph10305": {
        "question": "Q40: Which of the following have you had to drink in the past week? [Beer]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Beer (any variety)"}
        ]
    },
    "pph10306": {
        "question": "Q40: Which of the following have you had to drink in the past week? [Wine]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Wine (any variety, including port, champagne, etc.)"}
        ]
    },
    "pph10307": {
        "question": "Q40: Which of the following have you had to drink in the past week? [Hard liquor]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Hard liquor (any variety, including mixed drinks, cocktails, shots, etc.)"}
        ]
    },
    "pph12243": {
        "question": "Q40: Which of the following have you had to drink in the past week? [Malt Beverage or hard seltzer]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Malt beverage or hard seltzer"}
        ]
    },
    "pph21901": {
        "question": "Q100: How much do you agree with each of the following? [Vaccines protect children from serious diseases]",
        "responses": [
            {"value": 1, "label": "Do not agree"},
            {"value": 2, "label": "Somewhat agree"},
            {"value": 3, "label": "Agree"},
            {"value": 4, "label": "Strongly agree"}
        ]
    },
    "pph21902": {
        "question": "Q100: How much do you agree with each of the following? [Most parents follow recommendations for getting their children vaccinated]",
        "responses": [
            {"value": 1, "label": "Do not agree"},
            {"value": 2, "label": "Somewhat agree"},
            {"value": 3, "label": "Agree"},
            {"value": 4, "label": "Strongly agree"}
        ]
    },
    "pph21903": {
        "question": "Q100: How much do you agree with each of the following? [Parents should be able to decide if their child gets a vaccination or not]",
        "responses": [
            {"value": 1, "label": "Do not agree"},
            {"value": 2, "label": "Somewhat agree"},
            {"value": 3, "label": "Agree"},
            {"value": 4, "label": "Strongly agree"}
        ]
    },
    "pph21904": {
        "question": "Q100: How much do you agree with each of the following? [Parents who skip or delay vaccines for their children are being irresponsible]",
        "responses": [
            {"value": 1, "label": "Do not agree"},
            {"value": 2, "label": "Somewhat agree"},
            {"value": 3, "label": "Agree"},
            {"value": 4, "label": "Strongly agree"}
        ]
    },
    "pph21905": {
        "question": "Q100: How much do you agree with each of the following? [Medical scientists understand the health risks and benefits of childhood vaccines]",
        "responses": [
            {"value": 1, "label": "Do not agree"},
            {"value": 2, "label": "Somewhat agree"},
            {"value": 3, "label": "Agree"},
            {"value": 4, "label": "Strongly agree"}
        ]
    },
    "ppc21607": {
        "question": "CU44: Do you agree or disagree with the following statements?: I use social network sites to communicate with others more than email and instant messenger",
        "responses": [
            {"value": 1, "label": "Do not agree"},
            {"value": 2, "label": "Somewhat agree"},
            {"value": 3, "label": "Agree"},
            {"value": 4, "label": "Strongly agree"}
        ]
    },
    "pph1adhd": {
        "question": "Q19: Have YOU been diagnosed by a doctor or other qualified medical professional with any of the following medical conditions? [ADHD or ADD]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "ADHD or ADD"}
        ]
    },
    "pph1anxi": {
        "question": "Q19a: Have YOU been diagnosed with any of the following mental health conditions [Anxiety disorder]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Anxiety disorder"}
        ]
    },
    "pph1bipo": {
        "question": "Q19a: Have YOU been diagnosed with any of the following mental health conditions [Bipolar disorder]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Bipolar disorder"}
        ]
    },
    "pph1depr": {
        "question": "Q19a: Have YOU been diagnosed with any of the following mental health conditions [Depression]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Depression"}
        ]
    },
    "pph1mood": {
        "question": "Q19a: Have YOU been diagnosed with any of the following mental health conditions [Other mood disorders]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Other mood disorder"}
        ]
    },
    "pph1ptsd": {
        "question": "Q19a: Have YOU been diagnosed with any of the following mental health conditions [Post-traumatic stress disorder (PTSD)]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Post-traumatic stress disorder (PTSD)"}
        ]
    },
    "pph1scha": {
        "question": "Q19a: Have YOU been diagnosed with any of the following mental health conditions  [Schizoaffective disorder]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Schizoaffective disorder"}
        ]
    },
    "pph1scph": {
        "question": "Q19a: Have YOU been diagnosed with any of the following mental health conditions [Schizophrenia]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Schizophrenia"}
        ]
    },
    "pph1ment": {
        "question": "Q19a: Have YOU been diagnosed with any of the following mental health conditions [Other mental health condition not included above]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Other mental health condition not included above"}
        ]
    },
    "pph1nonm": {
        "question": "Q19a: Have YOU been diagnosed with any of the following mental health conditions [None of these]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "None of these"}
        ]
    },
    "ppm22230": {
        "question": "Q9: From which of the following sources do you get political and election news? [Television news programs (morning or evening), television talk shows, public affairs, or news analysis programs ]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Television news programs"}
        ]
    },
    "ppm22231": {
        "question": "Q9: From which of the following sources do you get political and election news? [Newspapers]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Newspapers"}
        ]
    },
    "ppm22232": {
        "question": "Q9: From which of the following sources do you get political and election news? [Internet sites, chat rooms, or blogs]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Internet sites, chat rooms, or blogs"}
        ]
    },
    "ppm22233": {
        "question": "Q9: From which of the following sources do you get political and election news? [Radio news or talk shows]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Radio news or talk shows"}
        ]
    },
    "ppm22305": {
        "question": "Q9: From which of the following sources do you get political and election news? [Social media]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "Social media"}
        ]
    },
    "ppm22234": {
        "question": "Q9: From which of the following sources do you get political and election news? [I don't typically access the news]",
        "responses": [
            {"value": 0, "label": "No"},
            {"value": 1, "label": "I don't typically access the news"}
        ]
    },
    "ppp20072": {
        "question": "Q27: How often do you attend religious services?",
        "responses": [
            {"value": 1, "label": "More than once a week"},
            {"value": 2, "label": "Once a week"},
            {"value": 3, "label": "Once or twice a month"},
            {"value": 4, "label": "A few times a year"},
            {"value": 5, "label": "Once a year or less"},
            {"value": 6, "label": "Never"}
        ]
    },
    "ppp22210": {
        "question": "Q34: Do you or does anyone else you live with currently own any type of gun?",
        "responses": [
            {"value": 1, "label": "Yes"},
            {"value": 2, "label": "No"}
        ]
    },
    "ppp22211": {
        "question": "Q36: Do you personally own a gun?",
        "responses": [
            {"value": 1, "label": "Yes"},
            {"value": 2, "label": "No"}
        ]
    },
    "ppm22229": {
        "question": "Q10: How closely do you follow politics on TV, radio, newspapers, or the Internet?",
        "responses": [
            {"value": 1, "label": "Very closely"},
            {"value": 2, "label": "Fairly closely"},
            {"value": 3, "label": "Not very closely"},
            {"value": 4, "label": "Not at all closely"}
        ]
    },
    "vote2020": {
        "question": "Did you happen to vote in the November 2020 elections for the U.S. President and Congress?",
        "responses": [
            {"value": 1, "label": "Yes"},
            {"value": 2, "label": "No"}
        ]
    },
    "candidate2020": {
        "question": "Which candidate did you vote for in the 2020 Presidential election?",
        "responses": [
            {"value": 1, "label": "Joe Biden (Democrat)"},
            {"value": 2, "label": "Donald Trump (Republican)"},
            {"value": 3, "label": "Another candidate, please specify"}
        ]
    },
    "ppp10012": {
        "question": "Q11: In general, do you think of yourself as...",
        "responses": [
            {"value": 1, "label": "Extremely liberal"},
            {"value": 2, "label": "Liberal"},
            {"value": 3, "label": "Slightly liberal"},
            {"value": 4, "label": "Moderate, middle of the road"},
            {"value": 5, "label": "Slightly conservative"},
            {"value": 6, "label": "Conservative"},
            {"value": 7, "label": "Extremely conservative"}
        ]
    },
    "PPMSACAT": {
        "question": "MSA Status",
        "responses": [
            {"value": 0, "label": "Non-Metro"},
            {"value": 1, "label": "Metro"}
        ]
    },
    "XPPM22229": {
        "question": "How closely do you follow politics on TV, radio, newspapers, or the internet?",
        "responses": [
            {"value": 1, "label": "Very closely"},
            {"value": 2, "label": "Fairly closely"},
            {"value": 3, "label": "Not very closely"},
            {"value": 4, "label": "Not at all closely"},
            {"value": 5, "label": "Missing"}
        ]
    },
    "XPPHISCAL": {
        "question": "How well or poorly do you…?",
        "responses": [
            {"value": 1, "label": "Low on both domains"},
            {"value": 2, "label": "High on Hispanic domain only"},
            {"value": 3, "label": "High on non-Hispanic domain only"},
            {"value": 4, "label": "High on both domains"},
            {"value": 5, "label": "Missing"},
            {"value": 6, "label": "non-Hispanic"}
        ]
    }
}

# System prompt that strictly forbids guessing
SYSTEM_PROMPT = """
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


def create_demographic_profile(case_id, data_file="data/ipsos_survey_data/ipsos_dataV2.csv"):
    """Create demographic profile from gold standard data."""
    import pandas as pd
    
    df = pd.read_csv(data_file)
    
    # Find user
    if 'CaseID' in df.columns:
        user = df[df['CaseID'] == case_id]
    else:
        user = df[df['case_id'] == case_id]
    
    if user.empty:
        raise ValueError(f"Case {case_id} not found in data")
    
    user = user.iloc[0]
    
    # Extract demographics
    demo_info = {}
    
    # Age
    if 'PPAGE' in user.index and pd.notna(user['PPAGE']):
        demo_info['age'] = str(int(user['PPAGE']))
    
    # Gender
    if 'PPGENDER' in user.index and pd.notna(user['PPGENDER']):
        gender_map = {1: "male", 2: "female"}
        demo_info['gender'] = gender_map.get(int(user['PPGENDER']), "unknown")
    
    # Race/Ethnicity
    if 'PPETHM' in user.index and pd.notna(user['PPETHM']):
        race_map = {
            1: "White (non-Hispanic)",
            2: "Black (non-Hispanic)",
            3: "Other (non-Hispanic)",
            4: "Hispanic",
            5: "Two or more races (non-Hispanic)"
        }
        demo_info['race_ethnicity'] = race_map.get(int(user['PPETHM']), "unknown")
    
    # Income
    if 'PPINC7' in user.index and pd.notna(user['PPINC7']):
        income_map = {
            1: "Less than $25,000",
            2: "$25,000-$34,999",
            3: "$35,000-$49,999",
            4: "$50,000-$74,999",
            5: "$75,000-$99,999",
            6: "$100,000-$149,999",
            7: "$150,000 or more"
        }
        demo_info['income'] = income_map.get(int(user['PPINC7']), "unknown")
    
    # State/Region
    if 'PPREG4' in user.index and pd.notna(user['PPREG4']):
        region_map = {
            1: "Northeast",
            2: "Midwest",
            3: "South",
            4: "West"
        }
        demo_info['state'] = region_map.get(int(user['PPREG4']), "unknown")
    
    # Format as paragraph
    parts = []
    if 'age' in demo_info:
        parts.append(f"{demo_info['age']} years old")
    if 'gender' in demo_info:
        parts.append(demo_info['gender'])
    if 'race_ethnicity' in demo_info:
        parts.append(demo_info['race_ethnicity'])
    if 'income' in demo_info:
        parts.append(f"household income: {demo_info['income']}")
    if 'state' in demo_info:
        parts.append(f"living in the {demo_info['state']}")
    
    if parts:
        description = "This person is " + ", ".join(parts) + "."
    else:
        description = "This person is ."
    
    return {
        "demographics": {
            "description": description,
            "structured_data": demo_info
        }
    }, user


def call_gpt(profile, questions_batch):
    """Call GPT API with demographic profile and questions."""
    
    # Build questions text
    questions_text = ""
    for var_name, details in questions_batch.items():
        questions_text += f"\n{var_name}: {details['question']}\n"
        for resp in details["responses"]:
            questions_text += f"  {resp['value']}: {resp['label']}\n"
    
    user_prompt = (
        "Here is the persona profile (JSON):\n"
        f"{json.dumps(profile, indent=2)}\n\n"
        "Here is the narrative description:\n\n\n"
        "SURVEY QUESTIONS:\n"
        "Answer the following questions as the persona based STRICTLY on the provided profile information. "
        "For each question, select the most appropriate response value and provide your reasoning.\n"
        f"{questions_text}\n\n"
        "Output a JSON object with the following structure:\n"
        "{\n"
        '  "VARIABLE_NAME": {\n'
        '    "value": <integer>,\n'
        '    "label": "<response label>",\n'
        '    "confidence": "high|medium|low",\n'
        '    "reasoning": "brief explanation based on profile information"\n'
        "  },\n"
        "  ...\n"
        "}\n"
        "Use the variable names exactly as given."
    )
    
    print(f"\n{'='*80}")
    print("CALLING GPT API")
    print(f"{'='*80}\n")
    print(f"Profile: {profile['demographics']['description']}\n")
    print(f"Questions in batch: {len(questions_batch)}")
    
    response = client.chat.completions.create(
        model="gpt-5-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ],
        response_format={"type": "json_object"},
    )
    
    raw_response = response.choices[0].message.content
    
    return json.loads(raw_response), user_prompt, raw_response


def test_case(case_id, batch_size=30, platform="reddit"):
    """Test a single case with all 56 questions."""
    
    print(f"\n{'#'*80}")
    print(f"TESTING CASE {case_id} - Platform: {platform.upper()}")
    print(f"{'#'*80}\n")
    
    # Create demographic profile
    profile, user_gold = create_demographic_profile(case_id)
    
    print("Demographic Profile:")
    print(json.dumps(profile, indent=2))
    print()
    
    # Process questions in batches
    all_responses = {}
    all_interactions = []
    
    question_items = list(TEST_QUESTIONS.items())
    
    for i in range(0, len(question_items), batch_size):
        batch = dict(question_items[i : i + batch_size])
        
        print(f"\nProcessing batch {i//batch_size + 1} ({len(batch)} questions)...")
        
        responses, user_prompt, raw_response = call_gpt(profile, batch)
        
        all_responses.update(responses)
        all_interactions.append({
            "system_prompt": SYSTEM_PROMPT,
            "user_prompt": user_prompt,
            "assistant_response": raw_response
        })
        
        print(f"✅ Batch {i//batch_size + 1} completed")
    
    # Compare with gold standard
    print(f"\n{'='*80}")
    print("RESULTS COMPARISON")
    print(f"{'='*80}\n")
    
    matches = 0
    total = 0
    details = []
    
    for var_name, pred in all_responses.items():
        if var_name in user_gold.index:
            gold_value = user_gold[var_name]
            
            if pd.notna(gold_value):
                gold_value = int(gold_value)
                total += 1
                
                # Get gold label
                gold_label = None
                if var_name in TEST_QUESTIONS:
                    for resp in TEST_QUESTIONS[var_name]["responses"]:
                        if resp["value"] == gold_value:
                            gold_label = resp["label"]
                            break
                
                match = pred['value'] == gold_value
                if match:
                    matches += 1
                
                details.append({
                    "variable": var_name,
                    "question": TEST_QUESTIONS[var_name]["question"],
                    "gold_value": int(gold_value),
                    "gold_label": gold_label,
                    "pred_value": int(pred['value']),
                    "pred_label": str(pred['label']),
                    "match": bool(match),
                    "confidence": str(pred['confidence']),
                    "reasoning": str(pred['reasoning'])
                })
                
                status = "✅" if match else "❌"
                print(f"{status} {var_name}: Gold={gold_value}, Pred={pred['value']} (conf={pred['confidence']})")
    
    accuracy = matches / total if total > 0 else 0
    
    print(f"\n{'='*80}")
    print(f"ACCURACY: {accuracy:.1%} ({matches}/{total})")
    print(f"{'='*80}\n")
    
    # Save results
    output = {
        "case_id": int(case_id),
        "platform": platform,
        "profile": profile,
        "accuracy": float(accuracy),
        "matches": int(matches),
        "total": int(total),
        "details": details,
        "gpt_interactions": all_interactions
    }
    
    output_file = f"demographic_test_{platform}_case_{case_id}.json"
    
    try:
        with open(output_file, 'w') as f:
            json.dump(output, f, indent=2, ensure_ascii=False)
        print(f"Results saved to: {output_file}\n")
    except Exception as e:
        print(f"Error saving to {output_file}: {e}")
        # Try saving without GPT interactions as fallback
        output_minimal = {
            "case_id": int(case_id),
            "platform": platform,
            "profile": profile,
            "accuracy": float(accuracy),
            "matches": int(matches),
            "total": int(total),
            "details": details
        }
        fallback_file = f"demographic_test_{platform}_case_{case_id}_minimal.json"
        with open(fallback_file, 'w') as f:
            json.dump(output_minimal, f, indent=2, ensure_ascii=False)
        print(f"Saved minimal version to: {fallback_file}\n")
    
    return output


def test_all_platform_users(platform="reddit", batch_size=30):
    """Test all users from a specific platform."""
    import pandas as pd
    
    print(f"\n{'='*80}")
    print(f"TESTING ALL USERS - PLATFORM: {platform.upper()}")
    print(f"{'='*80}\n")
    
    # Load platform data
    if platform == "reddit":
        social_file = "data/ipsos_reddit_user_profiles_posts.csv"
    else:
        social_file = "data/ipsos_twitter_user_profiles_posts.csv"
    
    # Get all available case IDs
    social_df = pd.read_csv(social_file)
    case_ids = social_df['case_id'].unique()
    
    print(f"Found {len(case_ids)} users in {platform} dataset")
    print(f"Starting tests...\n")
    
    results = []
    failed_cases = []
    
    for i, case_id in enumerate(case_ids, 1):
        print(f"\n[{i}/{len(case_ids)}] Testing case {case_id}...")
        
        try:
            result = test_case(case_id, batch_size=batch_size, platform=platform)
            results.append(result)
            print(f"✅ Case {case_id}: {result['accuracy']:.1%} ({result['matches']}/{result['total']})")
        except Exception as e:
            print(f"❌ Case {case_id} FAILED: {e}")
            failed_cases.append({"case_id": case_id, "error": str(e)})
    
    # Summary
    print(f"\n{'='*80}")
    print(f"SUMMARY - {platform.upper()}")
    print(f"{'='*80}\n")
    
    if results:
        accuracies = [r['accuracy'] for r in results]
        total_matches = sum(r['matches'] for r in results)
        total_questions = sum(r['total'] for r in results)
        
        print(f"Successful cases: {len(results)}/{len(case_ids)}")
        print(f"Failed cases: {len(failed_cases)}")
        print(f"Mean accuracy: {sum(accuracies)/len(accuracies):.1%}")
        print(f"Min accuracy: {min(accuracies):.1%}")
        print(f"Max accuracy: {max(accuracies):.1%}")
        print(f"Total correct: {total_matches}/{total_questions}")
        
        if failed_cases:
            print(f"\nFailed case IDs: {[c['case_id'] for c in failed_cases]}")
    
    # Save summary
    summary = {
        "platform": platform,
        "total_cases": len(case_ids),
        "successful_cases": len(results),
        "failed_cases": len(failed_cases),
        "mean_accuracy": sum(r['accuracy'] for r in results) / len(results) if results else 0,
        "total_matches": sum(r['matches'] for r in results),
        "total_questions": sum(r['total'] for r in results),
        "failed_case_details": failed_cases,
        "per_case_results": [
            {
                "case_id": r['case_id'],
                "accuracy": r['accuracy'],
                "matches": r['matches'],
                "total": r['total']
            }
            for r in results
        ]
    }
    
    summary_file = f"demographic_test_{platform}_all_users_summary.json"
    with open(summary_file, 'w') as f:
        json.dump(summary, f, indent=2)
    
    print(f"\nSummary saved to: {summary_file}")
    print(f"Individual results saved as: demographic_test_{platform}_case_*.json")
    
    return results


def test_all_platforms(num_cases=10, batch_size=30):
    """Test limited number of cases across both platforms."""
    import pandas as pd
    
    print(f"\n{'='*80}")
    print(f"TESTING BOTH PLATFORMS - {num_cases} CASES EACH")
    print(f"{'='*80}\n")
    
    results = []
    
    # Load both platform data
    for platform in ["reddit", "twitter"]:
        print(f"\n{'#'*80}")
        print(f"PLATFORM: {platform.upper()}")
        print(f"{'#'*80}\n")
        
        if platform == "reddit":
            social_file = "data/ipsos_reddit_user_profiles_posts.csv"
        else:
            social_file = "data/ipsos_twitter_user_profiles_posts.csv"
        
        # Get available case IDs
        social_df = pd.read_csv(social_file)
        case_ids = social_df['case_id'].unique()[:num_cases]
        
        print(f"Testing {len(case_ids)} cases from {platform}...")
        print(f"Case IDs: {case_ids.tolist()}\n")
        
        for case_id in case_ids:
            try:
                result = test_case(case_id, batch_size=batch_size, platform=platform)
                results.append(result)
                print(f"✅ {platform} Case {case_id}: {result['accuracy']:.1%}\n")
            except Exception as e:
                print(f"❌ {platform} Case {case_id} FAILED: {e}\n")
                import traceback
                traceback.print_exc()
    
    # Summary
    print(f"\n{'='*80}")
    print("FINAL SUMMARY")
    print(f"{'='*80}\n")
    
    reddit_results = [r for r in results if r['platform'] == 'reddit']
    twitter_results = [r for r in results if r['platform'] == 'twitter']
    
    if reddit_results:
        reddit_acc = sum(r['accuracy'] for r in reddit_results) / len(reddit_results)
        print(f"Reddit: {len(reddit_results)} cases, Mean accuracy: {reddit_acc:.1%}")
    
    if twitter_results:
        twitter_acc = sum(r['accuracy'] for r in twitter_results) / len(twitter_results)
        print(f"Twitter: {len(twitter_results)} cases, Mean accuracy: {twitter_acc:.1%}")
    
    overall_acc = sum(r['accuracy'] for r in results) / len(results) if results else 0
    print(f"\nOverall: {len(results)} cases, Mean accuracy: {overall_acc:.1%}")
    
    # Save summary
    summary = {
        "total_cases": len(results),
        "reddit_cases": len(reddit_results),
        "twitter_cases": len(twitter_results),
        "overall_accuracy": overall_acc,
        "reddit_accuracy": reddit_acc if reddit_results else None,
        "twitter_accuracy": twitter_acc if twitter_results else None,
        "results": results
    }
    
    with open("demographic_test_both_platforms_summary.json", 'w') as f:
        json.dump(summary, f, indent=2)
    
    print(f"\nSummary saved to: demographic_test_both_platforms_summary.json")
    
    return results


if __name__ == "__main__":
    import sys
    import pandas as pd
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  Single case:    python standalone_demographic_test.py <case_id> [--platform reddit|twitter]")
        print("  All users:      python standalone_demographic_test.py --all-users --platform <reddit|twitter>")
        print("  Sample cases:   python standalone_demographic_test.py --sample [--num-cases N]")
        print("\nExamples:")
        print("  python standalone_demographic_test.py 22")
        print("  python standalone_demographic_test.py 22 --platform twitter")
        print("  python standalone_demographic_test.py --all-users --platform reddit")
        print("  python standalone_demographic_test.py --all-users --platform twitter")
        print("  python standalone_demographic_test.py --sample --num-cases 10")
        sys.exit(1)
    
    # Parse arguments
    if sys.argv[1] == "--all-users":
        # Test all users from one platform
        if "--platform" not in sys.argv:
            print("Error: --platform required with --all-users")
            print("Example: python standalone_demographic_test.py --all-users --platform reddit")
            sys.exit(1)
        idx = sys.argv.index("--platform")
        platform = sys.argv[idx + 1]
        test_all_platform_users(platform=platform)
    elif sys.argv[1] == "--sample":
        # Test sample from both platforms
        num_cases = 10  # default
        if "--num-cases" in sys.argv:
            idx = sys.argv.index("--num-cases")
            num_cases = int(sys.argv[idx + 1])
        test_all_platforms(num_cases=num_cases)
    else:
        # Single case
        case_id = int(sys.argv[1])
        platform = "reddit"  # default
        if "--platform" in sys.argv:
            idx = sys.argv.index("--platform")
            platform = sys.argv[idx + 1]
        test_case(case_id, platform=platform)
