import os
import sys
import json
import argparse
from dotenv import load_dotenv
from openai import OpenAI
from tqdm import tqdm

def print_usage():
    """Print script usage instructions."""
    print("""
OpenAI Files Management Usage:
--------------------------
Manage files in your OpenAI account.

Commands:
  --list              List all files
  --download ID       Download a file by ID
  --delete ID         Delete a file by ID
  --filter TYPE       Filter files by purpose (e.g., 'batch', 'fine-tune')
  --output PATH       Custom output path for downloads

Examples:
--------
1. List all files:
   python openai_files.py --list

2. List batch files only:
   python openai_files.py --list --filter batch

3. Download a file:
   python openai_files.py --download file_abc123
   python openai_files.py --download file_abc123 --output custom_name.jsonl

4. Delete a file:
   python openai_files.py --delete file_abc123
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

def list_files(client, purpose_filter=None):
    """List all files in OpenAI account."""
    try:
        files = client.files.list()
        filtered_files = [f for f in files if not purpose_filter or f.purpose == purpose_filter]
        
        if not filtered_files:
            print("\nNo files found" + (f" with purpose '{purpose_filter}'" if purpose_filter else ""))
            return
        
        print("\nAvailable Files:")
        print("-" * 80)
        print(f"{'ID':<25} {'Filename':<30} {'Purpose':<15} {'Size (bytes)':<10}")
        print("-" * 80)
        
        for file in filtered_files:
            print(f"{file.id:<25} {file.filename:<30} {file.purpose:<15} {file.bytes:<10}")
    
    except Exception as e:
        print(f"Error listing files: {str(e)}")
        sys.exit(1)

def delete_file(file_id, client):
    """Delete a file by ID."""
    try:
        file_info = client.files.retrieve(file_id)
        
        # Confirm deletion
        print(f"\nFile to delete:")
        print(f"ID: {file_info.id}")
        print(f"Name: {file_info.filename}")
        print(f"Purpose: {file_info.purpose}")
        
        confirm = input("\nAre you sure you want to delete this file? [y/N]: ")
        if confirm.lower() != 'y':
            print("Deletion cancelled.")
            return
        
        client.files.delete(file_id)
        print(f"\nSuccessfully deleted file: {file_info.filename} ({file_id})")
        
    except Exception as e:
        print(f"Error deleting file: {str(e)}")
        sys.exit(1)

def download_file(file_id, output_path, client):
    """Download a specific file by ID."""
    try:
        # Get file info first
        file_info = client.files.retrieve(file_id)
        
        # If no output path specified, use the original filename
        if not output_path:
            output_path = file_info.filename
        
        # Download file content
        print(f"\nDownloading file: {file_info.filename}")
        response = client.files.content(file_id)
        
        # Write to file with progress bar
        total_size = file_info.bytes
        with open(output_path, 'wb') as f:
            with tqdm(total=total_size, unit='B', unit_scale=True, desc="Progress") as pbar:
                for chunk in response.iter_bytes(chunk_size=8192):
                    f.write(chunk)
                    pbar.update(len(chunk))
        
        print(f"\nFile downloaded successfully to: {output_path}")
        
        # If it's a JSONL file, show a preview
        if output_path.endswith('.jsonl'):
            print("\nFile Preview (first 3 lines):")
            print("-" * 80)
            with open(output_path, 'r') as f:
                for i, line in enumerate(f):
                    if i >= 3:
                        break
                    print(json.loads(line))
        
    except Exception as e:
        print(f"Error downloading file: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description='Manage OpenAI files - List, download, and delete',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument('--list', action='store_true', help='List all files')
    parser.add_argument('--download', type=str, help='Download file by ID')
    parser.add_argument('--output', type=str, help='Output path for downloaded file')
    parser.add_argument('--delete', type=str, help='Delete file by ID')
    parser.add_argument('--filter', type=str, help='Filter files by purpose (e.g., batch)')
    
    if len(sys.argv) == 1:
        print_usage()
        sys.exit(0)
    
    args = parser.parse_args()
    
    # Initialize client
    client = initialize_client()
    
    if args.list:
        list_files(client, args.filter)
    elif args.download:
        download_file(args.download, args.output, client)
    elif args.delete:
        delete_file(args.delete, client)
    else:
        print_usage()
