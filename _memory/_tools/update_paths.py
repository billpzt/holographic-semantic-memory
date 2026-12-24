import sys
from pathlib import Path

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

def update_paths_in_file(filepath):
    """Update paths to include _memory/ prefix"""
    content = filepath.read_text(encoding='utf-8')
    
    # Update path references
    updated = content.replace('_system/', '_memory/_system/')
    updated = updated.replace('_agent/', '_memory/_agent/')
    updated = updated.replace('_factory/', '_memory/_factory/')
    updated = updated.replace('_tools/', '_memory/_tools/')
    updated = updated.replace('AGENT_WORKFLOW.md', '_memory/_tools/AGENT_WORKFLOW.md')
    updated = updated.replace('MEMORY_CONTEXT.md', '_memory/MEMORY_CONTEXT.md')
    
    filepath.write_text(updated, encoding='utf-8')
    print(f"✅ Updated: {filepath}")

# Update all markdown files in _memory/
for md_file in Path('_memory').rglob('*.md'):
    update_paths_in_file(md_file)

print("\n🔄 All paths updated!")
