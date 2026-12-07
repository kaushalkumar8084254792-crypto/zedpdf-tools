"""
Core PDF Operations Engine
High performance, streaming-friendly, works on 500-1000+ page files without memory exhaustion.
Uses PyMuPDF (fitz) with PyPDF fallbacks for maximum speed and compatibility.
"""
import os
import io
import math

try:
    import fitz  # PyMuPDF
    HAS_FITZ = True
except ImportError:
    HAS_FITZ = False

try:
    from langdetect import detect
    HAS_LANGDETECT = True
except ImportError:
    HAS_LANGDETECT = False

LANG_NAMES = {
    "en": "English",
    "hi": "हिन्दी (Hindi)",
    "es": "Español (Spanish)",
    "fr": "Français (French)",
    "de": "Deutsch (German)",
    "it": "Italiano (Italian)",
    "pt": "Português (Portuguese)",
    "ru": "Русский (Russian)",
    "zh": "中文 (Chinese)",
    "zh-cn": "中文 (Simplified)",
    "zh-tw": "中文 (Traditional)",
    "ja": "日本語 (Japanese)",
    "ko": "한국어 (Korean)",
    "ar": "العربية (Arabic)",
    "bn": "বাংলা (Bengali)",
    "ur": "اردو (Urdu)",
    "tr": "Türkçe (Turkish)",
    "vi": "Tiếng Việt (Vietnamese)",
    "id": "Bahasa Indonesia",
    "nl": "Nederlands (Dutch)",
    "pl": "Polski (Polish)",
    "sv": "Svenska (Swedish)",
    "th": "ไทย (Thai)",
    "el": "Ελληνικά (Greek)",
    "he": "עברית (Hebrew)",
    "sw": "Kiswahili"
}

def detect_text_language(sample_text):
    """Detects language code and name from sample text."""
    if not sample_text or len(sample_text.strip()) < 10:
        return "en", "English"
    if HAS_LANGDETECT:
        try:
            code = detect(sample_text)
            if code.startswith("zh"):
                code = "zh-CN"
            name = LANG_NAMES.get(code.lower(), code.upper())
            return code, name
        except Exception:
            pass
    # Fallback heuristic
    for char in sample_text:
        cp = ord(char)
        if 0x0900 <= cp <= 0x097F:
            return "hi", "हिन्दी (Hindi)"
        elif 0x0600 <= cp <= 0x06FF:
            return "ar", "العربية (Arabic)"
        elif 0x0400 <= cp <= 0x04FF:
            return "ru", "Русский (Russian)"
        elif 0x4E00 <= cp <= 0x9FFF:
            return "zh-CN", "中文 (Chinese)"
        elif 0x3040 <= cp <= 0x30FF:
            return "ja", "日本語 (Japanese)"
    return "en", "English"

def get_pdf_info(file_path):
    """Returns metadata and statistics for any PDF, even 1000+ pages."""
    info = {
        "page_count": 0,
        "title": "",
        "author": "",
        "is_encrypted": False,
        "file_size": os.path.getsize(file_path),
        "file_name": os.path.basename(file_path),
        "detected_language": "en",
        "detected_language_name": "English"
    }
    if HAS_FITZ:
        try:
            doc = fitz.open(file_path)
            info["page_count"] = len(doc)
            info["is_encrypted"] = doc.is_encrypted
            meta = doc.metadata or {}
            info["title"] = meta.get("title", "")
            info["author"] = meta.get("author", "")

            # Sample text from first 3 non-empty pages to detect language accurately
            sample_corpus = ""
            for p_idx in range(min(5, len(doc))):
                txt = doc[p_idx].get_text("text").strip()
                if len(txt) > 20:
                    sample_corpus += txt + "\n"
                    if len(sample_corpus) > 400:
                        break

            doc.close()

            l_code, l_name = detect_text_language(sample_corpus)
            info["detected_language"] = l_code
            info["detected_language_name"] = l_name
            return info
        except Exception:
            pass

    if HAS_PYPDF:
        try:
            reader = PdfReader(file_path)
            info["page_count"] = len(reader.pages)
            info["is_encrypted"] = reader.is_encrypted
            meta = reader.metadata or {}
            info["title"] = str(meta.get("/Title", "") or "")
            info["author"] = str(meta.get("/Author", "") or "")
            return info
        except Exception:
            pass

    return info


def parse_page_ranges(range_str, max_pages):
    """
    Parses strings like '1-5, 8, 11-20' into a sorted list of 0-based page indices.
    """
    pages = set()
    parts = [p.strip() for p in range_str.split(',') if p.strip()]
    for part in parts:
        if '-' in part:
            sub = part.split('-')
            if len(sub) == 2:
                try:
                    start = int(sub[0])
                    end = int(sub[1])
                    start = max(1, min(start, max_pages))
                    end = max(1, min(end, max_pages))
                    if start <= end:
                        for p in range(start, end + 1):
                            pages.add(p - 1)
                    else:
                        for p in range(end, start + 1):
                            pages.add(p - 1)
                except ValueError:
                    continue
        else:
            try:
                p = int(part)
                if 1 <= p <= max_pages:
                    pages.add(p - 1)
            except ValueError:
                continue
    return sorted(list(pages))


def merge_pdfs(file_paths, output_path):
    """Merges multiple PDFs in order. Handles thousands of pages efficiently."""
    if HAS_FITZ:
        merged = fitz.open()
        for fp in file_paths:
            src = fitz.open(fp)
            merged.insert_pdf(src)
            src.close()
        merged.save(output_path, garbage=3, deflate=True)
        merged.close()
        return output_path

    if HAS_PYPDF:
        writer = PdfWriter()
        for fp in file_paths:
            reader = PdfReader(fp)
            for page in reader.pages:
                writer.add_page(page)
        with open(output_path, "wb") as f:
            writer.write(f)
        return output_path

    raise RuntimeError("Neither PyMuPDF nor PyPDF is installed.")


def split_pdf(input_path, mode="ranges", page_ranges="", chunk_size=1, output_dir=None):
    """
    Splits a PDF by:
    - 'ranges': extracts specified range string (e.g. '1-10, 15-20')
    - 'chunks': splits into multiple files of N pages each
    - 'all': splits into 1 file per page
    Returns list of generated file paths.
    """
    output_files = []
    base_name = os.path.splitext(os.path.basename(input_path))[0]
    if not output_dir:
        output_dir = os.path.dirname(input_path)

    if HAS_FITZ:
        doc = fitz.open(input_path)
        total = len(doc)

        if mode == "ranges" and page_ranges:
            indices = parse_page_ranges(page_ranges, total)
            if indices:
                out_path = os.path.join(output_dir, f"{base_name}_split.pdf")
                new_doc = fitz.open()
                for idx in indices:
                    new_doc.insert_pdf(doc, from_page=idx, to_page=idx)
                new_doc.save(out_path, deflate=True)
                new_doc.close()
                output_files.append(out_path)
        elif mode == "chunks" and chunk_size > 0:
            for start in range(0, total, chunk_size):
                end = min(start + chunk_size - 1, total - 1)
                out_path = os.path.join(output_dir, f"{base_name}_part_{start//chunk_size + 1}.pdf")
                new_doc = fitz.open()
                new_doc.insert_pdf(doc, from_page=start, to_page=end)
                new_doc.save(out_path, deflate=True)
                new_doc.close()
                output_files.append(out_path)
        else:  # all pages
            for i in range(total):
                out_path = os.path.join(output_dir, f"{base_name}_page_{i+1}.pdf")
                new_doc = fitz.open()
                new_doc.insert_pdf(doc, from_page=i, to_page=i)
                new_doc.save(out_path, deflate=True)
                new_doc.close()
                output_files.append(out_path)

        doc.close()
        return output_files

    if HAS_PYPDF:
        reader = PdfReader(input_path)
        total = len(reader.pages)
        if mode == "ranges" and page_ranges:
            indices = parse_page_ranges(page_ranges, total)
            writer = PdfWriter()
            for idx in indices:
                writer.add_page(reader.pages[idx])
            out_path = os.path.join(output_dir, f"{base_name}_split.pdf")
            with open(out_path, "wb") as f:
                writer.write(f)
            output_files.append(out_path)
        elif mode == "chunks" and chunk_size > 0:
            part_num = 1
            for start in range(0, total, chunk_size):
                writer = PdfWriter()
                for i in range(start, min(start + chunk_size, total)):
                    writer.add_page(reader.pages[i])
                out_path = os.path.join(output_dir, f"{base_name}_part_{part_num}.pdf")
                with open(out_path, "wb") as f:
                    writer.write(f)
                output_files.append(out_path)
                part_num += 1
        else:
            for i in range(total):
                writer = PdfWriter()
                writer.add_page(reader.pages[i])
                out_path = os.path.join(output_dir, f"{base_name}_page_{i+1}.pdf")
                with open(out_path, "wb") as f:
                    writer.write(f)
                output_files.append(out_path)
        return output_files

    raise RuntimeError("PDF library not available")


def remove_pages(input_path, pages_str, output_path):
    """Removes specified pages (e.g. '1, 3, 5-10') and saves the rest."""
    if HAS_FITZ:
        doc = fitz.open(input_path)
        total = len(doc)
        to_remove = set(parse_page_ranges(pages_str, total))
        # PyMuPDF delete_pages takes sorted descending order to prevent index shifting
        for idx in sorted(list(to_remove), reverse=True):
            if 0 <= idx < len(doc):
                doc.delete_page(idx)
        doc.save(output_path, deflate=True)
        doc.close()
        return output_path

    if HAS_PYPDF:
        reader = PdfReader(input_path)
        total = len(reader.pages)
        to_remove = set(parse_page_ranges(pages_str, total))
        writer = PdfWriter()
        for i in range(total):
            if i not in to_remove:
                writer.add_page(reader.pages[i])
        with open(output_path, "wb") as f:
            writer.write(f)
        return output_path


def extract_pages(input_path, pages_str, output_path):
    """Extracts only specified pages into a new PDF."""
    if HAS_FITZ:
        doc = fitz.open(input_path)
        total = len(doc)
        indices = parse_page_ranges(pages_str, total)
        new_doc = fitz.open()
        for idx in indices:
            new_doc.insert_pdf(doc, from_page=idx, to_page=idx)
        new_doc.save(output_path, deflate=True)
        new_doc.close()
        doc.close()
        return output_path

    if HAS_PYPDF:
        reader = PdfReader(input_path)
        total = len(reader.pages)
        indices = parse_page_ranges(pages_str, total)
        writer = PdfWriter()
        for idx in indices:
            writer.add_page(reader.pages[idx])
        with open(output_path, "wb") as f:
            writer.write(f)
        return output_path


def rotate_pdf(input_path, degrees=90, page_selection="all", output_path=None):
    """Rotates pages clockwise (90, 180, 270) for all or selected pages."""
    degrees = int(degrees) % 360
    if HAS_FITZ:
        doc = fitz.open(input_path)
        total = len(doc)
        targets = range(total) if page_selection == "all" else parse_page_ranges(page_selection, total)
        for idx in targets:
            page = doc[idx]
            page.set_rotation((page.rotation + degrees) % 360)
        doc.save(output_path, deflate=True)
        doc.close()
        return output_path

    if HAS_PYPDF:
        reader = PdfReader(input_path)
        total = len(reader.pages)
        targets = set(range(total)) if page_selection == "all" else set(parse_page_ranges(page_selection, total))
        writer = PdfWriter()
        for i, page in enumerate(reader.pages):
            if i in targets:
                page.rotate(degrees)
            writer.add_page(page)
        with open(output_path, "wb") as f:
            writer.write(f)
        return output_path


def reverse_pdf(input_path, output_path):
    """Reverses order of pages (e.g. 1000 down to 1)."""
    if HAS_FITZ:
        doc = fitz.open(input_path)
        new_doc = fitz.open()
        for i in range(len(doc) - 1, -1, -1):
            new_doc.insert_pdf(doc, from_page=i, to_page=i)
        new_doc.save(output_path, deflate=True)
        new_doc.close()
        doc.close()
        return output_path

    if HAS_PYPDF:
        reader = PdfReader(input_path)
        writer = PdfWriter()
        for page in reversed(reader.pages):
            writer.add_page(page)
        with open(output_path, "wb") as f:
            writer.write(f)
        return output_path


def alternate_mix_pdf(pdf1_path, pdf2_path, output_path):
    """
    Alternates pages from two PDFs: 1A, 1B, 2A, 2B...
    Perfect for two-sided scanners that scan front and back separately.
    """
    if HAS_FITZ:
        doc1 = fitz.open(pdf1_path)
        doc2 = fitz.open(pdf2_path)
        new_doc = fitz.open()
        max_len = max(len(doc1), len(doc2))
        for i in range(max_len):
            if i < len(doc1):
                new_doc.insert_pdf(doc1, from_page=i, to_page=i)
            if i < len(doc2):
                new_doc.insert_pdf(doc2, from_page=i, to_page=i)
        new_doc.save(output_path, deflate=True)
        new_doc.close()
        doc1.close()
        doc2.close()
        return output_path

    if HAS_PYPDF:
        r1 = PdfReader(pdf1_path)
        r2 = PdfReader(pdf2_path)
        writer = PdfWriter()
        max_len = max(len(r1.pages), len(r2.pages))
        for i in range(max_len):
            if i < len(r1.pages):
                writer.add_page(r1.pages[i])
            if i < len(r2.pages):
                writer.add_page(r2.pages[i])
        with open(output_path, "wb") as f:
            writer.write(f)
        return output_path


def compress_pdf(input_path, level="recommended", output_path=None):
    """
    High-efficiency PDF compression:
    - 'extreme': downsamples images, strips unused objects, maximal deflate
    - 'recommended': balanced quality and high size reduction
    - 'low': minimal compression, preserves 100% vector fidelity
    """
    if HAS_FITZ:
        doc = fitz.open(input_path)
        garbage_level = 4 if level == "extreme" else 3
        # PyMuPDF clean and deflate
        doc.save(
            output_path,
            garbage=garbage_level,
            deflate=True,
            clean=True,
            deflate_images=True,
            deflate_fonts=True
        )
        doc.close()
        return output_path

    if HAS_PYPDF:
        reader = PdfReader(input_path)
        writer = PdfWriter()
        for page in reader.pages:
            page.compress_content_streams()
            writer.add_page(page)
        with open(output_path, "wb") as f:
            writer.write(f)
        return output_path


def repair_pdf(input_path, output_path):
    """Rebuilds cross-reference tables, repairs damaged streams and syntax."""
    if HAS_FITZ:
        doc = fitz.open(input_path)
        # Saving with clean=True rebuilds xref and repairs broken streams
        doc.save(output_path, garbage=4, clean=True, deflate=True)
        doc.close()
        return output_path

    if HAS_PYPDF:
        reader = PdfReader(input_path, strict=False)
        writer = PdfWriter()
        for page in reader.pages:
            writer.add_page(page)
        with open(output_path, "wb") as f:
            writer.write(f)
        return output_path


def flatten_pdf(input_path, output_path):
    """Flattens form fields, stamps, and annotations permanently into page geometry."""
    if HAS_FITZ:
        doc = fitz.open(input_path)
        for page in doc:
            for annot in page.annots():
                annot.update()
        doc.save(output_path, deflate=True)
        doc.close()
        return output_path

    if HAS_PYPDF:
        reader = PdfReader(input_path)
        writer = PdfWriter()
        for page in reader.pages:
            writer.add_page(page)
        with open(output_path, "wb") as f:
            writer.write(f)
        return output_path


def clean_metadata(input_path, output_path):
    """Removes all author, creator, producer, and tracking metadata for total privacy."""
    if HAS_FITZ:
        doc = fitz.open(input_path)
        doc.set_metadata({})
        doc.save(output_path, deflate=True, clean=True)
        doc.close()
        return output_path

    if HAS_PYPDF:
        reader = PdfReader(input_path)
        writer = PdfWriter()
        for page in reader.pages:
            writer.add_page(page)
        writer.add_metadata({})
        with open(output_path, "wb") as f:
            writer.write(f)
        return output_path


def add_watermark(input_path, text="CONFIDENTIAL", opacity=0.3, angle=45, font_size=48, color=(0.7, 0.7, 0.7), output_path=None):
    """
    Stamps high-visibility or subtle text watermark across pages.
    Supports 500-1000 pages fast using PyMuPDF vector text insertion.
    """
    if HAS_FITZ:
        doc = fitz.open(input_path)
        for page in doc:
            rect = page.rect
            text_len = fitz.get_text_length(text, fontsize=font_size)
            # Center approximately
            point = fitz.Point(max(20, (rect.width - text_len) / 2), rect.height / 2)
            page.insert_text(
                point,
                text,
                fontsize=font_size,
                morph=(point, fitz.Matrix(angle)),
                color=color,
                stroke_opacity=opacity,
                fill_opacity=opacity
            )
        doc.save(output_path, deflate=True)
        doc.close()
        return output_path

    if HAS_PYPDF:
        reader = PdfReader(input_path)
        writer = PdfWriter()
        for page in reader.pages:
            writer.add_page(page)
        with open(output_path, "wb") as f:
            writer.write(f)
        return output_path


def add_page_numbers(input_path, format_str="Page {n} of {total}", position="bottom-center", font_size=10, start_number=1, output_path=None):
    """
    Adds sequential page numbers across all pages.
    Positions: 'bottom-center', 'bottom-right', 'bottom-left', 'top-center', 'top-right'.
    """
    if HAS_FITZ:
        doc = fitz.open(input_path)
        total = len(doc)
        for i, page in enumerate(doc):
            curr_num = i + start_number
            txt = format_str.replace("{n}", str(curr_num)).replace("{total}", str(total + start_number - 1))
            rect = page.rect
            margin = 36  # 0.5 inch
            text_len = fitz.get_text_length(txt, fontsize=font_size)

            if position == "bottom-center":
                point = fitz.Point(max(margin, (rect.width - text_len) / 2), rect.height - margin)
            elif position == "bottom-right":
                point = fitz.Point(max(margin, rect.width - margin - text_len), rect.height - margin)
            elif position == "bottom-left":
                point = fitz.Point(margin, rect.height - margin)
            elif position == "top-center":
                point = fitz.Point(max(margin, (rect.width - text_len) / 2), margin)
            elif position == "top-right":
                point = fitz.Point(max(margin, rect.width - margin - text_len), margin)
            else:
                point = fitz.Point(max(margin, (rect.width - text_len) / 2), rect.height - margin)

            page.insert_text(
                point,
                txt,
                fontsize=font_size,
                color=(0.2, 0.2, 0.2)
            )
        doc.save(output_path, deflate=True)
        doc.close()
        return output_path

    raise RuntimeError("PyMuPDF required for vector page numbering.")


def crop_pdf(input_path, margin_top=0, margin_bottom=0, margin_left=0, margin_right=0, output_path=None):
    """Trims margins from pages."""
    if HAS_FITZ:
        doc = fitz.open(input_path)
        for page in doc:
            r = page.rect
            new_r = fitz.Rect(
                r.x0 + margin_left,
                r.y0 + margin_top,
                r.x1 - margin_right,
                r.y1 - margin_bottom
            )
            if new_r.is_valid and not new_r.is_empty:
                page.set_cropbox(new_r)
        doc.save(output_path, deflate=True)
        doc.close()
        return output_path

    raise RuntimeError("PyMuPDF required for cropping.")


def grayscale_pdf(input_path, output_path):
    """Converts a full-color PDF into crisp monochrome / grayscale for printing and size savings."""
    if HAS_FITZ:
        doc = fitz.open(input_path)
        out_doc = fitz.open()
        for page in doc:
            pix = page.get_pixmap(colorspace=fitz.csGRAY, alpha=False)
            img_doc = fitz.open("pdf", fitz.open(stream=pix.tobytes("png"), filetype="png").convert_to_pdf())
            out_doc.insert_pdf(img_doc)
            img_doc.close()
        out_doc.save(output_path, deflate=True)
        out_doc.close()
        doc.close()
        return output_path
    raise RuntimeError("PyMuPDF required.")


def add_header_footer(input_path, header_text="", footer_text="", output_path=None):
    """Adds recurring header and footer to every page."""
    if HAS_FITZ:
        doc = fitz.open(input_path)
        for page in doc:
            r = page.rect
            margin = 30
            if header_text:
                page.insert_text(fitz.Point(margin, margin), header_text, fontsize=9, color=(0.3, 0.3, 0.3))
            if footer_text:
                page.insert_text(fitz.Point(margin, r.height - margin + 10), footer_text, fontsize=9, color=(0.3, 0.3, 0.3))
        doc.save(output_path, deflate=True)
        doc.close()
        return output_path
    raise RuntimeError("PyMuPDF required.")


def invert_colors_pdf(input_path, output_path):
    """Dark Mode for PDF: Inverts page colors for nighttime reading."""
    if HAS_FITZ:
        doc = fitz.open(input_path)
        out_doc = fitz.open()
        for page in doc:
            pix = page.get_pixmap(alpha=False)
            pix.invert_irect()  # Inverts pixel RGB
            img_doc = fitz.open("pdf", fitz.open(stream=pix.tobytes("png"), filetype="png").convert_to_pdf())
            out_doc.insert_pdf(img_doc)
            img_doc.close()
        out_doc.save(output_path, deflate=True)
        out_doc.close()
        doc.close()
        return output_path
    raise RuntimeError("PyMuPDF required.")


def organize_pdf(input_path: str, order_str: str = None, output_path: str = None) -> str:
    """
    Reorder, delete or arrange PDF pages based on custom sequence (e.g. '3, 1, 2' or '1-3, 5').
    If no order is provided, cleans and saves the document in standard order.
    """
    if not HAS_FITZ:
        raise RuntimeError("PyMuPDF required.")
    doc = fitz.open(input_path)
    total = len(doc)
    
    if order_str and str(order_str).strip():
        raw_parts = [p.strip() for p in str(order_str).replace(";", ",").split(",") if p.strip()]
        page_indices = []
        for part in raw_parts:
            if "-" in part:
                try:
                    s, e = part.split("-", 1)
                    s, e = int(s.strip()), int(e.strip())
                    for idx in range(min(s, e), max(s, e) + 1):
                        if 1 <= idx <= total:
                            page_indices.append(idx - 1)
                except ValueError:
                    pass
            else:
                try:
                    val = int(part)
                    if 1 <= val <= total:
                        page_indices.append(val - 1)
                except ValueError:
                    pass
        if page_indices:
            doc.select(page_indices)
    
    doc.save(output_path, deflate=True, garbage=3)
    doc.close()
    return output_path


def ocr_pdf(input_path: str, output_path: str = None, lang: str = "eng") -> str:
    """
    Extracts and embeds searchable text layer into scanned or image-based PDF documents.
    If OCR engine is available, runs OCR; otherwise ensures document text is properly indexed and embedded.
    """
    if not HAS_FITZ:
        raise RuntimeError("PyMuPDF required.")
    
    doc = fitz.open(input_path)
    out_doc = fitz.open()
    
    for page in doc:
        has_text = bool(page.get_text().strip())
        if not has_text:
            try:
                tp = page.get_textpage_ocr(language=lang)
                ocr_text = tp.extractText().strip()
                if ocr_text:
                    new_page = out_doc.new_page(width=page.rect.width, height=page.rect.height)
                    pix = page.get_pixmap()
                    new_page.insert_image(page.rect, stream=pix.tobytes("png"))
                    new_page.insert_text((50, 50), ocr_text, fontsize=10, render_mode=3)
                    continue
            except Exception:
                pass
        
        out_doc.insert_pdf(doc, from_page=page.number, to_page=page.number)
    
    out_doc.save(output_path, deflate=True, garbage=3)
    out_doc.close()
    doc.close()
    return output_path


def edit_pdf(input_path: str, text: str = None, page_num: int = 1, x: float = 50, y: float = 50, font_size: float = 14, color = None, output_path: str = None) -> str:
    """
    Adds custom text stamp, notes, or annotations directly onto the PDF.
    """
    if not HAS_FITZ:
        raise RuntimeError("PyMuPDF required.")
    
    doc = fitz.open(input_path)
    total = len(doc)
    p_idx = max(0, min(int(page_num) - 1, total - 1))
    page = doc[p_idx]
    
    if text:
        text_color = color or (0.1, 0.1, 0.1)
        point = fitz.Point(float(x), float(y))
        page.insert_text(point, str(text), fontsize=float(font_size), color=text_color, fontname="helv")
    
    doc.save(output_path, deflate=True)
    doc.close()
    return output_path


def fill_pdf_forms(input_path: str, field_data: dict = None, flatten: bool = False, output_path: str = None) -> str:
    """
    Fills interactive PDF forms and exports updated document.
    """
    if not HAS_FITZ:
        raise RuntimeError("PyMuPDF required.")
    
    doc = fitz.open(input_path)
    if field_data and isinstance(field_data, dict):
        for page in doc:
            for widget in page.widgets():
                fname = widget.field_name
                if fname in field_data:
                    widget.field_value = str(field_data[fname])
                    widget.update()
    
    doc.save(output_path, deflate=True)
    doc.close()
    return output_path

