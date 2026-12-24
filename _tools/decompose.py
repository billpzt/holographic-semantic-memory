import sys
import yaml
from pathlib import Path

# Fix Windows console encoding for Unicode/emojis
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

def create_or_update_token(token_id: str, decomposes_to: list, root_dir='.'):
    token_path = Path(root_dir) / '01_tokens' / f"{token_id}.md"
    is_base = len(decomposes_to) == 0
    
    content = f"""---
id: {token_id}
type: semantic_token
is_base: {'true' if is_base else 'false'}
decomposes_to: {decomposes_to if not is_base else []}
aliases: [{token_id.replace('token_', '')}]
---
# {token_id.replace('token_', '').upper()}
"""
    if not is_base:
        content += f"\nA composite semantic token. Resonates with: {', '.join(decomposes_to)}."
    else:
        content += "\nA base, irreducible semantic token."

    with open(token_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"✅ Created/Updated: {token_path.name}")

if __name__ == "__main__":
    create_or_update_token("token_fire", [])
    create_or_update_token("token_mountain", [])
    create_or_update_token("token_volcano", ["token_fire", "token_mountain"])
    print("\n🔮 Alchemy Complete: 'VOLCANO' is now holographically linked.")
