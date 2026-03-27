#!/usr/bin/env python3
"""
FileOrganizer - Smart file management tool
"""

import os
import sys
import shutil
import hashlib
import argparse
from pathlib import Path
from collections import defaultdict
from typing import Dict, List, Set


class FileOrganizer:
    """Main file organizer class"""
    
    # File type categories
    CATEGORIES = {
        'images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.webp'],
        'documents': ['.pdf', '.doc', '.docx', '.txt', '.md', '.rtf', '.odt'],
        'videos': ['.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.webm'],
        'audio': ['.mp3', '.wav', '.flac', '.aac', '.ogg', '.m4a'],
        'archives': ['.zip', '.rar', '.7z', '.tar', '.gz', '.bz2'],
        'code': ['.py', '.js', '.java', '.cpp', '.c', '.h', '.html', '.css'],
        'spreadsheets': ['.xlsx', '.xls', '.csv', '.ods'],
    }
    
    def __init__(self, directory: str):
        self.directory = Path(directory)
        if not self.directory.exists():
            raise ValueError(f"Directory does not exist: {directory}")
    
    def organize(self, dry_run: bool = False) -> Dict[str, int]:
        """Organize files by type into subdirectories"""
        stats = defaultdict(int)
        
        for file_path in self.directory.iterdir():
            if file_path.is_file():
                category = self._get_category(file_path.suffix.lower())
                if category:
                    target_dir = self.directory / category
                    if not dry_run:
                        target_dir.mkdir(exist_ok=True)
                        shutil.move(str(file_path), str(target_dir / file_path.name))
                    stats[category] += 1
        
        return dict(stats)
    
    def _get_category(self, extension: str) -> str:
        """Get category for file extension"""
        for category, extensions in self.CATEGORIES.items():
            if extension in extensions:
                return category
        return 'others'
    
    def rename_batch(self, pattern: str, dry_run: bool = False) -> int:
        """Batch rename files with pattern"""
        files = sorted([f for f in self.directory.iterdir() if f.is_file()])
        count = 0
        
        for index, file_path in enumerate(files, 1):
            new_name = pattern.format(index=index, name=file_path.stem, ext=file_path.suffix)
            if not dry_run:
                file_path.rename(self.directory / new_name)
            count += 1
        
        return count
    
    def find_duplicates(self) -> Dict[str, List[Path]]:
        """Find duplicate files by hash"""
        hashes = defaultdict(list)
        
        for file_path in self.directory.rglob('*'):
            if file_path.is_file():
                file_hash = self._hash_file(file_path)
                hashes[file_hash].append(file_path)
        
        return {h: paths for h, paths in hashes.items() if len(paths) > 1}
    
    def _hash_file(self, file_path: Path) -> str:
        """Calculate MD5 hash of file"""
        hash_md5 = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()


def main():
    parser = argparse.ArgumentParser(description='FileOrganizer - Smart file management')
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Organize command
    organize_parser = subparsers.add_parser('organize', help='Organize files by type')
    organize_parser.add_argument('directory', help='Directory to organize')
    organize_parser.add_argument('--dry-run', action='store_true', help='Preview without changes')
    
    # Rename command
    rename_parser = subparsers.add_parser('rename', help='Batch rename files')
    rename_parser.add_argument('directory', help='Directory containing files')
    rename_parser.add_argument('--pattern', required=True, help='Rename pattern (e.g., "file_{index}")')
    rename_parser.add_argument('--dry-run', action='store_true', help='Preview without changes')
    
    # Duplicates command
    dup_parser = subparsers.add_parser('duplicates', help='Find duplicate files')
    dup_parser.add_argument('directory', help='Directory to scan')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    organizer = FileOrganizer(args.directory)
    
    if args.command == 'organize':
        stats = organizer.organize(dry_run=args.dry_run)
        print(f"{'[DRY RUN] ' if args.dry_run else ''}Organized files:")
        for category, count in stats.items():
            print(f"  {category}: {count} files")
    
    elif args.command == 'rename':
        count = organizer.rename_batch(args.pattern, dry_run=args.dry_run)
        print(f"{'[DRY RUN] ' if args.dry_run else ''}Renamed {count} files")
    
    elif args.command == 'duplicates':
        duplicates = organizer.find_duplicates()
        if duplicates:
            print(f"Found {len(duplicates)} sets of duplicates:")
            for hash_val, paths in duplicates.items():
                print(f"\n  Hash: {hash_val[:8]}...")
                for path in paths:
                    print(f"    - {path}")
        else:
            print("No duplicates found")


if __name__ == '__main__':
    main()
