import os
import sys
import json
import argparse
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
import pandas as pd
from tqdm import tqdm

def print_usage():
    """Print script usage instructions."""
    print("""
Translation Preparation Usage:
-------------------------
Create a translation batch from a CSV file using OpenAI's Batch API.

Required:
  csv_path        Path to the CSV file to translate

Optional arguments:
  --column TEXT   Name of the text column to translate (default: text)
  --model MODEL   OpenAI model to use (default: gpt-4o-mini)
  --temp FLOAT    Temperature for translation (0.0-1.0, default: 0.3)

Examples:
--------
python translate_prepare.py output_csvs/myfile.csv
python translate_prepare.py output_csvs/myfile.csv --column content
python translate_prepare.py output_csvs/myfile.csv --model gpt-4o --temp 0.5
""")

def validate_settings(args):
    """Validate settings and API key."""
    # Load environment variables
    load_dotenv()
    api_key = os.getenv('OPENAI_API_KEY')
    
    if not api_key:
        print("Error: OPENAI_API_KEY not found in .env file")
        print("\nPlease:")
        print("1. Create a .env file in this directory")
        print("2. Add your OpenAI API key: OPENAI_API_KEY=your-key-here")
        sys.exit(1)
    
    # Initialize client
    client = OpenAI(api_key=api_key)
    
    # Validate CSV file
    if not os.path.exists(args.csv_path):
        print(f"Error: CSV file not found: {args.csv_path}")
        sys.exit(1)
    
    try:
        df = pd.read_csv(args.csv_path)
        if args.column not in df.columns:
            print(f"\nError: Column '{args.column}' not found in {args.csv_path}")
            print(f"Available columns: {', '.join(df.columns)}")
            print("\nUse --column to specify the correct column name")
            sys.exit(1)
    except Exception as e:
        print(f"Error reading CSV file: {str(e)}")
        sys.exit(1)
    
    return client, df

def create_translation_request(text, custom_id, model, temperature):
    """Create a translation request for a single text."""
    return {
        "custom_id": custom_id,
        "method": "POST",
        "url": "/v1/chat/completions",
        "body": {
            "model": model,
            "messages": [
                {"role": "system", "content": "You are a high-quality translator. Translate the text to English, maintaining the original meaning and tone."},
                {"role": "user", "content": text}
            ],
            "temperature": temperature
        }
    }

def create_batch_file(df, column, model, temperature):
    """Create a JSONL file with translation requests for each text in the CSV."""
    
    # Create a temporary JSONL file
    jsonl_path = 'translation_requests.jsonl'
    total_rows = len(df)
    
    print("Creating translation requests...")
    with open(jsonl_path, 'w', encoding='utf-8') as f:
        for index, row in tqdm(df.iterrows(), total=total_rows, desc="Creating requests"):
            # Create a custom ID that includes original row ID and split index
            custom_id = f"original_{row['original_row_id']}_split_{row['split_index']}_of_{row['total_splits']}"
            request = create_translation_request(
                text=row[column],
                custom_id=custom_id,
                model=model,
                temperature=temperature
            )
            f.write(json.dumps(request) + '\n')
    
    return jsonl_path, df.shape[0]

def submit_batch(client, jsonl_path, total_requests, csv_path):
    """Submit the JSONL file to OpenAI's batch processing API."""
    print("\nUploading file to OpenAI...")
    with open(jsonl_path, 'rb') as f:
        file = client.files.create(
            file=f,
            purpose="batch"
        )
    
    print(f"File uploaded with ID: {file.id}")
    print("Creating batch job...")
    
    batch = client.batches.create(
        input_file_id=file.id,
        endpoint="/v1/chat/completions",
        completion_window="24h"
    )
    
    # Save batch information to batch_info/ directory with unique name
    batch_info = {
        'batch_id': batch.id,
        'input_file_id': file.id,
        'total_requests': total_requests,
        'csv_filename': os.path.basename(csv_path)
    }

    batch_info_dir = Path('batch_info')
    batch_info_dir.mkdir(exist_ok=True)
    batch_info_path = batch_info_dir / f"batch_{batch.id}.json"
    with open(batch_info_path, 'w') as f:
        json.dump(batch_info, f, indent=2)
    
    print(f"\nBatch created successfully!")
    print(f"Batch ID: {batch.id}")
    print(f"Total requests: {total_requests}")
    print("\nUse this Batch ID with process_results.py to retrieve translations")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Create a translation batch from a CSV file')
    parser.add_argument('csv_path', type=str, help='Path to the CSV file to translate')
    parser.add_argument('--column', default='text', help='Name of the text column to translate')
    parser.add_argument('--model', default='gpt-4o-mini', help='OpenAI model to use')
    parser.add_argument('--temp', type=float, default=0.3, help='Temperature for translation (0.0-1.0)')
    
    if len(sys.argv) == 1:
        print_usage()
        sys.exit(0)
    
    args = parser.parse_args()
    
    # Validate settings and get client
    client, df = validate_settings(args)

    # Create and submit batch
    jsonl_path, total_requests = create_batch_file(df, args.column, args.model, args.temp)
    try:
        submit_batch(client, jsonl_path, total_requests, args.csv_path)
        # Cleanup the temporary JSONL file only on success
        if os.path.exists('translation_requests.jsonl'):
            os.remove('translation_requests.jsonl')
    except Exception as e:
        print(f"\nError submitting batch: {e}")
        print(f"JSONL file preserved at: {jsonl_path}")
        sys.exit(1)
