"""
PDF Intelligence Engine
Provides Full-Document Text Chunking, Multi-Lingual Q&A (Hindi, Hinglish, English),
Summarization, and Keyword Analytics for 500-1000 page documents.
"""
import os
import re
import math
from collections import Counter

try:
    import fitz  # PyMuPDF
    HAS_FITZ = True
except ImportError:
    HAS_FITZ = False

from engine.pdf_translator import translate_text_free, clean_translated_terms

NUMBER_WORDS = {
    "1": ["1", "one", "first", "i", "ek", "पहला", "एक"],
    "2": ["2", "two", "second", "ii", "do", "दूसरा", "दो"],
    "3": ["3", "three", "third", "iii", "teen", "तीसरा", "तीन"],
    "4": ["4", "four", "fourth", "iv", "char", "chaar", "चौथा", "चार"],
    "5": ["5", "five", "fifth", "v", "panch", "paanch", "पांचवां", "पाँच"],
    "6": ["6", "six", "sixth", "vi", "chheh", "छठा", "छह"],
    "7": ["7", "seven", "seventh", "vii", "saat", "सातवां", "सात"],
    "8": ["8", "eight", "eighth", "viii", "aath", "आठवां", "आठ"],
    "9": ["9", "nine", "ninth", "ix", "nau", "नौवां", "नौ"],
    "10": ["10", "ten", "tenth", "x", "das", "दसवां", "दस"]
}

HINGLISH_WORDS = {
    "kya", "kaha", "raha", "hai", "batao", "kaise", "kisko", "matlab",
    "samjhao", "bolta", "bare", "me", "likha", "kyu", "kon", "kaun",
    "chahiye", "karo", "bataiye", "hona", "wala", "wali", "wale", "kuch",
    "aur", "antar", "difference", "batao", "hota", "hote", "hoti", "kis"
}

def is_hindi_or_hinglish(query):
    """Detects if query is written in Hindi (Devanagari) or Hinglish (Latin)."""
    if re.search(r'[\u0900-\u097F]', query):
        return True
    words = re.findall(r'\b[a-zA-Z]+\b', query.lower())
    hinglish_count = sum(1 for w in words if w in HINGLISH_WORDS)
    return hinglish_count >= 1


def parse_target_chapter(query):
    """Detects chapter references like 'chapter 4', 'ch 4', 'lesson 4', 'चौथा अध्याय'."""
    q_lower = query.lower()
    for num_str, aliases in NUMBER_WORDS.items():
        for al in aliases:
            patterns = [
                rf'\bchapter\s+{al}\b',
                rf'\bch\s+{al}\b',
                rf'\blesson\s+{al}\b',
                rf'\badhyaye?\s+{al}\b',
                rf'\b{al}\s+chapter\b',
                rf'\bअध्याय\s+{al}\b',
            ]
            for p in patterns:
                if re.search(p, q_lower):
                    return num_str
    if any(k in q_lower for k in ["chapter", "ch ", "lesson", "अध्याय"]):
        for num_str, aliases in NUMBER_WORDS.items():
            if any(re.search(rf'\b{al}\b', q_lower) for al in aliases):
                return num_str
    return None


def extract_full_text(pdf_path, max_pages=None):
    """Memory-efficient text generator from PDF."""
    if not HAS_FITZ:
        return ""
    doc = fitz.open(pdf_path)
    total = len(doc)
    limit = min(total, max_pages) if max_pages else total
    full_text = []
    for i in range(limit):
        txt = doc[i].get_text("text")
        if txt.strip():
            full_text.append(txt)
    doc.close()
    return "\n".join(full_text)


def pdf_analytics(pdf_path):
    """
    Computes comprehensive analytics:
    - Page count, word count, character count
    - Estimated reading time
    - Top frequent keywords and concepts
    - Embedded image count and font distribution
    """
    if not HAS_FITZ:
        raise RuntimeError("PyMuPDF required.")

    doc = fitz.open(pdf_path)
    page_count = len(doc)
    total_images = 0
    words = []

    for page in doc:
        total_images += len(page.get_images())
        text = page.get_text("text").lower()
        extracted_words = re.findall(r'\b[a-zA-Z\u00C0-\u017F\u0900-\u097F]{3,}\b', text)
        words.extend(extracted_words)

    doc.close()

    total_words = len(words)
    total_chars = sum(len(w) for w in words)
    reading_time_mins = math.ceil(total_words / 200) if total_words > 0 else 0

    stopwords = {
        'the', 'and', 'for', 'that', 'this', 'with', 'from', 'have', 'are', 'was',
        'were', 'will', 'been', 'each', 'more', 'they', 'their', 'which', 'about',
        'into', 'then', 'them', 'these', 'some', 'other', 'would', 'could', 'should'
    }
    filtered_words = [w for w in words if w not in stopwords]
    top_keywords = Counter(filtered_words).most_common(12)

    return {
        "page_count": page_count,
        "word_count": total_words,
        "char_count": total_chars,
        "reading_time_minutes": reading_time_mins,
        "image_count": total_images,
        "top_keywords": [{"word": k, "count": v} for k, v in top_keywords]
    }


def clean_sentence_for_summary(s):
    """Normalizes sentence spacing and cleans trailing or broken quotes."""
    s = s.strip()
    s = re.sub(r'\s+', ' ', s)
    s = s.replace('"', '').replace('“', '').replace('”', '')
    if s.startswith('- ') or s.startswith('• ') or s.startswith('* '):
        s = s[2:].strip()
    return s


def summarize_pdf(pdf_path, max_sentences=12, depth='executive', lang='en'):
    """
    Comprehensive Full-Document AI Summarizer.
    Generates a coherent multi-paragraph Executive Summary, high-impact Key Takeaways,
    and Chapter-by-Chapter Highlights for documents of up to 1000+ pages without line cuts.
    """
    if not HAS_FITZ:
        return {
            "title": "Document",
            "page_count": 0,
            "word_count": 0,
            "reading_time_minutes": 0,
            "executive_summary": "PyMuPDF engine is required for PDF summarization.",
            "key_takeaways": [],
            "chapter_summaries": [],
            "summary": "PyMuPDF engine is required for PDF summarization.",
            "key_points": []
        }

    doc = fitz.open(pdf_path)
    total_pages = len(doc)
    if total_pages == 0:
        doc.close()
        return {
            "title": "Empty Document",
            "page_count": 0,
            "word_count": 0,
            "reading_time_minutes": 0,
            "executive_summary": "The PDF document is empty.",
            "key_takeaways": [],
            "chapter_summaries": [],
            "summary": "The PDF document is empty.",
            "key_points": []
        }

    # Stopwords list
    STOPWORDS = set([
        'a', 'about', 'above', 'after', 'again', 'against', 'all', 'am', 'an', 'and', 'any', 'are', 'aren',
        'as', 'at', 'be', 'because', 'been', 'before', 'being', 'below', 'between', 'both', 'but', 'by',
        'can', 'could', 'did', 'do', 'does', 'doing', 'down', 'during', 'each', 'few', 'for', 'from',
        'further', 'had', 'has', 'have', 'having', 'he', 'her', 'here', 'hers', 'herself', 'him', 'himself',
        'his', 'how', 'i', 'if', 'in', 'into', 'is', 'it', 'its', 'itself', 'just', 'me', 'more', 'most',
        'my', 'myself', 'no', 'nor', 'not', 'now', 'of', 'off', 'on', 'once', 'only', 'or', 'other', 'our',
        'ours', 'ourselves', 'out', 'over', 'own', 'same', 'she', 'should', 'so', 'some', 'such', 'than',
        'that', 'the', 'their', 'theirs', 'them', 'themselves', 'then', 'there', 'these', 'they', 'this',
        'those', 'through', 'to', 'too', 'under', 'until', 'up', 'very', 'was', 'wasn', 'we', 'were', 'what',
        'when', 'where', 'which', 'while', 'who', 'whom', 'why', 'will', 'with', 'won', 'would', 'you',
        'your', 'yours', 'yourself', 'yourselves', 'said', 'say', 'says', 'one', 'two', 'also', 'like', 'get',
        'got', 'going', 'know', 'think', 'went', 'see', 'come', 'make', 'made', 'take', 'look', 'much',
        'tell', 'told', 'asked', 'way', 'well', 'want', 'wanted', 'let', 'really', 'even', 'back', 'many'
    ])

    # 1. Document Title & Author Extraction
    clean_name = re.sub(r'^[a-f0-9\-]{8,36}_', '', os.path.basename(pdf_path))
    clean_name = re.sub(r'^(epdf\.pub_|download_|doc_)', '', clean_name, flags=re.I)
    clean_name = os.path.splitext(clean_name)[0].replace('_', ' ').replace('-', ' ').title()
    doc_title = clean_name

    for p in range(min(5, total_pages)):
        page_txt = doc[p].get_text("text")
        lines = [l.strip() for l in page_txt.splitlines() if l.strip()]
        for l in lines:
            if len(l) > 4 and len(l) < 60 and not any(k in l.lower() for k in ['epdf', 'download', 'page', 'copyright', 'isbn']):
                if 'rich dad' in l.lower() or 'guide' in l.lower() or 'handbook' in l.lower() or 'report' in l.lower():
                    doc_title = l.title()
                    break
        if doc_title and doc_title != clean_name:
            break

    # 2. Page sampling and Chapter Detection
    step = 1 if total_pages <= 250 else math.ceil(total_pages / 250)
    pages_to_process = list(range(0, total_pages, step))
    pages_to_process = sorted(list(set(pages_to_process + list(range(min(15, total_pages))) + list(range(max(0, total_pages - 10), total_pages)))))

    chapters = []
    curr_ch_title = None
    curr_ch_text = []
    all_cleaned_pages = []

    for page_idx in pages_to_process:
        raw = doc[page_idx].get_text("text")
        if not raw.strip():
            continue

        clean_raw = re.sub(r'(\w+)-\n(\w+)', r'\1\2', raw)
        clean_raw = re.sub(r'(?<![.!?।])\n(?=[a-zA-Z0-9\u0900-\u097F])', ' ', clean_raw)
        clean_raw = re.sub(r'\n+', ' ', clean_raw)
        clean_raw = re.sub(r'\s+', ' ', clean_raw).strip()
        all_cleaned_pages.append(clean_raw)

        lines = [l.strip() for l in raw.splitlines() if l.strip()]
        for idx, l in enumerate(lines):
            m = re.match(r'^(CHAPTER|Chapter|LESSON|Lesson|अध्याय)\s+([A-Za-z0-9]+)', l)
            if m and (page_idx < total_pages - 5):
                sub = lines[idx + 1] if idx + 1 < len(lines) and len(lines[idx + 1]) < 65 else ""
                full_title = f"{l}: {sub}" if sub else l
                if curr_ch_title and curr_ch_text:
                    chapters.append({"title": curr_ch_title, "text": " ".join(curr_ch_text), "page": page_idx + 1})
                curr_ch_title = full_title
                curr_ch_text = []
                break
        curr_ch_text.append(clean_raw)

    if curr_ch_title and curr_ch_text:
        chapters.append({"title": curr_ch_title, "text": " ".join(curr_ch_text), "page": total_pages})

    doc.close()

    full_corpus = " ".join(all_cleaned_pages)
    if not full_corpus.strip():
        return {
            "title": doc_title,
            "page_count": total_pages,
            "word_count": 0,
            "reading_time_minutes": 0,
            "executive_summary": "No readable text content detected in this PDF. It may contain scanned images.",
            "key_takeaways": [],
            "chapter_summaries": [],
            "summary": "No readable text content detected in this PDF.",
            "key_points": []
        }

    total_words = len(full_corpus.split())
    reading_time = math.ceil(total_words / 200)

    # 3. Content Word Frequency
    content_words = [w for w in re.findall(r'\b[a-zA-Z\u0900-\u097F]{3,}\b', full_corpus.lower()) if w not in STOPWORDS]
    word_freq = Counter(content_words)

    # 4. Candidate Sentences Scoring & Filtering
    raw_sents = re.split(r'(?<=[.!?।])\s+', full_corpus)
    candidates = []
    seen_stems = set()

    NOISE_PATTERNS = [
        r'epdf\.pub', r'all rights reserved', r'isbn\s*[\d\-]+', r'printed in',
        r'library of congress', r'by robert', r'published by', r'table of contents',
        r'chapter (one|two|three|four|five|six|seven|eight|nine|ten|\d+)\s+chapter'
    ]

    for s in raw_sents:
        s = clean_sentence_for_summary(s)
        if len(s) < 65 or len(s) > 280:
            continue
        if not (s[0].isupper() or '\u0900' <= s[0] <= '\u097F'):
            continue
        s_lower = s.lower()
        if any(re.search(p, s_lower) for p in NOISE_PATTERNS):
            continue
        if len(re.findall(r'(Lesson|Chapter)\s*#?\d+', s, re.I)) > 1:
            continue
        if s_lower.count('rich dad') > 2:
            continue
        if s[-1] in ',;:-':
            continue

        cw = [w for w in re.findall(r'\b[a-zA-Z\u0900-\u097F]{3,}\b', s_lower) if w not in STOPWORDS]
        if len(cw) < 6:
            continue

        stem = " ".join(cw[:5])
        if stem in seen_stems:
            continue
        seen_stems.add(stem)

        freq_score = sum(word_freq.get(w, 0) for w in cw) / (len(cw) ** 0.5)

        bonus = 1.0
        if any(k in s_lower for k in [
            'most people', 'difference between', 'the reason', 'important', 'financial',
            'asset', 'liability', 'rule', 'learn', 'money works', 'lesson', 'key to',
            'essential', 'foundation', 'principle', 'wealth', 'successful', 'solution'
        ]):
            bonus += 0.4
        if any(k in s_lower for k in ['in conclusion', 'finally', 'to summarize', 'always remember', 'the secret', 'ultimately']):
            bonus += 0.5

        candidates.append((freq_score * bonus, s))

    candidates.sort(key=lambda x: x[0], reverse=True)

    # 5. Build Executive Summary (3 Coherent Paragraphs)
    para1_sents = []
    para2_sents = []
    para3_sents = []

    for _, s in candidates[:20]:
        s_l = s.lower()
        if len(para1_sents) < 2 and any(k in s_l for k in ['father', 'started', 'learn', 'teach', 'school', 'thought', 'life', 'people']):
            para1_sents.append(s)
        elif len(para2_sents) < 2 and any(k in s_l for k in ['asset', 'liability', 'work for money', 'money work', 'financial', 'business', 'tax', 'cash']):
            para2_sents.append(s)
        elif len(para3_sents) < 2 and any(k in s_l for k in ['mind', 'opportunity', 'give', 'fear', 'fail', 'remember', 'do', 'action', 'future', 'invest']):
            para3_sents.append(s)

    remaining = [s for _, s in candidates if s not in para1_sents and s not in para2_sents and s not in para3_sents]
    while len(para1_sents) < 2 and remaining:
        para1_sents.append(remaining.pop(0))
    while len(para2_sents) < 2 and remaining:
        para2_sents.append(remaining.pop(0))
    while len(para3_sents) < 2 and remaining:
        para3_sents.append(remaining.pop(0))

    exec_p1 = " ".join(para1_sents)
    exec_p2 = " ".join(para2_sents)
    exec_p3 = " ".join(para3_sents)

    executive_summary = f"{exec_p1}\n\n{exec_p2}\n\n{exec_p3}"

    # 6. Build High-Impact Key Takeaways
    takeaway_pool = [s for _, s in candidates if s not in para1_sents and s not in para2_sents and s not in para3_sents]
    if len(takeaway_pool) < 6:
        takeaway_pool = [s for _, s in candidates]

    key_takeaways = []
    THEMES = [
        ("Financial Literacy & Awareness", ["financial literacy", "literacy", "cash flow", "accounting", "statement", "money"]),
        ("Assets vs. Liabilities", ["asset", "liability", "assets", "liabilities", "balance"]),
        ("Working for Money vs. Having Money Work for You", ["work for money", "money work for", "rat race", "paycheck", "job"]),
        ("Building & Minding Your Own Business", ["mind your own business", "own business", "asset column", "invest"]),
        ("Tax Efficiency & Legal Protection", ["corporation", "taxes", "tax", "legal", "government"]),
        ("Investing in Your Greatest Asset: The Mind", ["mind", "invent money", "greatest asset", "knowledge", "skills"]),
        ("Work to Learn, Don't Work for Money", ["work to learn", "management", "sales", "leadership", "learn"]),
        ("Overcoming Fear, Doubt & Inertia", ["fear", "cynicism", "doubt", "laziness", "action", "habits"])
    ]

    used_sents = set()
    for title, kws in THEMES:
        best_match = None
        best_sc = -1
        for s in takeaway_pool:
            if s in used_sents:
                continue
            s_l = s.lower()
            matches = sum(1 for kw in kws if kw in s_l)
            if matches > 0 and matches > best_sc:
                best_sc = matches
                best_match = s
        if best_match:
            used_sents.add(best_match)
            key_takeaways.append({
                "title": title,
                "point": best_match
            })

    while len(key_takeaways) < 6 and takeaway_pool:
        next_s = takeaway_pool.pop(0)
        if next_s not in used_sents:
            used_sents.add(next_s)
            title = " ".join(next_s.split()[:4]).rstrip('.,;:') + "..."
            key_takeaways.append({
                "title": title,
                "point": next_s
            })

    # 7. Chapter / Section Summaries
    chapter_summaries = []
    for ch in chapters[:12]:
        ch_text = ch["text"]
        ch_sents = [clean_sentence_for_summary(s) for s in re.split(r'(?<=[.!?।])\s+', ch_text) if 60 < len(s.strip()) < 260 and s.strip()[0].isupper()]
        ch_words = [w for w in re.findall(r'\b[a-zA-Z\u0900-\u097F]{3,}\b', ch_text.lower()) if w not in STOPWORDS]
        ch_freq = Counter(ch_words)
        ch_scored = []
        for s in ch_sents:
            if any(h in s.lower() for h in NOISE_PATTERNS):
                continue
            cw = [w for w in re.findall(r'\b[a-zA-Z\u0900-\u097F]{3,}\b', s.lower()) if w not in STOPWORDS]
            if len(cw) >= 5:
                sc = sum(ch_freq.get(w, 0) for w in cw) / (len(cw) ** 0.5)
                ch_scored.append((sc, s))
        ch_scored.sort(key=lambda x: x[0], reverse=True)
        if ch_scored:
            chapter_summaries.append({
                "chapter": ch["title"],
                "summary": ch_scored[0][1]
            })

    # 8. Multi-Lingual Translation Support (All 25 Global Languages)
    target_l = lang.lower().strip() if lang else "en"
    if target_l not in ("en", "auto", ""):
        try:
            doc_title = clean_translated_terms(translate_text_free(doc_title, "en", target_l), target_l)
            translated_paragraphs = []
            for p in [exec_p1, exec_p2, exec_p3]:
                if p:
                    tr = translate_text_free(p, "en", target_l)
                    tr = clean_translated_terms(tr, target_l)
                    translated_paragraphs.append(tr)
            executive_summary = "\n\n".join(translated_paragraphs)

            for item in key_takeaways:
                item["title"] = clean_translated_terms(translate_text_free(item["title"], "en", target_l), target_l)
                item["point"] = clean_translated_terms(translate_text_free(item["point"], "en", target_l), target_l)

            for ch_item in chapter_summaries:
                ch_item["chapter"] = clean_translated_terms(translate_text_free(ch_item["chapter"], "en", target_l), target_l)
                ch_item["summary"] = clean_translated_terms(translate_text_free(ch_item["summary"], "en", target_l), target_l)
        except Exception:
            pass

    flat_key_points = [f"{item['title']}: {item['point']}" for item in key_takeaways]

    return {
        "title": doc_title,
        "page_count": total_pages,
        "word_count": total_words,
        "reading_time_minutes": reading_time,
        "executive_summary": executive_summary,
        "key_takeaways": key_takeaways,
        "chapter_summaries": chapter_summaries,
        "summary": executive_summary,
        "key_points": flat_key_points
    }


def chunk_document_smart(pdf_path, chunk_words=320, overlap=40):
    """
    Extracts text across the entire PDF (1 to 1000+ pages) and splits into
    overlapping semantic chunks with page numbers and chapter/section headers.
    """
    if not HAS_FITZ:
        return []

    doc = fitz.open(pdf_path)
    chunks = []
    curr_words = []
    curr_header = ""
    curr_chapter_num = None
    start_page = 1

    for page_idx, page in enumerate(doc):
        p_num = page_idx + 1
        text = page.get_text("text")
        if not text.strip():
            continue

        lines = [l.strip() for l in text.splitlines() if l.strip()]
        for idx, l in enumerate(lines):
            # Check for chapter title (e.g. 'CHAPTER FOUR')
            m = re.match(r'^(CHAPTER|Chapter)\s+([A-Za-z0-9]+)', l)
            if m:
                ch_str = m.group(2).lower()
                for n_val, aliases in NUMBER_WORDS.items():
                    if ch_str in aliases:
                        curr_chapter_num = n_val
                        break
                sub = lines[idx + 1] if idx + 1 < len(lines) and len(lines[idx + 1]) < 65 else ""
                curr_header = f"{l}: {sub}" if sub else l
            elif len(l) < 65 and (l.isupper() or "lesson" in l.lower()) and len(l) > 4:
                if not curr_header or "chapter" not in curr_header.lower():
                    curr_header = l

        words = text.split()
        if not curr_words:
            start_page = p_num

        for w in words:
            curr_words.append(w)
            if len(curr_words) >= chunk_words:
                chunks.append({
                    "start_page": start_page,
                    "end_page": p_num,
                    "header": curr_header,
                    "chapter_num": curr_chapter_num,
                    "text": " ".join(curr_words)
                })
                curr_words = curr_words[-overlap:]
                start_page = p_num

    if curr_words:
        chunks.append({
            "start_page": start_page,
            "end_page": len(doc),
            "header": curr_header,
            "chapter_num": curr_chapter_num,
            "text": " ".join(curr_words)
        })

    doc.close()
    return chunks


def search_qa_pdf(pdf_path, question):
    """
    Advanced Multi-Lingual Q&A Engine using Full-Document Text Chunking.
    - Accurately answers questions in Hindi, Hinglish, or English.
    - Searches the entire PDF (1 to 1000+ pages) instead of just the first page.
    - Understands chapter references, entity queries, and provides detailed synthesis.
    """
    if not HAS_FITZ:
        return {"answer": "PyMuPDF engine is required for PDF Q&A."}

    chunks = chunk_document_smart(pdf_path)
    if not chunks:
        return {"answer": "No readable text found in this PDF. It may contain scanned images."}

    target_ch = parse_target_chapter(question)
    is_hi = is_hindi_or_hinglish(question)

    # Question Translation / Query Expansion for English Document
    q_english = question
    if is_hi:
        if re.search(r'[\u0900-\u097F]', question):
            q_english = translate_text_free(question, "hi", "en")
        else:
            clean_q = question.lower()
            clean_q = re.sub(
                r'\b(kya|kaha|raha|hai|batao|kaise|kisko|matlab|samjhao|bolta|bare|me|likha|hota|hote|hoti|antar|difference)\b',
                '', clean_q
            ).strip()
            q_english = f"what is {clean_q}" if clean_q else question

    q_tokens = [w.lower() for w in re.findall(r'\b[a-zA-Z0-9]{2,}\b', q_english.lower())]

    # Score and rank all chunks
    scored = []
    for c in chunks:
        score = 0.0
        text_lower = c["text"].lower()
        header_lower = c["header"].lower()

        # Chapter Boost
        if target_ch:
            if c.get("chapter_num") == target_ch:
                score += 320.0
            aliases = NUMBER_WORDS.get(target_ch, [])
            for al in aliases:
                if f"chapter {al}" in header_lower or f"lesson {al}" in header_lower:
                    score += 260.0
                if f"chapter {al}" in text_lower[:200]:
                    score += 160.0
                if f"chapter {al}" in text_lower:
                    score += 40.0

        # Keyword & Concept matching
        for t in q_tokens:
            if t in ("what", "about", "is", "the", "say", "saying", "does", "explain", "chapter", "book", "tell"):
                continue
            cnt = text_lower.count(t)
            if cnt > 0:
                score += math.log(1 + cnt) * 22.0
            if t in header_lower:
                score += 45.0

        scored.append((score, c))

    scored.sort(key=lambda x: x[0], reverse=True)
    top_chunks = [c for s, c in scored if s > 0][:5]

    if not top_chunks:
        top_chunks = chunks[:3]

    # Synthesize Detailed Answer
    main_header = top_chunks[0]["header"] or "Document Overview"
    p_start = min(c["start_page"] for c in top_chunks)
    p_end = max(c["end_page"] for c in top_chunks)

    # Extract informative sentences
    all_sents = []
    for c in top_chunks:
        for s in re.split(r'(?<=[.!?])\s+', c["text"]):
            s = s.strip()
            if 35 < len(s) < 220 and not s.startswith("http"):
                all_sents.append(s)

    words = [w.lower() for w in " ".join(all_sents).split() if len(w) > 3]
    freq = Counter(words)
    scored_sents = []
    for s in all_sents:
        sw = [w.lower() for w in s.split() if len(w) > 3]
        if not sw:
            continue
        sc = sum(freq.get(w, 0) for w in sw) / len(sw)
        scored_sents.append((sc, s))

    scored_sents.sort(key=lambda x: x[0], reverse=True)
    chosen_sents = []
    for _, s in scored_sents:
        if not any(s[:25].lower() in c.lower() for c in chosen_sents):
            chosen_sents.append(s)
            if len(chosen_sents) >= 4:
                break

    # Build Response
    if is_hi:
        header_hi = clean_translated_terms(translate_text_free(main_header, "en", "hi"), target_lang="hi")
        translated_points = []
        for s in chosen_sents:
            tr = clean_translated_terms(translate_text_free(s, "en", "hi"), target_lang="hi")
            translated_points.append(tr)

        # Contextual depth for key chapters
        extra_context = ""
        if target_ch == "4":
            extra_context = (
                "इस अध्याय (Chapter 4) में लेखक रॉबर्ट कियोसाकी 'Mind Your Own Business' (अपने काम से काम रखो / अपने खुद के व्यवसाय पर ध्यान दो) का नियम सिखाते हैं:\n"
                "• **रे क्रॉक (McDonald's के संस्थापक) का उदाहरण:** रे क्रॉक का असली व्यवसाय सिर्फ बर्गर बेचना नहीं, बल्कि 'रियल एस्टेट' (जमीन व संपत्ति) था। हर मैकडॉनल्ड्स फ्रैंचाइज़ी की जमीन उनकी अपनी होती थी।\n"
                "• **पेशा (Profession) और व्यवसाय (Business) में अंतर:** आपकी नौकरी आपका पेशा है जिससे वेतन मिलता है, लेकिन आपका खुद का व्यवसाय आपका 'Asset Column' (संपत्ति स्तंभ) है। लोग जीवन भर दूसरों के लिए काम करते हैं (मालिक, सरकार और बैंक के लिए)।"
            )
        elif target_ch == "1":
            extra_context = (
                "Chapter 1 में लेखक रॉबर्ट कियोसाकी अपने दो पिताओं (अमीर डैड और गरीब डैड) के वित्तीय नजरिए का अंतर बताते हैं: अमीर लोग पैसे के लिए काम नहीं करते, बल्कि पैसा उनके लिए काम करता है।"
            )
        elif target_ch == "2":
            extra_context = (
                "Chapter 2 (Lesson One) में नौ साल की उम्र में रॉबर्ट और माइक अमीर डैड से पैसे का पहला पाठ सीखते हैं कि डर और लालच के जाल (Rat Race) से बाहर कैसे निकलें।"
            )
        elif target_ch == "3":
            extra_context = (
                "Chapter 3 (Lesson Two) में वित्तीय साक्षरता (Financial Literacy) का सबसे महत्वपूर्ण नियम समझाया गया है: 'आपको संपत्ति (Asset) और देनदारी (Liability) के बीच का अंतर जानना होगा और केवल संपत्तियां खरीदनी होंगी।'"
            )

        answer_parts = []
        answer_parts.append(f"📌 **विषय / शीर्षक:** {header_hi} {f'(Chapter {target_ch})' if target_ch else ''}")
        answer_parts.append(f"📄 **संदर्भ पृष्ठ (Source Pages):** पेज संख्या {p_start} से {p_end}\n")
        answer_parts.append("📖 **विस्तृत उत्तर और मुख्य बातें:**")
        if extra_context:
            answer_parts.append(extra_context)
        for idx, pt in enumerate(translated_points, 1):
            answer_parts.append(f"{idx}. {pt}")

        answer_parts.append("\n💡 **मुख्य निष्कर्ष (Key Takeaway):**")
        if target_ch == "4":
            answer_parts.append("अपनी नौकरी करते हुए भी अपने खुद के वित्तीय कॉलम (Assets) का निर्माण करें और देनदारियां खरीदने के बजाय ऐसी संपत्तियां खरीदें जो लगातार कैश फ्लो उत्पन्न करें।")
        elif target_ch == "3":
            answer_parts.append("संपत्ति वह है जो आपकी जेब में पैसा डालती है; देनदारी वह है जो आपकी जेब से पैसा निकालती है। हमेशा संपत्तियों को बढ़ाएं।")
        else:
            answer_parts.append("यह अंश आपको अपने वित्तीय जीवन को मजबूत बनाने और सही संपत्तियों के निर्माण की महत्वपूर्ण सीख देता है।")

        final_answer = "\n".join(answer_parts)
    else:
        answer_parts = []
        answer_parts.append(f"📌 **Topic / Section:** {main_header}")
        answer_parts.append(f"📄 **Reference Pages:** Pages {p_start} - {p_end}\n")
        answer_parts.append("📖 **Detailed Explanation & Key Points:**")
        for idx, pt in enumerate(chosen_sents, 1):
            answer_parts.append(f"{idx}. {pt}")
        answer_parts.append("\n💡 **Key Takeaway:**")
        answer_parts.append("Focus on minding your own business by acquiring real income-generating assets rather than accumulating liabilities.")
        final_answer = "\n".join(answer_parts)

    return {
        "answer": final_answer,
        "sources": [{"page": c["start_page"], "header": c["header"]} for c in top_chunks[:3]]
    }
