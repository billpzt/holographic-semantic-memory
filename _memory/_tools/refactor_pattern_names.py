import sys
from pathlib import Path

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

def update_pattern_references_in_file(filepath):
    """Replace pattern_ with pt_ in file content"""
    content = filepath.read_text(encoding='utf-8')
    updated_content = content.replace('pattern_', 'pt_')
    filepath.write_text(updated_content, encoding='utf-8')
    print(f"✅ Updated: {filepath}")

# Update all pattern files (their id: fields)
for pattern_dir in ['_system/patterns', '_agent/patterns']:
    pattern_path = Path(pattern_dir)
    if pattern_path.exists():
        for pattern_file in pattern_path.glob('*.md'):
            update_pattern_references_in_file(pattern_file)

# Update any instance files that reference patterns
instance_path = Path('_agent/instances')
if instance_path.exists():
    for instance_file in instance_path.glob('*.md'):
        update_pattern_references_in_file(instance_file)

# Update workflow and agent docs
for doc_file in ['_tools/AGENT_WORKFLOW.md', 'AGENTS.md', 'CONTEXT.md']:
    doc_path = Path(doc_file)
    if doc_path.exists():
        update_pattern_references_in_file(doc_path)

print("\n🔄 All pattern references updated!")