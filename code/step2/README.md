# Text Translation Pipeline

A comprehensive system for processing and translating large text datasets using OpenAI's Batch API. This project provides tools for text splitting, batch translation management, and file handling with progress tracking.

## 🌟 Features

- 📄 Smart text splitting with sentence boundary detection
- 🚀 Batch processing for efficient translations
- 📊 Progress tracking with tqdm
- 🔄 Asynchronous translation using OpenAI's Batch API
- 💾 Preserves original CSV structure and metadata
- 🛠️ Comprehensive file and batch management tools

## 🔧 Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd translate
```

2. (Optional) Create and activate a virtual environment:
```bash
python -m venv myvenv
source myvenv/bin/activate  # On Windows: myvenv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up your OpenAI API key:
Create a `.env` file in the project root:
```bash
OPENAI_API_KEY=your-api-key-here
```

## 📁 Project Structure

```
.
├── text_splitter.py       # Splits large texts into manageable chunks
├── translate_prepare.py   # Prepares and submits translation batches
├── translate_process.py   # Processes completed translations
├── batch_control.py      # Manages batch jobs (status/cancellation)
├── openai_files.py       # Handles OpenAI file operations
├── requirements.txt      # Project dependencies
├── .env                  # Environment configuration
├── original_csvs/        # Input CSV files
├── output_csvs/          # Split text chunks
└── translated_csvs/      # Final translated files
```

## 📚 Usage Guide

### 1. Text Splitting

The `text_splitter.py` script processes CSV files, splitting large text fields into smaller chunks while preserving sentence boundaries:

```bash
python text_splitter.py
```

- Reads files from `original_csvs/`
- Splits text at sentence boundaries
- Maintains context and readability by splitting at "."
- Saves processed files to `output_csvs/`

### 2. Translation Preparation

Use `translate_prepare.py` to create a translation batch:

```bash
python translate_prepare.py output_csvs/your_file.csv
```

Features:
- Creates a JSONL file with translation requests
- Uploads to OpenAI's Batch API
- Provides a batch ID for tracking
- Shows progress with tqdm

### 3. Translation Processing

Monitor and process translations with `translate_process.py`:

```bash
python translate_process.py batch_id_here
```

- Monitors translation progress
- Downloads results when complete
- Creates final CSV with translations
- Preserves all original data

### 4. Batch Control

Manage batch jobs with `batch_control.py`:

```bash
# View batch status (default behavior)
python batch_control.py batch_id

# Cancel a batch (with confirmation)
python batch_control.py batch_id --cancel

# Force cancel without confirmation
python batch_control.py batch_id --cancel --force

# Delete a batch (with confirmation)
python batch_control.py batch_id --delete

# Force delete without confirmation
python batch_control.py batch_id --delete --force
```

Running any script without parameters or with incorrect usage will display helpful usage instructions.

### 5. File Management

Handle OpenAI files with `openai_files.py`:

```bash
# List all files
python openai_files.py --list

# Download a file
python openai_files.py --download file_id
python openai_files.py --download file_id --output custom_name.jsonl

# Delete a file
python openai_files.py --delete file_id
```

## 📊 Example Workflow

1. Place your CSV file in `original_csvs/`
2. Split the text:
   ```bash
   python text_splitter.py
   ```

3. Create a translation batch:
   ```bash
   python translate_prepare.py output_csvs/your_file.csv
   # Note the batch_id from output
   ```

4. Process the translations:
   ```bash
   python translate_process.py your_batch_id
   ```

5. Find your translated file in `translated_csvs/`

## 🔍 Monitoring & Management

Monitor your translation progress:
```bash
# Check batch status
python batch_control.py batch_id --status

# List all OpenAI files
python openai_files.py --list

# Download specific results
python openai_files.py --download file_id
```

## ⚠️ Important Notes

1. Keep your API key secure in the `.env` file
2. Monitor batch progress to avoid timeouts (24-hour limit)
3. Use batch_control.py to manage long-running jobs
4. Check openai_files.py to manage storage

## 🚀 Performance Considerations

- The Batch API offers 50% cost reduction compared to synchronous APIs
- Higher rate limits for batch processing
- Each batch can handle up to 50,000 requests
- Maximum file size: 200MB per batch

## 💡 Tips

1. Use `--status` flag to check batch progress before cancelling
2. Monitor file storage with `openai_files.py --list`
3. Keep original files for reference
4. Use meaningful batch names in your tracking system

## 🔒 Security

- Never commit your `.env` file
- Regularly rotate your API keys
- Monitor batch usage and costs
- Clean up unnecessary files

## 🤝 Contributing

Feel free to:
- Report issues
- Suggest improvements
- Submit pull requests

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.
