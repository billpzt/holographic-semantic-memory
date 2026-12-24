import sys
import yaml
from pathlib import Path

# Fix Windows console encoding for Unicode/emojis
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

def load_yaml_frontmatter(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
        if content.startswith('---'):
            end = content.find('---', 3)
            return yaml.safe_load(content[3:end])
    return {}

def get_token_decomposition(token_id, tokens_dir):
    file_path = Path(tokens_dir) / f"{token_id}.md"
    if not file_path.exists():
        return [token_id]
    
    data = load_yaml_frontmatter(file_path)
    if data.get('is_base', True):
        return [token_id]
    
    base_tokens = []
    for child in data.get('decomposes_to', []):
        base_tokens.extend(get_token_decomposition(child, tokens_dir))
    return list(set(base_tokens))

def reconstruct_memory(pattern_id, slot_fillings, root_dir='.'):
    pattern_path = Path(root_dir) / '02_patterns' / f"{pattern_id}.md"
    tokens_dir = Path(root_dir) / '01_tokens'
    
    pattern_data = load_yaml_frontmatter(pattern_path)
    template = pattern_data.get('template', 'No template found.')
    
    filled_slots = {}
    for slot in pattern_data.get('slots', []):
        slot_name = slot['name']
        provided_token = slot_fillings.get(slot_name)
        
        if provided_token:
            required = slot['requires_token']
            base_elements = get_token_decomposition(provided_token, tokens_dir)
            
            if required in base_elements or provided_token == required:
                filled_slots[slot_name] = provided_token.replace('token_', '').upper()
            else:
                raise ValueError(f"Token '{provided_token}' does not satisfy requirement '{required}'")
        else:
            filled_slots[slot_name] = f"[MISSING_{slot_name.upper()}]"

    return template.format(**filled_slots), filled_slots

if __name__ == "__main__":
    fillings = {
        "subject": "token_frog",
        "descriptor_1": "token_green",
        "action": "token_sitting",
        "location": "token_pond"
    }
    
    memory_text, _ = reconstruct_memory("pattern_event_01", fillings)
    print("🧠 RECONSTRUCTED MEMORY:")
    print(memory_text)
