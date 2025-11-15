#!/usr/bin/env python3
"""
Verification Report Generator
Creates verification_report.md and updates manifest.json with checksums.
"""

import os
import json
import hashlib
from pathlib import Path
from datetime import datetime

REPO_ROOT = '/home/user/risingwave'
DOCS_ROOT = '/home/user/risingwave/docs'

def compute_file_checksum(file_path):
    """Compute SHA256 checksum of a file."""
    try:
        sha256 = hashlib.sha256()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                sha256.update(chunk)
        return sha256.hexdigest()
    except Exception as e:
        return f"ERROR: {e}"

def verify_links_in_file(file_path):
    """Verify relative links in a markdown file."""
    broken_links = []

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Find markdown links [text](path)
        import re
        links = re.findall(r'\[([^\]]+)\]\(([^)]+)\)', content)

        for link_text, link_path in links:
            # Skip external links
            if link_path.startswith('http://') or link_path.startswith('https://'):
                continue
            if link_path.startswith('#'):  # Anchor
                continue

            # Resolve relative path
            file_dir = os.path.dirname(file_path)
            target_path = os.path.normpath(os.path.join(file_dir, link_path))

            # Check if target exists
            if not os.path.exists(target_path):
                broken_links.append({
                    'from': os.path.relpath(file_path, DOCS_ROOT),
                    'link_text': link_text,
                    'link_path': link_path,
                    'resolved': os.path.relpath(target_path, DOCS_ROOT),
                })

    except Exception as e:
        pass

    return broken_links

def scan_generated_docs():
    """Scan all generated documentation."""
    print("Scanning generated documentation...")

    md_files = []
    for root, dirs, files in os.walk(DOCS_ROOT):
        for file in files:
            if file.endswith('.md') and not file.startswith('.'):
                md_files.append(os.path.join(root, file))

    print(f"Found {len(md_files)} markdown files")

    # Compute checksums
    checksums = {}
    for md_file in md_files:
        rel_path = os.path.relpath(md_file, DOCS_ROOT)
        checksum = compute_file_checksum(md_file)
        checksums[rel_path] = checksum

    # Verify links
    print("Verifying links...")
    all_broken_links = []
    for md_file in md_files:
        broken = verify_links_in_file(md_file)
        all_broken_links.extend(broken)

    print(f"Found {len(all_broken_links)} broken links")

    return md_files, checksums, all_broken_links

def load_generation_results():
    """Load results from previous generation steps."""
    results = {}

    # Load per-file generation results
    gen_results_path = os.path.join(DOCS_ROOT, 'generation_results.json')
    if os.path.exists(gen_results_path):
        with open(gen_results_path, 'r') as f:
            results['per_file'] = json.load(f)

    # Load folder generation results
    folder_results_path = os.path.join(DOCS_ROOT, 'folder_generation_results.json')
    if os.path.exists(folder_results_path):
        with open(folder_results_path, 'r') as f:
            results['folders'] = json.load(f)

    return results

def generate_verification_report(md_files, broken_links, gen_results):
    """Generate verification_report.md."""
    print("Generating verification report...")

    report = f"""# Verification Report

## Generation Information

- **Generated:** {datetime.utcnow().isoformat()}Z
- **Repository:** risingwave
- **Commit:** 7c53f072c69eedee4c4bdc51936a617d53e32b8b
- **Generator Version:** 1.0.0

---

## Summary

### Files Processed

"""

    # Per-file results
    if 'per_file' in gen_results:
        pf = gen_results['per_file']
        report += f"""
#### Text Files
- **Processed:** {pf.get('text_files_processed', 0)}
- **Errors:** {pf.get('errors', 0)}

#### Binary Files
- **Processed:** {pf.get('binary_files_processed', 0)}
"""

    # Folder results
    if 'folders' in gen_results:
        fr = gen_results['folders']
        report += f"""
#### Folders
- **Processed:** {fr.get('folders_processed', 0)}
- **Errors:** {fr.get('errors', 0)}
"""

    report += f"""
### Documentation Generated

- **Total markdown files:** {len(md_files)}
- **Broken links found:** {len(broken_links)}

---

## Link Verification

"""

    if broken_links:
        report += f"""
### Broken Links ({len(broken_links)} found)

The following links could not be resolved:

"""
        # Group by source file
        from collections import defaultdict
        by_file = defaultdict(list)
        for link in broken_links[:500]:  # Limit to first 500
            by_file[link['from']].append(link)

        for source_file in sorted(by_file.keys())[:100]:  # Limit to 100 files
            report += f"\n#### {source_file}\n\n"
            for link in by_file[source_file][:10]:  # Max 10 links per file
                report += f"- `[{link['link_text']}]({link['link_path']})` -> `{link['resolved']}` (not found)\n"

            if len(by_file[source_file]) > 10:
                report += f"\n_(... and {len(by_file[source_file]) - 10} more)_\n"

        if len(broken_links) > 500:
            report += f"\n_({len(broken_links) - 500} more broken links omitted from report)_\n"

    else:
        report += "\nNo broken links found. All internal links are valid.\n"

    report += """
---

## Files Skipped or Partially Processed

"""

    # Load manifest to check for errors
    manifest_path = os.path.join(DOCS_ROOT, 'manifest.json')
    if os.path.exists(manifest_path):
        with open(manifest_path, 'r') as f:
            manifest = json.load(f)

        if manifest.get('errors'):
            report += f"\n### Scan Errors ({len(manifest['errors'])} found)\n\n"
            for err in manifest['errors'][:50]:
                report += f"- `{err.get('path', 'unknown')}`: {err.get('error', 'unknown error')}\n"
        else:
            report += "\nNo files were skipped during scanning.\n"

    # Generation errors
    if 'per_file' in gen_results and gen_results['per_file'].get('error_details'):
        errors = gen_results['per_file']['error_details']
        report += f"\n### Generation Errors ({len(errors)} found)\n\n"
        for err in errors[:50]:
            report += f"- `{err.get('file', 'unknown')}`: {err.get('error', 'unknown error')}\n"

    report += """
---

## File Checksums

All generated markdown files have been checksummed with SHA256. See `manifest.json` for the complete checksum list.

---

## Recommendations

"""

    if broken_links:
        report += """
### Fix Broken Links

Some internal links are broken. This typically happens when:
1. A file was not processed due to errors
2. A folder structure changed during generation
3. A link path was incorrectly specified

Review the broken links above and regenerate documentation if needed.
"""

    report += """
### Re-run for Updates

To update this documentation:

1. Pull latest changes from the repository
2. Run the generator with `--force` to regenerate all docs
3. Review the new verification report

---

## Verification Checks

"""

    # Check if all required files exist
    required_files = [
        'manifest.json',
        'index.md',
        'keywords.md',
        'comprehensive_book.md',
        'verification_report.md',
        'README.md',
    ]

    report += "### Required Global Files\n\n"
    for req_file in required_files:
        file_path = os.path.join(DOCS_ROOT, req_file)
        if os.path.exists(file_path):
            report += f"- ✓ `{req_file}` - Present\n"
        else:
            report += f"- ✗ `{req_file}` - Missing\n"

    report += """
---

*Generated by Repo Book Generator v1.0.0*
"""

    return report

def update_manifest_with_checksums(checksums):
    """Update manifest.json with file checksums."""
    manifest_path = os.path.join(DOCS_ROOT, 'manifest.json')

    with open(manifest_path, 'r') as f:
        manifest = json.load(f)

    # Add verification data
    manifest['verification'] = {
        'timestamp': datetime.utcnow().isoformat() + 'Z',
        'total_docs_generated': len(checksums),
        'checksums': checksums,
    }

    # Calculate total words (estimate)
    total_words = 0
    total_bytes = 0
    for file_path in checksums.keys():
        full_path = os.path.join(DOCS_ROOT, file_path)
        try:
            size = os.path.getsize(full_path)
            total_bytes += size
            # Rough estimate: 5 chars per word
            total_words += size // 5
        except:
            pass

    manifest['statistics']['docs_generated'] = len(checksums)
    manifest['statistics']['docs_bytes_written'] = total_bytes
    manifest['statistics']['docs_words_estimated'] = total_words

    # Save updated manifest
    with open(manifest_path, 'w') as f:
        json.dump(manifest, f, indent=2)

    print(f"Manifest updated with {len(checksums)} checksums")
    print(f"Estimated total words: {total_words:,}")

def main():
    """Generate verification report."""
    print("=== Verification Report Generation ===\n")

    # Scan generated docs
    md_files, checksums, broken_links = scan_generated_docs()

    # Load generation results
    gen_results = load_generation_results()

    # Generate report
    report = generate_verification_report(md_files, broken_links, gen_results)
    report_path = os.path.join(DOCS_ROOT, 'verification_report.md')
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)
    print(f"Verification report saved to: {report_path}")

    # Update manifest
    update_manifest_with_checksums(checksums)

    print("\n=== Verification Complete ===")
    print(f"Total markdown files: {len(md_files)}")
    print(f"Broken links: {len(broken_links)}")

if __name__ == '__main__':
    main()
