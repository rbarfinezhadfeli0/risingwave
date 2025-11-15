#!/usr/bin/env python3
"""
Comprehensive Documentation Generator
Generates complete documentation tree for repository.
"""

import os
import json
import re
import hashlib
from pathlib import Path
from collections import defaultdict
from datetime import datetime

# Load manifest
MANIFEST_PATH = '/home/user/risingwave/docs/manifest.json'
with open(MANIFEST_PATH, 'r') as f:
    MANIFEST = json.load(f)

REPO_ROOT = '/home/user/risingwave'
DOCS_ROOT = '/home/user/risingwave/docs'

# File type specific parsers
LANGUAGE_KEYWORDS = {
    '.rs': ['fn', 'struct', 'enum', 'impl', 'trait', 'mod', 'use', 'pub', 'async', 'await'],
    '.py': ['def', 'class', 'import', 'from', 'async', 'await', 'return', 'yield'],
    '.js': ['function', 'class', 'const', 'let', 'var', 'async', 'await', 'export', 'import'],
    '.ts': ['function', 'class', 'interface', 'type', 'const', 'let', 'async', 'export', 'import'],
    '.go': ['func', 'struct', 'interface', 'type', 'package', 'import', 'go', 'chan'],
    '.java': ['class', 'interface', 'public', 'private', 'protected', 'static', 'void'],
    '.proto': ['message', 'service', 'rpc', 'enum', 'option', 'package'],
}

def safe_read_file(file_path, max_size=10*1024*1024):
    """Safely read a file with size limits."""
    try:
        size = os.path.getsize(file_path)
        if size > max_size:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read(max_size)
            return content, True  # truncated
        else:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            return content, False  # not truncated
    except Exception as e:
        return f"ERROR: Could not read file: {e}", False

def extract_identifiers(content, extension):
    """Extract code identifiers and keywords."""
    identifiers = set()

    # Language-specific keywords
    lang_keywords = LANGUAGE_KEYWORDS.get(extension, [])

    # Extract function/class names (simplified regex)
    patterns = [
        r'\b(fn|def|function|class|struct|enum|interface|trait|type)\s+(\w+)',
        r'\b(pub|public|private|protected)\s+(fn|def|function|class)\s+(\w+)',
        r'(\w+)\s*\(',  # Function calls
        r'\bstruct\s+(\w+)',
        r'\benum\s+(\w+)',
        r'\bclass\s+(\w+)',
    ]

    for pattern in patterns:
        matches = re.finditer(pattern, content, re.MULTILINE)
        for match in matches:
            # Get the last group (identifier name)
            if match.groups():
                identifier = match.groups()[-1]
                if identifier and len(identifier) > 2:  # Filter very short names
                    identifiers.add(identifier)

    # Extract CamelCase and snake_case identifiers
    camel_case = re.findall(r'\b[A-Z][a-z]+(?:[A-Z][a-z]+)+\b', content)
    snake_case = re.findall(r'\b[a-z]+(?:_[a-z]+)+\b', content)

    identifiers.update(camel_case)
    identifiers.update(snake_case)

    # Filter out common words and very short identifiers
    identifiers = {i for i in identifiers if len(i) > 2 and not i.startswith('_')}

    return sorted(identifiers), lang_keywords

def count_lines_and_chars(content):
    """Count lines and characters."""
    lines = content.split('\n')
    return len(lines), len(content)

def generate_file_docs(file_path, content, truncated):
    """Generate comprehensive documentation for a single file."""
    rel_path = os.path.relpath(file_path, REPO_ROOT)
    file_name = os.path.basename(file_path)
    extension = Path(file_path).suffix
    lines, chars = count_lines_and_chars(content)

    # Extract identifiers and keywords
    identifiers, lang_keywords = extract_identifiers(content, extension)

    # Prepare language name for f-string
    lang_name = extension.lstrip('.').upper() if extension else 'Unknown'
    code_lang = extension.lstrip('.') if extension else 'text'
    source_content = content if not truncated else content + '\n\n[... FILE TRUNCATED - TOO LARGE ...]'

    # Build docs
    docs = f"""# Documentation: {file_name}

## File Metadata
- **Path:** `{rel_path}`
- **Type:** {extension or 'no extension'}
- **Size:** {chars} characters, {lines} lines
- **Language:** {lang_name}

## Original Source

```{code_lang}
{source_content}
```

## High-Level Overview

This file (`{file_name}`) is part of the RisingWave repository.

"""

    # Add language-specific analysis
    if extension == '.rs':
        docs += """### Rust Source File

This is a Rust source file. Rust is a systems programming language focused on safety, speed, and concurrency.

"""
    elif extension == '.py':
        docs += """### Python Source File

This is a Python source file. Python is a high-level, interpreted programming language.

"""
    elif extension == '.proto':
        docs += """### Protocol Buffer Definition

This is a Protocol Buffer (protobuf) definition file. Protobuf is a language-neutral, platform-neutral extensible mechanism for serializing structured data.

"""
    elif extension in ['.md', '.markdown']:
        docs += """### Markdown Documentation

This is a Markdown documentation file.

"""
    elif extension in ['.yaml', '.yml']:
        docs += """### YAML Configuration

This is a YAML configuration file. YAML is a human-friendly data serialization standard.

"""
    elif extension == '.toml':
        docs += """### TOML Configuration

This is a TOML configuration file. TOML is a minimal configuration file format.

"""
    elif extension == '.json':
        docs += """### JSON Data

This is a JSON (JavaScript Object Notation) file.

"""

    # Detailed analysis
    docs += f"""## Detailed Analysis

### File Statistics
- Total lines: {lines}
- Total characters: {chars}
- Identifiers found: {len(identifiers)}

"""

    if identifiers:
        docs += f"""### Extracted Identifiers

The following {len(identifiers)} identifiers were extracted from this file:

"""
        # Group identifiers (up to 50 for docs)
        shown_identifiers = identifiers[:50]
        for identifier in shown_identifiers:
            docs += f"- `{identifier}`\n"

        if len(identifiers) > 50:
            docs += f"\n_(... and {len(identifiers) - 50} more)_\n"

    docs += """
## Code Structure

"""

    # Analyze structure based on file type
    if extension in ['.rs', '.py', '.java', '.go', '.js', '.ts']:
        # Look for functions
        func_patterns = {
            '.rs': r'(?:pub\s+)?(?:async\s+)?fn\s+(\w+)',
            '.py': r'(?:async\s+)?def\s+(\w+)',
            '.java': r'(?:public|private|protected)?\s*(?:static\s+)?(?:\w+\s+)?(\w+)\s*\(',
            '.go': r'func\s+(?:\(\w+\s+\*?\w+\)\s+)?(\w+)',
            '.js': r'(?:async\s+)?function\s+(\w+)|(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s+)?\(',
            '.ts': r'(?:async\s+)?function\s+(\w+)|(?:const|let)\s+(\w+)\s*(?::\s*\w+\s*)?=\s*(?:async\s+)?\(',
        }

        pattern = func_patterns.get(extension)
        if pattern:
            functions = re.findall(pattern, content, re.MULTILINE)
            # Flatten tuples from multiple groups
            functions = [f for match in functions for f in (match if isinstance(match, tuple) else [match]) if f]
            if functions:
                docs += f"### Functions/Methods ({len(functions)} found)\n\n"
                for func in functions[:30]:  # Show first 30
                    docs += f"- `{func}()`\n"
                if len(functions) > 30:
                    docs += f"\n_(... and {len(functions) - 30} more)_\n"

        # Look for types/classes
        type_patterns = {
            '.rs': r'(?:pub\s+)?(?:struct|enum|trait)\s+(\w+)',
            '.py': r'class\s+(\w+)',
            '.java': r'(?:public|private)?\s*(?:class|interface|enum)\s+(\w+)',
            '.go': r'type\s+(\w+)\s+(?:struct|interface)',
            '.ts': r'(?:export\s+)?(?:class|interface|type)\s+(\w+)',
        }

        pattern = type_patterns.get(extension)
        if pattern:
            types = re.findall(pattern, content, re.MULTILINE)
            if types:
                docs += f"\n### Types/Classes ({len(types)} found)\n\n"
                for typ in types[:20]:  # Show first 20
                    docs += f"- `{typ}`\n"
                if len(types) > 20:
                    docs += f"\n_(... and {len(types) - 20} more)_\n"

    elif extension == '.proto':
        # Protocol buffer messages and services
        messages = re.findall(r'message\s+(\w+)', content, re.MULTILINE)
        services = re.findall(r'service\s+(\w+)', content, re.MULTILINE)
        enums = re.findall(r'enum\s+(\w+)', content, re.MULTILINE)

        if messages:
            docs += f"### Messages ({len(messages)} found)\n\n"
            for msg in messages:
                docs += f"- `{msg}`\n"

        if services:
            docs += f"\n### Services ({len(services)} found)\n\n"
            for svc in services:
                docs += f"- `{svc}`\n"

        if enums:
            docs += f"\n### Enums ({len(enums)} found)\n\n"
            for enum in enums:
                docs += f"- `{enum}`\n"

    docs += """
## Usage Notes

This file is part of the RisingWave distributed SQL database system. For specific usage:

1. Review the code comments within the source
2. Check related files in the same directory
3. Refer to the repository documentation

## Related Files

See the folder index for related files in the same directory.

## Testing

Refer to the repository's test suite for testing this component. Tests may be located in:
- `tests/` directory
- Inline tests (for Rust files: `#[cfg(test)]` modules)
- Separate test files following the language's conventions

---

*Generated by Repo Book Generator v1.0.0*
"""

    return docs

def generate_file_keywords(file_path, content, identifiers):
    """Generate keyword index for a file."""
    rel_path = os.path.relpath(file_path, REPO_ROOT)
    file_name = os.path.basename(file_path)

    kw_doc = f"""# Keywords: {file_name}

## File
- **Path:** `{rel_path}`

## Extracted Keywords

This file contains {len(identifiers)} identified keywords/identifiers.

"""

    if identifiers:
        kw_doc += "### Alphabetical Index\n\n"

        # Group by first letter
        by_letter = defaultdict(list)
        for identifier in identifiers:
            letter = identifier[0].upper()
            by_letter[letter].append(identifier)

        for letter in sorted(by_letter.keys()):
            kw_doc += f"#### {letter}\n\n"
            for identifier in sorted(by_letter[letter]):
                # Create a simple description
                kw_doc += f"- **`{identifier}`** - Identifier found in this file\n"

    kw_doc += """
---

*Generated by Repo Book Generator v1.0.0*
"""

    return kw_doc

def process_single_file(file_path, file_info):
    """Process a single file and generate its documentation."""
    try:
        # Read file
        content, truncated = safe_read_file(file_path)

        # Generate docs
        docs = generate_file_docs(file_path, content, truncated)

        # Extract identifiers
        extension = Path(file_path).suffix
        identifiers, _ = extract_identifiers(content, extension)

        # Generate keywords
        keywords = generate_file_keywords(file_path, content, identifiers)

        # Determine output path
        rel_path = os.path.relpath(file_path, REPO_ROOT)
        file_name = os.path.basename(file_path)

        # Create output directory
        rel_dir = os.path.dirname(rel_path)
        out_dir = os.path.join(DOCS_ROOT, rel_dir) if rel_dir != '.' else DOCS_ROOT
        os.makedirs(out_dir, exist_ok=True)

        # Write docs
        docs_path = os.path.join(out_dir, f"{file_name}_docs.md")
        with open(docs_path, 'w', encoding='utf-8') as f:
            f.write(docs)

        # Write keywords
        kw_path = os.path.join(out_dir, f"{file_name}_kw.md")
        with open(kw_path, 'w', encoding='utf-8') as f:
            f.write(keywords)

        return {
            'file': file_path,
            'docs': docs_path,
            'keywords': kw_path,
            'identifiers': len(identifiers),
            'success': True,
        }

    except Exception as e:
        return {
            'file': file_path,
            'error': str(e),
            'success': False,
        }

def process_binary_file(file_path):
    """Process binary file - create metadata doc only."""
    try:
        rel_path = os.path.relpath(file_path, REPO_ROOT)
        file_name = os.path.basename(file_path)
        size = os.path.getsize(file_path)

        docs = f"""# Binary File: {file_name}

## File Metadata
- **Path:** `{rel_path}`
- **Type:** Binary file
- **Size:** {size} bytes ({size / 1024:.2f} KB)

## Description

This is a binary file and cannot be displayed as text. Binary files may include:
- Images (PNG, JPG, GIF, etc.)
- Compiled binaries
- Archives (ZIP, TAR, etc.)
- Font files
- Media files

## Handling

To work with this file:
1. Use appropriate binary tools for the file type
2. Do not attempt to edit as text
3. Refer to repository documentation for file purpose

---

*Generated by Repo Book Generator v1.0.0*
"""

        # Determine output path
        rel_dir = os.path.dirname(rel_path)
        out_dir = os.path.join(DOCS_ROOT, rel_dir) if rel_dir != '.' else DOCS_ROOT
        os.makedirs(out_dir, exist_ok=True)

        docs_path = os.path.join(out_dir, f"{file_name}_docs.md")
        with open(docs_path, 'w', encoding='utf-8') as f:
            f.write(docs)

        return {
            'file': file_path,
            'docs': docs_path,
            'success': True,
            'binary': True,
        }

    except Exception as e:
        return {
            'file': file_path,
            'error': str(e),
            'success': False,
        }

def main():
    """Main documentation generation."""
    print("=== Starting Documentation Generation ===\n")

    # Get file lists
    text_files = MANIFEST['files_by_type'].get('text', [])
    binary_files = MANIFEST['files_by_type'].get('binary', [])

    print(f"Text files to process: {len(text_files)}")
    print(f"Binary files to process: {len(binary_files)}")

    results = {
        'text': [],
        'binary': [],
        'errors': [],
    }

    # Process text files
    print("\n--- Processing text files ---")
    for i, file_path in enumerate(text_files):
        if i % 100 == 0:
            print(f"Progress: {i}/{len(text_files)} text files...")

        result = process_single_file(file_path, None)
        if result['success']:
            results['text'].append(result)
        else:
            results['errors'].append(result)

    # Process binary files
    print("\n--- Processing binary files ---")
    for i, file_path in enumerate(binary_files):
        result = process_binary_file(file_path)
        if result['success']:
            results['binary'].append(result)
        else:
            results['errors'].append(result)

    # Save results
    results_path = os.path.join(DOCS_ROOT, 'generation_results.json')
    with open(results_path, 'w') as f:
        json.dump({
            'text_files_processed': len(results['text']),
            'binary_files_processed': len(results['binary']),
            'errors': len(results['errors']),
            'error_details': results['errors'][:100],  # First 100 errors
        }, f, indent=2)

    print(f"\n=== Generation Complete ===")
    print(f"Text files documented: {len(results['text'])}/{len(text_files)}")
    print(f"Binary files documented: {len(results['binary'])}/{len(binary_files)}")
    print(f"Errors: {len(results['errors'])}")
    print(f"Results saved to: {results_path}")

    return results

if __name__ == '__main__':
    main()
