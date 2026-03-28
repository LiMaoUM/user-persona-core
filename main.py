import os
import argparse
import pandas as pd
import json
import datetime
from dotenv import load_dotenv
from src.llm_client import LLMClient
from src.painter import build_user_profile_from_posts
from src.reasoner import reason_from_persona

def main():
    load_dotenv()
    
    parser = argparse.ArgumentParser(description="Persona Painter and Reasoner")
    parser.add_argument("--provider", type=str, default="openai", choices=["openai", "anthropic", "google"], help="LLM provider")
    parser.add_argument("--model", type=str, help="Model name (optional, defaults to provider specific default)")
    args = parser.parse_args()

    provider = args.provider
    model = args.model

    if not model:
        if provider == "openai":
            model = "gpt-5.1"
        elif provider == "anthropic":
            model = "claude-3-5-sonnet-20241022"
        elif provider == "google":
            model = "gemini-3-pro-preview"

    print(f"Using provider: {provider}, model: {model}")

    try:
        client = LLMClient(provider=provider, model=model)
    except ValueError as e:
        print(f"Error initializing client: {e}")
        return

    print("Loading data...")
    try:
        # Load a sample of the data to avoid memory issues if it's huge
        df = pd.read_csv('data/ipsos_reddit_user_profiles_posts.csv', nrows=10)
    except FileNotFoundError:
        print("Error: Data file not found.")
        return

    # Pick the first user
    if "profile_timeline_string" not in df.columns:
        print("Error: Column 'profile_timeline_string' not found in CSV.")
        print("Available columns:", df.columns.tolist())
        return

    if "case_id" not in df.columns:
        print("Warning: 'case_id' column not found. Using index as ID.")
        df['case_id'] = df.index

    os.makedirs("results", exist_ok=True)
    os.makedirs("log", exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    error_log_filename = f"log/error_log_{timestamp}.txt"

    for index, row in df.iterrows():
        case_id = row['case_id']
        posts = row["profile_timeline_string"]
        
        print(f"\n=== Processing User Case ID: {case_id} ===")
        print("=== Step 1: Persona Painter ===")
        print("Synthesizing persona from posts...")
        
        try:
            painter_result = build_user_profile_from_posts(client, posts)
            profile = painter_result["profile_json"]
            narrative = painter_result["narrative"]
            
            print("\nGenerated Narrative:")
            print(narrative)
            
            # Save profile to disk
            filename = f"results/persona_output_{provider}_{case_id}_{timestamp}.json"
            
            with open(filename, "w") as f:
                json.dump(painter_result, f, indent=2)
            print(f"\nPersona saved to {filename}")

            print("\n=== Step 2: Persona Reasoner ===")
            question = "What is your opinion on the current state of social media regulation?"
            print(f"Asking persona: {question}")
            
            reasoner_result = reason_from_persona(client, profile, narrative, question)
            
            print("\nPersona Response:")
            print(reasoner_result["response"])
            print("\nReasoning:")
            print(reasoner_result["reasoning"])

        except Exception as e:
            error_msg = f"Error processing user {case_id}: {e}"
            print(error_msg)
            with open(error_log_filename, "a") as f:
                f.write(f"[{datetime.datetime.now()}] {error_msg}\n")
            continue

if __name__ == "__main__":
    main()
