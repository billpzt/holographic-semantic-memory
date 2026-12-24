import sys
from pathlib import Path

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

def create_or_update_token(token_id: str, decomposes_to: list, root_dir='.'):
    token_path = Path(root_dir) / '_memory' / '_agent' / 'tokens' / f"{token_id}.md"
    is_base = len(decomposes_to) == 0
    
    content = f"""---
id: {token_id}
type: semantic_token
is_base: {'true' if is_base else 'false'}
decomposes_to: {decomposes_to if not is_base else []}
aliases: [{token_id.replace('tk_', '')}]
---
# {token_id.replace('tk_', '').upper()}
"""
    if not is_base:
        content += f"\nA composite semantic token. Resonates with: {', '.join(decomposes_to)}."
    else:
        content += "\nA base, irreducible semantic token."

    token_path.parent.mkdir(parents=True, exist_ok=True)
    with open(token_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"✅ Created/Updated: {token_path.name}")

if __name__ == "__main__":
    create_or_update_token("tk_fire", [])
    create_or_update_token("tk_mountain", [])
    create_or_update_token("tk_volcano", ["tk_fire", "tk_mountain"])
    print("\n🔮 Alchemy Complete: 'VOLCANO' is now holographically linked.")
