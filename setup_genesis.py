import sys
from pathlib import Path

# Fix Windows console encoding for Unicode/emojis
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

tokens = [
    ('token_entity', 'entity, object, thing, being', 'A base semantic token representing any distinct object, being, or concept.'),
    ('token_action', 'action, verb, doing, event', 'A base semantic token representing a change, movement, or occurrence.'),
    ('token_location', 'location, place, space, where', 'A base semantic token representing a spatial position or environment.'),
    ('token_time', 'time, moment, duration, when', 'A base semantic token representing a temporal position or sequence.'),
    ('token_attribute', 'attribute, property, quality, descriptor', 'A base semantic token representing a characteristic or trait of an entity.'),
    ('token_state', 'state, condition, status', 'A base semantic token representing a static condition or mode of being.'),
    ('token_cause', 'cause, reason, origin, because', 'A base semantic token representing the source or trigger of an event.'),
    ('token_effect', 'effect, result, consequence, outcome', 'A base semantic token representing the result of an action or cause.'),
    ('token_self', 'self, agent, I, me, observer', 'A base semantic token representing the agent itself or the subjective observer.'),
    ('token_other', 'other, external, them, environment', 'A base semantic token representing entities external to the self.'),
    ('token_quantity', 'quantity, amount, number, scale', 'A base semantic token representing magnitude, count, or measurement.'),
    ('token_relation', 'relation, connection, link, between', 'A base semantic token representing how two or more entities interact or relate.')
]

Path('01_tokens').mkdir(parents=True, exist_ok=True)

for t_id, aliases, desc in tokens:
    content = f"""---
id: {t_id}
type: semantic_token
is_base: true
decomposes_to: []
aliases: [{aliases}]
---
# {t_id.replace('token_', '').upper()}
{desc}
"""
    Path(f'01_tokens/{t_id}.md').write_text(content, encoding='utf-8')
    print(f"✅ Created: {t_id}.md")

print("\n🌱 Genesis Starter Kit complete!")
