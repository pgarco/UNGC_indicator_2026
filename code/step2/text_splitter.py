import os
import sys
import argparse
import pandas as pd
import tiktoken
from tqdm import tqdm

def print_usage():
    """Print script usage instructions."""
    print("""
Text Splitter Usage:
-----------------
Split CSV files with long text into smaller chunks at sentence boundaries.

1. Basic usage (uses default settings):
   python text_splitter.py

2. Specify custom settings:
   python text_splitter.py --input-dir original_csvs --output-dir output_csvs --column text_col --limit 8000

Arguments:
  --input-dir   Directory containing input CSV files (default: original_csvs)
  --output-dir  Directory for output CSV files (default: output_csvs)
  --column      Name of the text column to split (default: text)
  --limit       Maximum tokens per chunk (default: 6000)

Examples:
--------
python text_splitter.py
python text_splitter.py --limit 8000
python text_splitter.py --column content --limit 4000
""")

def initialize_settings(args):
    """Initialize settings from command line arguments."""
    settings = {
        'input_dir': args.input_dir,
        'output_dir': args.output_dir,
        'text_column': args.column,
        'token_limit': args.limit
    }
    
    # Create output directory
    os.makedirs(settings['output_dir'], exist_ok=True)
    
    # Verify input directory exists
    if not os.path.exists(settings['input_dir']):
        print(f"Error: Input directory '{settings['input_dir']}' not found.")
        print("\nMake sure to:")
        print(f"1. Create the '{settings['input_dir']}' directory")
        print("2. Place your CSV files in it")
        print("\nOr specify a different input directory with --input-dir")
        sys.exit(1)
    
    # Initialize tokenizer
    settings['tokenizer'] = tiktoken.get_encoding("cl100k_base")
    
    return settings

def split_text_into_chunks(text, token_limit, tokenizer):
    """Splits text into chunks of at most `token_limit` tokens, trying to split at sentence boundaries."""
    tokens = tokenizer.encode(text)
    chunks = []
    start = 0
    
    while start < len(tokens):
        # If remaining tokens are within limit, add them all
        if len(tokens) - start <= token_limit:
            chunk = tokens[start:]
            chunks.append(tokenizer.decode(chunk))
            break
            
        # Get a chunk of maximum allowed size
        end = start + token_limit
        chunk_tokens = tokens[start:end]
        chunk_text = tokenizer.decode(chunk_tokens)
        
        # Look for the last period in the chunk
        # We'll look in the last 20% of the text to find a good split point
        search_area = int(len(chunk_text) * 0.2)
        last_period = chunk_text[:-search_area].rfind('.')
        
        if last_period != -1:
            # Found a period, split at that point (add 1 to include the period)
            split_text = chunk_text[:last_period + 1]
            # Calculate how many tokens we actually used
            used_tokens = len(tokenizer.encode(split_text))
            chunks.append(split_text)
            start += used_tokens
        else:
            # No good split point found, use the whole chunk
            chunks.append(chunk_text)
            start += len(chunk_tokens)
    
    return chunks

def process_csv(file_path, settings):
    """Reads a CSV, splits long text fields into multiple rows, and saves the new CSV."""
    try:
        df = pd.read_csv(file_path)
        
        if settings['text_column'] not in df.columns:
            print(f"\nError: Column '{settings['text_column']}' not found in {file_path}")
            print(f"Available columns: {', '.join(df.columns)}")
            print(f"Use --column to specify the correct column name")
            return False
        
        new_rows = []
        
        for _, row in tqdm(df.iterrows(), total=len(df), desc="Processing rows"):
            text = str(row[settings['text_column']])
            text_chunks = split_text_into_chunks(text, settings['token_limit'], settings['tokenizer'])
            
            for i, chunk in enumerate(text_chunks):
                new_row = row.copy()
                # Preserve original index for reconstruction
                new_row['original_row_id'] = row.name
                new_row[settings['text_column']] = chunk
                new_row['split_index'] = i  # Split index for this chunk
                new_row['total_splits'] = len(text_chunks)  # Total chunks for this row
                new_rows.append(new_row)
    
        # Create new DataFrame with split rows
        new_df = pd.DataFrame(new_rows)
        
        # Save to output folder
        output_file = os.path.join(settings['output_dir'], os.path.basename(file_path))
        new_df.to_csv(output_file, index=False)
        print(f"Processed and saved: {output_file}")
        return True
        
    except Exception as e:
        print(f"\nError processing {file_path}: {str(e)}")
        return False

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description='Split CSV files with long text into smaller chunks',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument('--input-dir', default='original_csvs', help='Input directory containing CSV files')
    parser.add_argument('--output-dir', default='output_csvs', help='Output directory for processed files')
    parser.add_argument('--column', default='text', help='Name of the text column to split')
    parser.add_argument('--limit', type=int, default=6000, help='Maximum tokens per chunk')
    
    if len(sys.argv) == 1:
        print_usage()
        sys.exit(0)
    
    args = parser.parse_args()
    settings = initialize_settings(args)
    
    # Process all CSVs in the input folder
    csv_files = [f for f in os.listdir(settings['input_dir']) if f.endswith('.csv')]
    
    if not csv_files:
        print(f"\nNo CSV files found in '{settings['input_dir']}'")
        print("Please add CSV files to process")
        sys.exit(1)
    
    success_count = 0
    for filename in tqdm(csv_files, desc="Processing files"):
        if process_csv(os.path.join(settings['input_dir'], filename), settings):
            success_count += 1
    
    print(f"\nProcessing complete. Successfully processed {success_count} of {len(csv_files)} files.")
