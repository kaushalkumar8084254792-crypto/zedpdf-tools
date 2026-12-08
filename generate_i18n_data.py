"""
Generates engine/i18n_data.py cleanly by extracting I18N_DICTIONARY from static/js/i18n.js
so server-side Jinja rendering and client-side JS share the exact same 25-language translations.
"""
import re
import json

with open("static/js/i18n.js", encoding="utf-8") as f:
    txt = f.read()

m = re.search(r"const I18N_DICTIONARY = (\{.*?\n\});", txt, re.S)
if not m:
    raise RuntimeError("Could not find I18N_DICTIONARY in static/js/i18n.js")

js_obj = m.group(1)
# Quote unquoted JS object keys on their own line
js_obj = re.sub(r'^(\s*)([a-zA-Z_][a-zA-Z0-9_-]*):', r'\1"\2":', js_obj, flags=re.M)
data = json.loads(js_obj)

output = [
    '"""',
    'Server-side 25-Language i18n Dictionary (synced with static/js/i18n.js).',
    'Enables Googlebot and regional users to crawl localized 200 OK language routes.',
    '"""',
    '',
    'RTL_LANGS = {"ar", "he", "ur"}',
    '',
    f'I18N_DATA = {json.dumps(data, ensure_ascii=False, indent=2)}',
    '',
    'SUPPORTED_UI_LANGS = list(I18N_DATA.keys())',
    ''
]

with open("engine/i18n_data.py", "w", encoding="utf-8") as f:
    f.write("\n".join(output))

print(f"SUCCESS: Generated engine/i18n_data.py with {len(data)} languages.")
