import os
import sys
import re
import json
import time
import argparse
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
import pandas as pd
from tqdm import tqdm

def print_usage():
    """Print script usage instructions."""
    print("""
Translation Processing Usage:
-------------------------
Process and download results from a translation batch.

Required:
  batch_id        The batch ID from translate_prepare.py

Optional arguments:
  --column TEXT   Name for the translated text column (default: text_english)
  --retry SEC     Seconds between status checks (default: 10)
  --no-wait       Don't wait for completion, just check status

Examples:
--------
python translate_process.py batch_abc123
python translate_process.py batch_abc123 --column translated_content
python translate_process.py batch_abc123 --retry 30
python translate_process.py batch_abc123 --no-wait
""")

def initialize_client():
    """Initialize OpenAI client with validation."""
    load_dotenv()
    api_key = os.getenv('OPENAI_API_KEY')
    
    if not api_key:
        print("Error: OPENAI_API_KEY not found in .env file")
        print("\nPlease:")
        print("1. Create a .env file in this directory")
        print("2. Add your OpenAI API key: OPENAI_API_KEY=your-key-here")
        sys.exit(1)
    
    return OpenAI(api_key=api_key)

def load_batch_info(batch_id, client):
    """Load and validate batch information.

    Looks for batch info in batch_info/batch_{batch_id}.json first,
    falls back to batch_info.json for backward compatibility.
    """
    try:
        batch = client.batches.retrieve(batch_id)

        # Try batch_info/ directory first, then legacy batch_info.json
        info = None
        batch_info_path = Path('batch_info') / f"batch_{batch_id}.json"
        legacy_path = Path('batch_info.json')

        for path in [batch_info_path, legacy_path]:
            if path.exists():
                with open(path, 'r') as f:
                    loaded = json.load(f)
                    if loaded.get('batch_id') == batch_id:
                        info = loaded
                        break
                    else:
                        print(f"Warning: {path} contains different batch ID")

        if info is None:
            print("Warning: No matching local batch info found")
            print("Will try to proceed using batch information from API")
            info = {
                'batch_id': batch_id,
                'input_file_id': batch.input_file_id,
                'total_requests': batch.request_counts.total,
                'csv_filename': 'unknown.csv'
            }

        return info, batch

    except Exception as e:
        print(f"Error retrieving batch information: {str(e)}")
        sys.exit(1)

def wait_for_batch_completion(batch_id, total_requests, client, retry_seconds):
    """Wait for the batch to complete with a progress bar."""
    print("Checking batch status...")
    pbar = tqdm(total=total_requests, desc="Processing translations")
    
    while True:
        batch = client.batches.retrieve(batch_id)
        current_completed = batch.request_counts.completed
        pbar.n = current_completed
        pbar.refresh()
        
        print(f"\nStatus: {batch.status}")
        print(f"Completed: {current_completed}/{total_requests}")
        print(f"Failed: {batch.request_counts.failed}")
        
        if batch.status == "completed":
            pbar.close()
            return batch
        elif batch.status in ["failed", "expired", "cancelled"]:
            pbar.close()
            print("\nBatch failed!")
            print(f"Status: {batch.status}")
            print(f"Failed requests: {batch.request_counts.failed}")
            sys.exit(1)
        
        # If --no-wait flag is used, exit after status check
        if retry_seconds == 0:
            pbar.close()
            sys.exit(0)
        
        time.sleep(retry_seconds)

def download_results(batch, client):
    """Download and parse the batch results."""
    print("\nDownloading results...")
    response = client.files.content(batch.output_file_id)
    results = []
    
    for line in response.text.strip().split('\n'):
        result = json.loads(line)
        # Parse custom_id format: original_{row_id}_split_{index}_of_{total}
        match = re.match(r'original_(\d+)_split_(\d+)_of_(\d+)', result['custom_id'])
        if not match:
            print(f"Warning: Could not parse custom_id: {result['custom_id']}")
            continue
        results.append({
            'original_row_id': int(match.group(1)),
            'split_index': int(match.group(2)),
            'total_splits': int(match.group(3)),
            'translated_text': result['response']['body']['choices'][0]['message']['content']
        })
    
    return results

def create_translated_csv(results, batch_info, translated_column):
    """Create a new CSV with the translated content."""
    print("\nCreating translated CSV...")
    
    # Read the original CSV (from original_csvs, not output_csvs)
    original_csv_path = os.path.join('original_csvs', batch_info['csv_filename'])
    try:
        df = pd.read_csv(original_csv_path)
        print(f"Using original CSV from: {original_csv_path}")
    except FileNotFoundError:
        print(f"Warning: Original CSV not found at {original_csv_path}")
        print("Will create new CSV with just the translations")
        df = pd.DataFrame()
    
    # Group results by original_row_id
    translations = {}
    for result in results:
        row_id = result['original_row_id']
        if row_id not in translations:
            translations[row_id] = [None] * result['total_splits']
        translations[row_id][result['split_index']] = result['translated_text']
    
    # Combine chunks for each original row
    combined_translations = {}
    for row_id, chunks in translations.items():
        # Verify all chunks are present
        if None in chunks:
            print(f"Warning: Missing chunks for row {row_id}")
            continue
        combined_translations[row_id] = ' '.join(chunks)
    
    # Add translations to DataFrame
    if len(df) > 0:
        df[translated_column] = df.index.map(combined_translations)
    else:
        # Create new DataFrame if original wasn't found
        df = pd.DataFrame({
            'row_id': list(combined_translations.keys()),
            translated_column: list(combined_translations.values())
        })
    
    # Save to new CSV
    output_dir = 'translated_csvs'
    os.makedirs(output_dir, exist_ok=True)
    
    output_path = os.path.join(
        output_dir,
        f"translated_{batch_info['csv_filename']}"
    )
    df.to_csv(output_path, index=False)
    
    print(f"\nTranslated CSV saved to: {output_path}")
    return output_path

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description='Process translation batch results',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument('batch_id', nargs='?', type=str, help='Batch ID from translate_prepare.py')
    parser.add_argument('--column', default='text_english', help='Name for the translated text column')
    parser.add_argument('--retry', type=int, default=10, help='Seconds between status checks')
    parser.add_argument('--no-wait', action='store_true', help='Just check status, don\'t wait for completion')
    
    if len(sys.argv) == 1:
        print_usage()
        sys.exit(0)
    
    args = parser.parse_args()
    
    try:
        # Initialize client
        client = initialize_client()
        
        # Load batch information
        batch_info, batch = load_batch_info(args.batch_id, client)
        
        # Wait for batch completion with progress bar
        retry_seconds = 0 if args.no_wait else args.retry
        batch = wait_for_batch_completion(args.batch_id, batch_info['total_requests'], client, retry_seconds)
        
        if not args.no_wait:
            # Download and process results
            results = download_results(batch, client)
            
            # Create translated CSV
            output_path = create_translated_csv(results, batch_info, args.column)
        
        print("\nTranslation processing complete!")
        
    except Exception as e:
        print(f"\nError: {str(e)}")
        sys.exit(1)
