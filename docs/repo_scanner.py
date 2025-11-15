#!/usr/bin/env python3
"""
Repository Scanner and Classifier
Scans repository, classifies files, and builds initial manifest.
"""

import os
import json
import hashlib
import mimetypes
from pathlib import Path
from collections import defaultdict
from datetime import datetime

# Binary file extensions to skip for content analysis
BINARY_EXTENSIONS = {
    '.png', '.jpg', '.jpeg', '.gif', '.bmp', '.ico', '.svg',
    '.pdf', '.zip', '.tar', '.gz', '.bz2', '.xz', '.7z',
    '.exe', '.dll', '.so', '.dylib', '.a', '.o',
    '.wasm', '.class', '.pyc', '.pyo',
    '.ttf', '.otf', '.woff', '.woff2', '.eot',
    '.mp3', '.mp4', '.avi', '.mov', '.wav',
    '.db', '.sqlite', '.sqlite3',
    '.lock',  # Cargo.lock and similar are technically text but very large/generated
}

# Text file extensions to prioritize
TEXT_EXTENSIONS = {
    '.rs', '.py', '.js', '.ts', '.jsx', '.tsx',
    '.c', '.cpp', '.h', '.hpp', '.cc',
    '.java', '.scala', '.kt', '.go',
    '.md', '.txt', '.rst', '.adoc',
    '.yaml', '.yml', '.toml', '.json', '.xml',
    '.proto', '.sql', '.sh', '.bash', '.zsh',
    '.css', '.scss', '.sass', '.html', '.htm',
    '.vim', '.el', '.lua',
    '.rb', '.php', '.pl', '.r',
    '.cmake', '.mk', '.gradle',
    '.graphql', '.gql',
}

def get_file_info(file_path):
    """Get detailed info about a file."""
    try:
        stat = os.stat(file_path)
        size = stat.st_size
        ext = Path(file_path).suffix.lower()

        # Classify file type
        if ext in BINARY_EXTENSIONS:
            file_type = 'binary'
        elif ext in TEXT_EXTENSIONS:
            file_type = 'text'
        elif size > 100 * 1024 * 1024:  # >100MB
            file_type = 'large_blob'
        else:
            # Try to guess from content (first few bytes)
            try:
                with open(file_path, 'rb') as f:
                    header = f.read(512)
                    # Check for null bytes (binary indicator)
                    if b'\x00' in header:
                        file_type = 'binary'
                    else:
                        file_type = 'text'
            except:
                file_type = 'unknown'

        return {
            'path': file_path,
            'size': size,
            'extension': ext,
            'type': file_type,
            'mtime': stat.st_mtime,
        }
    except Exception as e:
        return {
            'path': file_path,
            'error': str(e),
            'type': 'error',
        }

def scan_repository(repo_root):
    """Scan repository and classify all files."""
    print(f"Scanning repository at: {repo_root}")

    files_by_type = defaultdict(list)
    files_by_dir = defaultdict(list)
    total_size = 0
    errors = []

    # Read file list
    with open('/tmp/repo_files.txt', 'r') as f:
        file_list = [line.strip() for line in f if line.strip()]

    print(f"Processing {len(file_list)} files...")

    for i, file_path in enumerate(file_list):
        if i % 500 == 0:
            print(f"  Progress: {i}/{len(file_list)} files processed...")

        info = get_file_info(file_path)

        if 'error' in info:
            errors.append(info)
            continue

        file_type = info['type']
        files_by_type[file_type].append(info)

        # Track by directory
        dir_path = str(Path(file_path).parent)
        files_by_dir[dir_path].append(info)

        total_size += info.get('size', 0)

    # Statistics
    stats = {
        'total_files': len(file_list),
        'total_size_bytes': total_size,
        'total_size_mb': round(total_size / (1024 * 1024), 2),
        'by_type': {k: len(v) for k, v in files_by_type.items()},
        'errors': len(errors),
        'unique_directories': len(files_by_dir),
        'unique_extensions': len(set(info.get('extension', '') for files in files_by_type.values() for info in files)),
    }

    print("\n=== Scan Results ===")
    print(f"Total files: {stats['total_files']}")
    print(f"Total size: {stats['total_size_mb']} MB")
    print(f"Files by type:")
    for ftype, count in stats['by_type'].items():
        print(f"  {ftype}: {count}")
    print(f"Unique directories: {stats['unique_directories']}")
    print(f"Errors: {stats['errors']}")

    return {
        'files_by_type': files_by_type,
        'files_by_dir': files_by_dir,
        'stats': stats,
        'errors': errors,
    }

def build_manifest(repo_root, scan_results, commit_sha):
    """Build initial manifest.json"""
    manifest = {
        'generator_version': '1.0.0',
        'repo_name': 'risingwave',
        'repo_source': repo_root,
        'commit_sha': commit_sha,
        'scan_timestamp': datetime.utcnow().isoformat() + 'Z',
        'statistics': scan_results['stats'],
        'files_by_type': {k: [f['path'] for f in v] for k, v in scan_results['files_by_type'].items()},
        'directories': sorted(scan_results['files_by_dir'].keys()),
        'errors': scan_results['errors'],
    }

    # Save manifest
    manifest_path = os.path.join(repo_root, 'docs', 'manifest.json')
    with open(manifest_path, 'w') as f:
        json.dump(manifest, f, indent=2)

    print(f"\nManifest saved to: {manifest_path}")
    return manifest

if __name__ == '__main__':
    repo_root = '/home/user/risingwave'
    commit_sha = '7c53f072c69eedee4c4bdc51936a617d53e32b8b'

    # Scan
    scan_results = scan_repository(repo_root)

    # Build manifest
    manifest = build_manifest(repo_root, scan_results, commit_sha)

    print("\n=== Scan Complete ===")
    print(f"Text files to document: {scan_results['stats']['by_type'].get('text', 0)}")
    print(f"Binary files (metadata only): {scan_results['stats']['by_type'].get('binary', 0)}")
