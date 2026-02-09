import os
import sys
import json
import argparse
from dotenv import load_dotenv
from openai import OpenAI
from datetime import datetime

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

def get_batch_status(batch_id, client):
    """Get the current status of a batch."""
    try:
        batch = client.batches.retrieve(batch_id)
        return {
            'status': batch.status,
            'completed': batch.request_counts.completed,
            'failed': batch.request_counts.failed,
            'total': batch.request_counts.total,
            'created_at': datetime.fromtimestamp(batch.created_at).strftime('%Y-%m-%d %H:%M:%S'),
            'expires_at': datetime.fromtimestamp(batch.expires_at).strftime('%Y-%m-%d %H:%M:%S') if batch.expires_at else None
        }
    except Exception as e:
        print(f"Error getting batch status: {str(e)}")
        return None

def display_status(status):
    """Display batch status in a formatted way."""
    print("\nBatch Status:")
    print("-" * 50)
    for key, value in status.items():
        print(f"{key.replace('_', ' ').title()}: {value}")

def delete_batch(batch_id, client, force=False):
    """Delete a batch job."""
    try:
        status = get_batch_status(batch_id, client)
        if not status:
            return
        
        display_status(status)
        
        # Confirm deletion
        if not force:
            confirm = input("\nAre you sure you want to DELETE this batch? This cannot be undone [y/N]: ")
            if confirm.lower() != 'y':
                print("Deletion aborted.")
                return
        
        print("\nDeleting batch...")
        # Note: This is a placeholder as the API doesn't currently support batch deletion
        # When API adds support, implement the deletion here
        print("Batch deletion is not yet supported by the API")
        
    except Exception as e:
        print(f"Error deleting batch: {str(e)}")

def cancel_batch(batch_id, client, force=False):
    """Cancel a batch job."""
    try:
        status = get_batch_status(batch_id, client)
        if not status:
            return
        
        display_status(status)
        
        # If batch is already completed/failed/expired/cancelled
        if status['status'] in ['completed', 'failed', 'expired', 'cancelled']:
            print(f"\nBatch is already in {status['status']} state. No need to cancel.")
            return
        
        # Confirm cancellation
        if not force:
            confirm = input("\nAre you sure you want to cancel this batch? [y/N]: ")
            if confirm.lower() != 'y':
                print("Cancellation aborted.")
                return
        
        print("\nCancelling batch...")
        client.batches.cancel(batch_id)
        print("Batch cancellation initiated. It may take up to 10 minutes to complete.")
        
    except Exception as e:
        print(f"Error cancelling batch: {str(e)}")

def print_usage():
    """Print script usage instructions."""
    print("""
Batch Control Usage:
------------------
1. Check batch status (default):
   python batch_control.py <batch_id>

2. Cancel a batch:
   python batch_control.py <batch_id> --cancel
   python batch_control.py <batch_id> --cancel --force

3. Delete a batch:
   python batch_control.py <batch_id> --delete
   python batch_control.py <batch_id> --delete --force

Examples:
--------
python batch_control.py batch_abc123
python batch_control.py batch_abc123 --cancel
python batch_control.py batch_abc123 --delete --force
""")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description='Manage OpenAI batch jobs - Status, cancellation, and deletion',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument('batch_id', nargs='?', type=str, help='ID of the batch to manage')
    parser.add_argument('--cancel', action='store_true', help='Cancel the batch')
    parser.add_argument('--delete', action='store_true', help='Delete the batch')
    parser.add_argument('--force', action='store_true', help='Force action without confirmation')
    
    args = parser.parse_args()

    if not args.batch_id:
        print_usage()
        sys.exit(1)

    client = initialize_client()

    if args.delete:
        delete_batch(args.batch_id, client, args.force)
    elif args.cancel:
        cancel_batch(args.batch_id, client, args.force)
    else:
        status = get_batch_status(args.batch_id, client)
        if status:
            display_status(status)
