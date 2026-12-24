import sys
from pathlib import Path

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

def update_token_references_in_file(filepath):
    """Replace token_ with tk_ in file content"""
    content = filepath.read_text(encoding='utf-8')
    updated_content = content.replace('token_', 'tk_')
    filepath.write_text(updated_content, encoding='utf-8')
    print(f"✅ Updated: {filepath}")

# Update all token files (their id: and decomposes_to: fields)
for token_dir in ['_system/tokens', '_agent/tokens']:
    token_path = Path(token_dir)
    if token_path.exists():
        for token_file in token_path.glob('*.md'):
            update_token_references_in_file(token_file)

# Update all pattern files (their requires_token: fields)
for pattern_dir in ['_system/patterns', '_agent/patterns']:
    pattern_path = Path(pattern_dir)
    if pattern_path.exists():
        for pattern_file in pattern_path.glob('*.md'):
            update_token_references_in_file(pattern_file)

print("\n🔄 All token references updated!")
