import urllib.request
import re

tools = [
    'merge-pdf', 'split-pdf', 'compress-pdf', 'word-to-pdf',
    'pdf-to-word', 'jpg-to-pdf', 'pdf-to-jpg', 'excel-to-pdf',
    'pdf-to-excel', 'ocr-pdf', 'sign-pdf', 'protect-pdf',
    'unlock-pdf', 'rotate-pdf', 'pdf-add-watermark', 'translate-pdf',
    'pdf-summarize', 'chat-with-pdf'
]

print("--- Testing All 18 Requested Tools ---")
for t in tools:
    url = f"http://127.0.0.1:5000/tool/{t}"
    with urllib.request.urlopen(url) as r:
        html = r.read().decode('utf-8')
        sc_count = len(re.findall(r'screenshot-mockup-frame', html))
        faq_count = len(re.findall(r'class="faq-card"', html))
        h1_matches = re.findall(r'<h1[^>]*>(.*?)</h1>', html, re.DOTALL)
        words = len(re.sub(r'<[^>]+>', ' ', html).split())
        assert r.status == 200, f"Status not 200 on {t}"
        assert sc_count == 3, f"Expected 3 screenshots, found {sc_count} on {t}"
        assert faq_count >= 5, f"Expected >= 5 FAQs, found {faq_count} on {t}"
        assert len(h1_matches) == 1, f"Expected exactly 1 H1, found {len(h1_matches)} on {t}"
        print(f"✓ {t:18} | 200 OK | {words} words | 3 Screenshots | {faq_count} FAQs | H1: {h1_matches[0].strip()[:40]}...")

print("\n--- Testing URL Aliases ---")
aliases = [
    ('watermark-pdf', 'Watermark'),
    ('pdf-translator', 'PDF'),
    ('ai-summarizer', 'AI PDF Summarizer'),
    ('chat-pdf', 'Chat with PDF'),
    ('pdf-editor', 'Edit PDF')
]
for alias, expected_name in aliases:
    url = f"http://127.0.0.1:5000/{alias}"
    with urllib.request.urlopen(url) as r:
        html = r.read().decode('utf-8')
        assert r.status == 200, f"Alias {alias} failed with {r.status}"
        assert expected_name in html, f"Expected {expected_name} in {alias}"
        print(f"✓ /{alias:16} -> 200 OK (Resolved correctly)")

print("\n=======================================================")
print("ALL 18 PAGES & KEYWORDS PROPERLY BUILT WITH SCREENSHOTS!")
print("=======================================================")
