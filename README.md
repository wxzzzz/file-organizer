# FileOrganizer

A simple yet powerful Python tool for organizing and managing files.

## Features

- 🗂️ Auto-organize files by type (images, documents, videos, etc.)
- ✏️ Batch rename files with patterns
- 🔍 Find and remove duplicate files
- 🚀 Simple CLI interface

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
# Organize files in a directory
python organizer.py organize /path/to/directory

# Batch rename files
python organizer.py rename /path/to/directory --pattern "photo_{index}"

# Find duplicates
python organizer.py duplicates /path/to/directory
```

## Requirements

- Python 3.8+
- See requirements.txt

## License

MIT
