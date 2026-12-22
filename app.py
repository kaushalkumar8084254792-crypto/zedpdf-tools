"""
Main Flask Server for All-In-One Free PDF Tools
100% Free - Unlimited Pages (500 - 1000+ Pages) - No Sign-In Required
"""
import os
import time
import uuid
import json
from flask import Flask, render_template, request, jsonify, send_file, send_from_directory, abort, Response, redirect
from werkzeug.utils import secure_filename
from werkzeug.middleware.proxy_fix import ProxyFix

from engine.seo_content import (
    get_tool_seo_data, BLOG_ARTICLES, BLOG_BY_SLUG, LEGAL_PAGES_DATA, SITE_DOMAIN
)
from engine.i18n_data import I18N_DATA, RTL_LANGS, SUPPORTED_UI_LANGS

from engine.pdf_core import (
    merge_pdfs, split_pdf, remove_pages, extract_pages,
    rotate_pdf, reverse_pdf, alternate_mix_pdf, compress_pdf,
    repair_pdf, flatten_pdf, clean_metadata, add_watermark,
    add_page_numbers, crop_pdf, get_pdf_info,
    organize_pdf, ocr_pdf, edit_pdf, fill_pdf_forms
)
from engine.pdf_translator import (
    start_book_translation, get_job_status, SUPPORTED_LANGUAGES, translate_text_free
)
from engine.pdf_converter import (
    images_to_pdf, pdf_to_images, extract_all_images,
    pdf_to_docx, docx_to_pdf, pdf_to_xlsx, xlsx_to_pdf,
    pdf_to_txt, txt_to_pdf, pdf_to_markdown, markdown_to_pdf,
    pdf_to_pdfa, pdf_to_pptx, pptx_to_pdf, html_to_pdf
)
from engine.pdf_security import (
    protect_pdf, unlock_pdf, sign_pdf, redact_pdf, compare_pdf
)
from engine.pdf_ai import (
    summarize_pdf, pdf_analytics, search_qa_pdf
)

app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)
app.config['MAX_CONTENT_LENGTH'] = 1024 * 1024 * 1024  # 1 GB upload support for massive 1000-page files
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'uploads')
app.config['OUTPUT_FOLDER'] = os.path.join(os.path.dirname(__file__), 'outputs')

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)


def get_site_domain():
    """Return configured SITE_DOMAIN env var or active live request origin."""
    env_domain = os.environ.get('SITE_DOMAIN', '').strip().rstrip('/')
    if env_domain:
        return env_domain
    if request:
        return request.url_root.rstrip('/')
    return SITE_DOMAIN


@app.context_processor
def inject_site_domain():
    return {"site_domain": get_site_domain(), "nav_tools": TOOLS_CATALOG}

# Google Core Web Vitals & Security Headers for Top Ranking
@app.after_request
def add_seo_performance_headers(response):
    if request.path.startswith('/static/'):
        response.headers['Cache-Control'] = 'public, max-age=31536000, immutable'
    elif request.path in ('/sitemap.xml', '/robots.txt'):
        response.headers['Cache-Control'] = 'public, max-age=3600'
    else:
        response.headers['Cache-Control'] = 'public, max-age=3600, must-revalidate'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'SAMEORIGIN'
    response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
    response.headers['Cross-Origin-Opener-Policy'] = 'same-origin'
    if request.is_secure or request.headers.get('X-Forwarded-Proto', '') == 'https':
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    return response

# 52 Tools Definition
TOOLS_CATALOG = [
    # Organize
    {"id": "merge", "slug": "merge-pdf", "name": "Merge PDF", "category": "organize", "color": "#EE6C4D", "desc": "Combine PDFs in the order you want with the easiest PDF merger.", "accept": ".pdf", "multiple": True},
    {"id": "split", "slug": "split-pdf", "name": "Split PDF", "category": "organize", "color": "#EE6C4D", "desc": "Separate one page or a whole set into independent PDF files.", "accept": ".pdf", "multiple": False},
    {"id": "remove-pages", "slug": "remove-pages", "name": "Remove Pages", "category": "organize", "color": "#EE6C4D", "desc": "Delete unwanted pages from your document in seconds.", "accept": ".pdf", "multiple": False},
    {"id": "extract-pages", "slug": "extract-pages", "name": "Extract Pages", "category": "organize", "color": "#EE6C4D", "desc": "Extract chosen pages into a new compact PDF.", "accept": ".pdf", "multiple": False},
    {"id": "organize", "slug": "organize-pdf", "name": "Organize PDF", "category": "organize", "color": "#EE6C4D", "desc": "Sort, reorder, delete or add pages in visual grid mode.", "accept": ".pdf", "multiple": False},
    {"id": "reverse", "slug": "reverse-pdf", "name": "Reverse PDF Pages", "category": "organize", "color": "#EE6C4D", "desc": "Invert page order from 1000 down to 1 with one click.", "accept": ".pdf", "multiple": False},
    {"id": "alternate-mix", "slug": "alternate-mix", "name": "Alternate & Mix PDF", "category": "organize", "color": "#EE6C4D", "desc": "Interleave pages from 2 documents, perfect for double-sided scanner scans.", "accept": ".pdf", "multiple": True},
    {"id": "scan-pdf", "slug": "scan-pdf", "name": "Scan to PDF", "category": "organize", "color": "#EE6C4D", "desc": "Capture or compile scanned document photos into PDF.", "accept": ".jpg,.png,.webp,.jpeg", "multiple": True},

    # Optimize
    {"id": "compress", "slug": "compress-pdf", "name": "Compress PDF", "category": "optimize", "color": "#8FBC5D", "desc": "Reduce file size up to 90% while preserving maximum visual quality.", "accept": ".pdf", "multiple": False},
    {"id": "repair", "slug": "repair-pdf", "name": "Repair PDF", "category": "optimize", "color": "#8FBC5D", "desc": "Recover and rebuild damaged, corrupt, or unreadable PDF files.", "accept": ".pdf", "multiple": False},
    {"id": "flatten", "slug": "flatten-pdf", "name": "Flatten PDF", "category": "optimize", "color": "#8FBC5D", "desc": "Flatten form fields and interactive annotations permanently.", "accept": ".pdf", "multiple": False},
    {"id": "clean-metadata", "slug": "clean-metadata", "name": "Sanitize & Clean Metadata", "category": "optimize", "color": "#8FBC5D", "desc": "Wipe author, creator, device and hidden tracking metadata.", "accept": ".pdf", "multiple": False},
    {"id": "grayscale", "slug": "grayscale-pdf", "name": "Grayscale & B/W PDF", "category": "optimize", "color": "#8FBC5D", "desc": "Convert color PDF into monochrome black & white for ink saving.", "accept": ".pdf", "multiple": False},
    {"id": "invert-colors", "slug": "invert-pdf-colors", "name": "Dark Mode & Invert PDF", "category": "optimize", "color": "#8FBC5D", "desc": "Invert colors for comfortable high-contrast night reading.", "accept": ".pdf", "multiple": False},
    {"id": "ocr", "slug": "ocr-pdf", "name": "OCR PDF", "category": "optimize", "color": "#8FBC5D", "desc": "Extract and embed searchable text layer into scanned documents.", "accept": ".pdf", "multiple": False},
    {"id": "pdf-analytics", "slug": "pdf-analytics", "name": "PDF Analytics & Word Count", "category": "optimize", "color": "#8FBC5D", "desc": "Inspect page count, character count, word count, reading time & keywords.", "accept": ".pdf", "multiple": False},

    # Convert to PDF
    {"id": "jpg-to-pdf", "slug": "jpg-to-pdf", "name": "JPG to PDF", "category": "convert", "color": "#D6BF2D", "desc": "Convert JPG, PNG, WebP images to formatted PDF in seconds.", "accept": ".jpg,.jpeg,.png,.webp,.bmp", "multiple": True},
    {"id": "png-to-pdf", "slug": "png-to-pdf", "name": "PNG to PDF (Transparent)", "category": "convert", "color": "#D6BF2D", "desc": "Convert transparent PNGs into clean vector PDFs.", "accept": ".png", "multiple": True},
    {"id": "word-to-pdf", "slug": "word-to-pdf", "name": "Word to PDF", "category": "convert", "color": "#5F83C6", "desc": "Convert DOCX documents into clean, universally viewable PDF.", "accept": ".docx", "multiple": False},
    {"id": "pptx-to-pdf", "slug": "powerpoint-to-pdf", "name": "PowerPoint to PDF", "category": "convert", "color": "#E05238", "desc": "Convert PowerPoint PPT and PPTX presentations into high-quality PDF documents.", "accept": ".pptx,.ppt", "multiple": False},
    {"id": "excel-to-pdf", "slug": "excel-to-pdf", "name": "Excel to PDF", "category": "convert", "color": "#5EA162", "desc": "Convert Excel XLSX spreadsheets into structured PDF tables.", "accept": ".xlsx", "multiple": False},
    {"id": "txt-to-pdf", "slug": "txt-to-pdf", "name": "Text (TXT) to PDF", "category": "convert", "color": "#5F83C6", "desc": "Transform plain text files into paginated, styled PDF books.", "accept": ".txt", "multiple": False},
    {"id": "md-to-pdf", "slug": "md-to-pdf", "name": "Markdown to PDF", "category": "convert", "color": "#7253E2", "desc": "Render formatted Markdown .md documentation into PDF reports.", "accept": ".md,.markdown", "multiple": False},
    {"id": "html-to-pdf", "slug": "html-to-pdf", "name": "HTML to PDF", "category": "convert", "color": "#D6BF2D", "desc": "Convert HTML code or web documents into printable PDF.", "accept": ".html,.htm", "multiple": False},

    # Convert from PDF
    {"id": "pdf-to-jpg", "slug": "pdf-to-jpg", "name": "PDF to JPG", "category": "convert", "color": "#D6BF2D", "desc": "Convert every PDF page into high-resolution JPG images.", "accept": ".pdf", "multiple": False},
    {"id": "pdf-to-png", "slug": "pdf-to-png", "name": "PDF to PNG (Lossless)", "category": "convert", "color": "#D6BF2D", "desc": "Render crisp lossless PNG graphics from each PDF page.", "accept": ".pdf", "multiple": False},
    {"id": "pdf-to-word", "slug": "pdf-to-word", "name": "PDF to Word", "category": "convert", "color": "#5F83C6", "desc": "Convert PDF files into editable Microsoft Word DOCX documents.", "accept": ".pdf", "multiple": False},
    {"id": "pdf-to-pptx", "slug": "pdf-to-powerpoint", "name": "PDF to PowerPoint", "category": "convert", "color": "#D04423", "desc": "Convert PDF documents into editable Microsoft PowerPoint presentations (PPTX).", "accept": ".pdf", "multiple": False},
    {"id": "pdf-to-excel", "slug": "pdf-to-excel", "name": "PDF to Excel", "category": "convert", "color": "#5EA162", "desc": "Extract tables and structured data from PDF into Excel XLSX.", "accept": ".pdf", "multiple": False},
    {"id": "pdf-to-txt", "slug": "pdf-to-txt", "name": "PDF to Text (TXT)", "category": "convert", "color": "#5F83C6", "desc": "Extract all plain text from 500-1000 page PDFs instantly.", "accept": ".pdf", "multiple": False},
    {"id": "pdf-to-markdown", "slug": "pdf-to-markdown", "name": "PDF to Markdown", "category": "convert", "color": "#7253E2", "desc": "Turn PDFs into Markdown files for LLMs, notes, and docs.", "accept": ".pdf", "multiple": False},
    {"id": "extract-images", "slug": "extract-images", "name": "Extract All Images", "category": "convert", "color": "#D6BF2D", "desc": "Extract all embedded photos and raster graphics into a ZIP file.", "accept": ".pdf", "multiple": False},
    {"id": "pdf-to-pdfa", "slug": "convert-pdf-to-pdfa", "name": "PDF to PDF/A", "category": "convert", "color": "#4A7AAB", "desc": "Transform your PDF to ISO-standard PDF/A for long-term archiving.", "accept": ".pdf", "multiple": False},

    # Edit
    {"id": "rotate", "slug": "rotate-pdf", "name": "Rotate PDF", "category": "edit organize", "color": "#AB6993", "desc": "Rotate pages 90, 180, or 270 degrees in batch or individually.", "accept": ".pdf", "multiple": False},
    {"id": "crop", "slug": "crop-pdf", "name": "Crop PDF", "category": "edit organize", "color": "#AB6993", "desc": "Trim margins of PDF documents or crop to custom bounding box.", "accept": ".pdf", "multiple": False},
    {"id": "watermark", "slug": "pdf-add-watermark", "name": "Add Watermark", "category": "edit", "color": "#AB6993", "desc": "Stamp text or logo over PDF with custom opacity, rotation, and font.", "accept": ".pdf", "multiple": False},
    {"id": "page-number", "slug": "add-pdf-page-number", "name": "Add Page Numbers", "category": "edit", "color": "#AB6993", "desc": "Add custom page numbers: Page X of Y, positions, typography.", "accept": ".pdf", "multiple": False},
    {"id": "header-footer", "slug": "add-header-footer", "name": "Add Header & Footer", "category": "edit", "color": "#AB6993", "desc": "Add recurring running headers, document title, and dates.", "accept": ".pdf", "multiple": False},
    {"id": "edit-pdf", "slug": "edit-pdf", "name": "Edit PDF", "category": "edit", "color": "#AB6993", "desc": "Add text, drawings, freehand shapes, and annotations directly on PDF.", "accept": ".pdf", "multiple": False},
    {"id": "pdf-forms", "slug": "pdf-forms", "name": "PDF Forms Filler", "category": "edit", "color": "#AB6993", "desc": "Fill interactive PDF forms and generate standardized outputs.", "accept": ".pdf", "multiple": False},

    # Security
    {"id": "protect", "slug": "protect-pdf", "name": "Protect PDF", "category": "security", "color": "#4A7AAB", "desc": "Encrypt PDF documents with 256-bit AES military-grade passwords.", "accept": ".pdf", "multiple": False},
    {"id": "unlock", "slug": "unlock-pdf", "name": "Unlock PDF", "category": "security", "color": "#4A7AAB", "desc": "Remove passwords and security restrictions from your PDFs.", "accept": ".pdf", "multiple": False},
    {"id": "sign", "slug": "sign-pdf", "name": "Sign PDF", "category": "security", "color": "#4A7AAB", "desc": "Draw or upload electronic signatures and place anywhere on pages.", "accept": ".pdf", "multiple": False},
    {"id": "redact", "slug": "redact-pdf", "name": "Redact PDF", "category": "security", "color": "#4A7AAB", "desc": "Permanently black-out sensitive PII, emails, phones, and secrets.", "accept": ".pdf", "multiple": False},
    {"id": "compare", "slug": "compare-pdf", "name": "Compare PDF", "category": "security", "color": "#4A7AAB", "desc": "Side-by-side visual and textual document version comparison.", "accept": ".pdf", "multiple": True},

    # Intelligence
    {"id": "translate", "slug": "translate-pdf", "name": "PDF Book Translator (500+ Pages)", "category": "intelligence", "color": "#7253E2", "desc": "Translate 500-1000 page books between 100+ languages without limits.", "accept": ".pdf", "multiple": False},
    {"id": "summarize", "slug": "pdf-summarize", "name": "AI PDF Summarizer", "category": "intelligence", "color": "#7253E2", "desc": "Extract concise executive summaries and key points in seconds.", "accept": ".pdf", "multiple": False},
    {"id": "chat-pdf", "slug": "chat-with-pdf", "name": "Chat & Q&A with PDF", "category": "intelligence", "color": "#7253E2", "desc": "Ask any question about your 1000-page PDF and get instant answers.", "accept": ".pdf", "multiple": False}
]

# Helper for finding tool
TOOLS_BY_SLUG = {t["slug"]: t for t in TOOLS_CATALOG}
# Aliases for convenience and compatibility (e.g. iLovePDF / classic urls)
SLUG_ALIASES = {
    "powerpoint_to_pdf": "powerpoint-to-pdf",
    "powerpoint-to-pdf": "powerpoint-to-pdf",
    "pdf_to_powerpoint": "pdf-to-powerpoint",
    "pdf-to-powerpoint": "pdf-to-powerpoint",
    "word_to_pdf": "word-to-pdf",
    "pdf_to_word": "pdf-to-word",
    "excel_to_pdf": "excel-to-pdf",
    "pdf_to_excel": "pdf-to-excel",
    "jpg_to_pdf": "jpg-to-pdf",
    "pdf_to_jpg": "pdf-to-jpg",
    "merge_pdf": "merge-pdf",
    "split_pdf": "split-pdf",
    "compress_pdf": "compress-pdf",
    "crop_pdf": "crop-pdf",
    "crop-pdf": "crop-pdf",
    "pdf_crop": "crop-pdf",
    "rotate_pdf": "rotate-pdf",
    "rotate-pdf": "rotate-pdf",
    "pdf_add_watermark": "pdf-add-watermark",
    "pdf-add-watermark": "pdf-add-watermark",
    "watermark_pdf": "pdf-add-watermark",
    "watermark-pdf": "pdf-add-watermark",
    "add_pdf_page_number": "add-pdf-page-number",
    "edit_pdf": "edit-pdf",
    "edit-pdf": "edit-pdf",
    "pdf-editor": "edit-pdf",
    "pdf_editor": "edit-pdf",
    "pdf_forms": "pdf-forms",
    "ocr_pdf": "ocr-pdf",
    "ocr-pdf": "ocr-pdf",
    "sign_pdf": "sign-pdf",
    "sign-pdf": "sign-pdf",
    "protect_pdf": "protect-pdf",
    "protect-pdf": "protect-pdf",
    "unlock_pdf": "unlock-pdf",
    "unlock-pdf": "unlock-pdf",
    "pdf-translator": "translate-pdf",
    "pdf_translator": "translate-pdf",
    "translate_pdf": "translate-pdf",
    "translate-pdf": "translate-pdf",
    "ai-summarizer": "pdf-summarize",
    "ai_summarizer": "pdf-summarize",
    "pdf_summarize": "pdf-summarize",
    "pdf-summarize": "pdf-summarize",
    "chat-pdf": "chat-with-pdf",
    "chat_pdf": "chat-with-pdf",
    "chat_with_pdf": "chat-with-pdf",
    "chat-with-pdf": "chat-with-pdf"
}
for alias, target in SLUG_ALIASES.items():
    if target in TOOLS_BY_SLUG and alias not in TOOLS_BY_SLUG:
        TOOLS_BY_SLUG[alias] = TOOLS_BY_SLUG[target]

TOOLS_BY_ID = {t["id"]: t for t in TOOLS_CATALOG}


def render_localized_home(lang_code='en'):
    code = (lang_code or 'en').lower()
    if code not in I18N_DATA:
        code = 'en'
    domain = get_site_domain()
    canonical = f"{domain}/" if code == 'en' else f"{domain}/{code}"
    return render_template(
        'index.html',
        tools=TOOLS_CATALOG,
        languages=SUPPORTED_LANGUAGES,
        current_lang=code,
        html_dir='rtl' if code in RTL_LANGS else 'ltr',
        ui=I18N_DATA.get(code, I18N_DATA['en']),
        canonical_url=canonical
    )


@app.route('/')
def index():
    q_lang = request.args.get('lang', '').strip().lower()
    if q_lang and q_lang in I18N_DATA and q_lang != 'en':
        return redirect(f"/{q_lang}", code=301)
    return render_localized_home('en')


@app.route('/tool/<slug>')
def tool_page(slug):
    tool = TOOLS_BY_SLUG.get(slug)
    if not tool:
        alias = SLUG_ALIASES.get(slug)
        if alias:
            tool = TOOLS_BY_SLUG.get(alias)
    if not tool:
        abort(404)
    seo_data = get_tool_seo_data(tool)
    return render_template(
        'tool.html',
        tool=tool,
        all_tools=TOOLS_CATALOG,
        languages=SUPPORTED_LANGUAGES,
        seo=seo_data
    )


@app.route('/powerpoint_to_pdf')
@app.route('/powerpoint-to-pdf')
def route_powerpoint_to_pdf():
    return tool_page("powerpoint-to-pdf")


@app.route('/pdf_to_powerpoint')
@app.route('/pdf-to-powerpoint')
def route_pdf_to_powerpoint():
    return tool_page("pdf-to-powerpoint")


@app.route('/crop_pdf')
@app.route('/crop-pdf')
def route_crop_pdf():
    return tool_page("crop-pdf")


@app.route('/rotate_pdf')
@app.route('/rotate-pdf')
def route_rotate_pdf():
    return tool_page("rotate-pdf")


@app.route('/api/tools')
def api_tools():
    return jsonify({"tools": TOOLS_CATALOG})


@app.route('/api/info', methods=['POST'])
def api_info():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    f = request.files['file']
    filename = secure_filename(f.filename) or "upload.pdf"
    temp_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{uuid.uuid4()}_{filename}")
    f.save(temp_path)
    
    info = get_pdf_info(temp_path)
    return jsonify(info)


@app.route('/api/process', methods=['POST'])
def api_process():
    tool_id = request.form.get('tool_id')
    tool = TOOLS_BY_ID.get(tool_id)
    if not tool:
        return jsonify({"error": f"Unknown tool: {tool_id}"}), 400

    uploaded_files = request.files.getlist('files')
    if not uploaded_files or not uploaded_files[0].filename:
        return jsonify({"error": "No files uploaded."}), 400

    saved_paths = []
    session_id = str(uuid.uuid4())[:8]

    for f in uploaded_files:
        orig_name = secure_filename(f.filename) or f"document_{session_id}.pdf"
        dest_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{session_id}_{orig_name}")
        f.save(dest_path)
        saved_paths.append(dest_path)

    primary_file = saved_paths[0]
    base_name = os.path.splitext(os.path.basename(primary_file))[0]
    out_dir = app.config['OUTPUT_FOLDER']

    try:
        # Route based on tool_id
        if tool_id == "merge":
            out_name = f"merged_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            merge_pdfs(saved_paths, out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "split":
            mode = request.form.get("mode", "ranges")
            ranges = request.form.get("ranges", "1-5")
            chunk = int(request.form.get("chunk_size", 1))
            res_files = split_pdf(primary_file, mode=mode, page_ranges=ranges, chunk_size=chunk, output_dir=out_dir)
            if not res_files:
                return jsonify({"error": "No pages produced by split ranges"}), 400
            first_out = os.path.basename(res_files[0])
            return jsonify({"success": True, "download_url": f"/api/download/{first_out}", "filename": first_out, "count": len(res_files)})

        elif tool_id == "remove-pages":
            pages_str = request.form.get("pages", "1")
            out_name = f"pages_removed_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            remove_pages(primary_file, pages_str, out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "extract-pages":
            pages_str = request.form.get("pages", "1")
            out_name = f"extracted_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            extract_pages(primary_file, pages_str, out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "reverse":
            out_name = f"reversed_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            reverse_pdf(primary_file, out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "alternate-mix":
            if len(saved_paths) < 2:
                return jsonify({"error": "Please upload 2 PDFs to alternate and mix."}), 400
            out_name = f"alternated_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            alternate_mix_pdf(saved_paths[0], saved_paths[1], out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "rotate":
            degrees = int(request.form.get("degrees", 90))
            pages = request.form.get("pages", "all")
            out_name = f"rotated_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            rotate_pdf(primary_file, degrees, pages, out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "compress":
            level = request.form.get("level", "recommended")
            out_name = f"compressed_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            compress_pdf(primary_file, level, out_path)
            orig_size = os.path.getsize(primary_file)
            new_size = os.path.getsize(out_path)
            saved_pct = round(max(0, (orig_size - new_size) / (orig_size or 1)) * 100, 1)
            return jsonify({
                "success": True,
                "download_url": f"/api/download/{out_name}",
                "filename": out_name,
                "orig_size": orig_size,
                "new_size": new_size,
                "saved_percent": saved_pct
            })

        elif tool_id == "repair":
            out_name = f"repaired_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            repair_pdf(primary_file, out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "flatten":
            out_name = f"flattened_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            flatten_pdf(primary_file, out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "clean-metadata":
            out_name = f"sanitized_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            clean_metadata(primary_file, out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "grayscale":
            from engine.pdf_core import grayscale_pdf
            out_name = f"grayscale_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            grayscale_pdf(primary_file, out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "invert-colors":
            from engine.pdf_core import invert_colors_pdf
            out_name = f"darkmode_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            invert_colors_pdf(primary_file, out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "header-footer":
            from engine.pdf_core import add_header_footer
            h_text = request.form.get("header_text", "Document Header")
            f_text = request.form.get("footer_text", "Page Footer")
            out_name = f"header_footer_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            add_header_footer(primary_file, h_text, f_text, out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id in ("jpg-to-pdf", "png-to-pdf", "scan-pdf"):
            out_name = f"images_to_pdf_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            images_to_pdf(saved_paths, out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id in ("pdf-to-jpg", "pdf-to-png"):
            fmt = "png" if tool_id == "pdf-to-png" else request.form.get("format", "jpg")
            dpi = int(request.form.get("dpi", 150))
            res_images = pdf_to_images(primary_file, out_dir, format=fmt, dpi=dpi)
            first_out = os.path.basename(res_images[0])
            return jsonify({"success": True, "download_url": f"/api/download/{first_out}", "filename": first_out, "count": len(res_images)})

        elif tool_id == "extract-images":
            res_files = extract_all_images(primary_file, out_dir)
            first_out = os.path.basename(res_files[0])
            return jsonify({"success": True, "download_url": f"/api/download/{first_out}", "filename": first_out})

        elif tool_id == "word-to-pdf":
            out_name = f"word_converted_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            docx_to_pdf(primary_file, out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id in ("pptx-to-pdf", "powerpoint-to-pdf"):
            out_name = f"powerpoint_converted_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            pptx_to_pdf(primary_file, out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "pdf-to-word":
            out_name = f"converted_{session_id}.docx"
            out_path = os.path.join(out_dir, out_name)
            pdf_to_docx(primary_file, out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id in ("pdf-to-pptx", "pdf-to-powerpoint"):
            out_name = f"presentation_{session_id}.pptx"
            out_path = os.path.join(out_dir, out_name)
            pdf_to_pptx(primary_file, out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "excel-to-pdf":
            out_name = f"excel_converted_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            xlsx_to_pdf(primary_file, out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "pdf-to-excel":
            out_name = f"extracted_tables_{session_id}.xlsx"
            out_path = os.path.join(out_dir, out_name)
            pdf_to_xlsx(primary_file, out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "pdf-to-txt":
            out_name = f"extracted_text_{session_id}.txt"
            out_path = os.path.join(out_dir, out_name)
            pdf_to_txt(primary_file, out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "txt-to-pdf":
            out_name = f"text_to_pdf_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            txt_to_pdf(primary_file, out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "pdf-to-markdown":
            out_name = f"converted_{session_id}.md"
            out_path = os.path.join(out_dir, out_name)
            pdf_to_markdown(primary_file, out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "md-to-pdf":
            out_name = f"markdown_to_pdf_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            markdown_to_pdf(primary_file, out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "pdf-to-pdfa":
            out_name = f"archival_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            pdf_to_pdfa(primary_file, out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "watermark":
            text = request.form.get("text", "CONFIDENTIAL")
            opacity = float(request.form.get("opacity", 0.3))
            angle = int(request.form.get("angle", 45))
            size = int(request.form.get("font_size", 48))
            out_name = f"watermarked_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            add_watermark(primary_file, text, opacity=opacity, angle=angle, font_size=size, output_path=out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "page-number":
            fmt = request.form.get("format", "Page {n} of {total}")
            pos = request.form.get("position", "bottom-center")
            size = int(request.form.get("font_size", 10))
            out_name = f"numbered_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            add_page_numbers(primary_file, format_str=fmt, position=pos, font_size=size, output_path=out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "crop":
            top = float(request.form.get("margin_top", 0))
            bot = float(request.form.get("margin_bottom", 0))
            left = float(request.form.get("margin_left", 0))
            right = float(request.form.get("margin_right", 0))
            out_name = f"cropped_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            crop_pdf(primary_file, margin_top=top, margin_bottom=bot, margin_left=left, margin_right=right, output_path=out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "protect":
            user_pw = request.form.get("password", "")
            if not user_pw:
                return jsonify({"error": "Please provide a password."}), 400
            out_name = f"protected_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            protect_pdf(primary_file, user_password=user_pw, output_path=out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "unlock":
            pw = request.form.get("password", "")
            out_name = f"unlocked_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            unlock_pdf(primary_file, password=pw, output_path=out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "sign":
            sig_data = request.form.get("signature_data", "")
            page_num = int(request.form.get("page_num", 1))
            x = float(request.form.get("x", 100))
            y = float(request.form.get("y", 500))
            w = float(request.form.get("width", 150))
            h = float(request.form.get("height", 60))
            if not sig_data:
                return jsonify({"error": "Signature drawing or image is required."}), 400
            out_name = f"signed_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            sign_pdf(primary_file, sig_data, page_num=page_num, x=x, y=y, width=w, height=h, output_path=out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "redact":
            keywords = [k.strip() for k in request.form.get("keywords", "").split(",") if k.strip()]
            patterns = [p.strip() for p in request.form.get("patterns", "").split(",") if p.strip()]
            out_name = f"redacted_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            redact_pdf(primary_file, keywords=keywords, patterns=patterns, output_path=out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "compare":
            if len(saved_paths) < 2:
                return jsonify({"error": "Please upload 2 PDFs to compare."}), 400
            out_name = f"compared_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            compare_pdf(saved_paths[0], saved_paths[1], out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "organize":
            page_order = request.form.get("order", request.form.get("page_order", ""))
            out_name = f"organized_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            organize_pdf(primary_file, order_str=page_order, output_path=out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "ocr":
            lang = request.form.get("language", "eng")
            out_name = f"ocr_searchable_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            ocr_pdf(primary_file, output_path=out_path, lang=lang)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "html-to-pdf":
            out_name = f"html_converted_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            html_to_pdf(primary_file, out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "edit-pdf":
            text = request.form.get("text", "")
            page_num = int(request.form.get("page_num", 1))
            x = float(request.form.get("x", 50))
            y = float(request.form.get("y", 50))
            font_size = float(request.form.get("font_size", 14))
            out_name = f"edited_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            edit_pdf(primary_file, text=text, page_num=page_num, x=x, y=y, font_size=font_size, output_path=out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})

        elif tool_id == "pdf-forms":
            raw_fields = request.form.get("fields", "{}")
            try:
                field_dict = json.loads(raw_fields) if isinstance(raw_fields, str) else raw_fields
            except Exception:
                field_dict = {}
            flatten = request.form.get("flatten", "false").lower() in ("true", "1")
            out_name = f"filled_form_{session_id}.pdf"
            out_path = os.path.join(out_dir, out_name)
            fill_pdf_forms(primary_file, field_data=field_dict, flatten=flatten, output_path=out_path)
            return jsonify({"success": True, "download_url": f"/api/download/{out_name}", "filename": out_name})


        else:
            return jsonify({"error": f"Tool '{tool_id}' handler in progress."}), 400

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# Book & Long Document Translation (500+ / 1000+ Pages)
@app.route('/api/translate/start', methods=['POST'])
def api_translate_start():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    f = request.files['file']
    filename = secure_filename(f.filename) or "book.pdf"
    temp_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{uuid.uuid4()}_{filename}")
    f.save(temp_path)

    source_lang = request.form.get("source_lang", "auto")
    target_lang = request.form.get("target_lang", "en")
    start_page = int(request.form.get("start_page", 1))
    end_page = int(request.form.get("end_page", 0)) or None

    job_id = start_book_translation(
        temp_path,
        source_lang=source_lang,
        target_lang=target_lang,
        output_dir=app.config['OUTPUT_FOLDER'],
        start_page=start_page,
        end_page=end_page
    )

    return jsonify({"success": True, "job_id": job_id})


@app.route('/api/translate/status/<job_id>')
def api_translate_status(job_id):
    status = get_job_status(job_id)
    return jsonify(status)


# Intelligence Endpoints
@app.route('/api/analytics', methods=['POST'])
def api_analytics():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    f = request.files['file']
    filename = secure_filename(f.filename) or "document.pdf"
    temp_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{uuid.uuid4()}_{filename}")
    f.save(temp_path)
    res = pdf_analytics(temp_path)
    return jsonify(res)


@app.route('/api/summarize', methods=['POST'])
def api_summarize():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    f = request.files['file']
    filename = secure_filename(f.filename) or "document.pdf"
    temp_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{uuid.uuid4()}_{filename}")
    f.save(temp_path)
    depth = request.form.get("depth", "executive")
    target_lang = request.form.get("lang", "en")
    res = summarize_pdf(temp_path, depth=depth, lang=target_lang)
    return jsonify(res)


@app.route('/api/qa', methods=['POST'])
def api_qa():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    f = request.files['file']
    question = request.form.get("question", "")
    filename = secure_filename(f.filename) or "document.pdf"
    temp_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{uuid.uuid4()}_{filename}")
    f.save(temp_path)
    res = search_qa_pdf(temp_path, question)
    return jsonify(res)


# Safe Download Endpoint
@app.route('/api/download/<filename>')
def api_download(filename):
    file_path = os.path.join(app.config['OUTPUT_FOLDER'], secure_filename(filename))
    if os.path.exists(file_path):
        return send_file(file_path, as_attachment=True, download_name=filename)
    abort(404)


# ---------------------------------------------------------------------------
# Google AdSense Compliance & SEO Architecture Routes (Rules 1-6)
# ---------------------------------------------------------------------------

@app.route('/about')
@app.route('/privacy')
@app.route('/terms')
@app.route('/disclaimer')
@app.route('/cookies')
@app.route('/contact')
@app.route('/faq')
def legal_pages_route():
    slug = request.path.strip('/')
    page_data = LEGAL_PAGES_DATA.get(slug)
    if not page_data:
        abort(404)
    domain = get_site_domain()
    return render_template(
        'legal.html',
        page=page_data,
        page_slug=slug,
        all_tools=TOOLS_CATALOG,
        canonical_url=f"{domain}/{slug}"
    )


@app.route('/blog')
def blog_index():
    domain = get_site_domain()
    return render_template(
        'blog_index.html',
        articles=BLOG_ARTICLES,
        all_tools=TOOLS_CATALOG,
        canonical_url=f"{domain}/blog"
    )


@app.route('/blog/<slug>')
def blog_post(slug):
    post = BLOG_BY_SLUG.get(slug)
    if not post:
        abort(404)
    domain = get_site_domain()
    other_articles = [a for a in BLOG_ARTICLES if a['slug'] != slug][:3]
    return render_template(
        'blog_post.html',
        post=post,
        other_articles=other_articles,
        all_tools=TOOLS_CATALOG,
        canonical_url=f"{domain}/blog/{slug}"
    )


@app.route('/favicon.ico')
def favicon():
    return send_from_directory(
        os.path.join(app.root_path, 'static', 'img'),
        'favicon.svg',
        mimetype='image/svg+xml'
    )


@app.route('/robots.txt')
def robots_txt():
    domain = get_site_domain()
    content = (
        "User-agent: *\n"
        "Allow: /\n\n"
        "User-agent: Googlebot\n"
        "Allow: /\n\n"
        "User-agent: Mediapartners-Google\n"
        "Allow: /\n\n"
        "User-agent: AdsBot-Google\n"
        "Allow: /\n\n"
        f"Sitemap: {domain}/sitemap.xml\n"
    )
    return Response(content, mimetype='text/plain')


@app.route('/sitemap.xml')
def sitemap_xml():
    domain = get_site_domain()
    now_str = time.strftime('%Y-%m-%d')
    alt_links = [
        ("x-default", f"{domain}/"),
        ("en", f"{domain}/"),
    ]
    for lang in SUPPORTED_UI_LANGS:
        if lang != 'en':
            hreflang = "zh-CN" if lang == "zh-cn" else ("zh-TW" if lang == "zh-tw" else lang)
            alt_links.append((hreflang, f"{domain}/{lang}"))

    urls = [
        {"loc": f"{domain}/", "priority": "1.0", "changefreq": "daily", "lastmod": now_str, "alternates": alt_links},
    ]
    # Add all 24 real localized homepage hubs (server-rendered 200 OK with hreflang & self canonical)
    for lang in SUPPORTED_UI_LANGS:
        if lang != 'en':
            urls.append({
                "loc": f"{domain}/{lang}",
                "priority": "0.9",
                "changefreq": "daily",
                "lastmod": now_str,
                "alternates": alt_links,
            })

    urls.append({"loc": f"{domain}/blog", "priority": "0.8", "changefreq": "daily", "lastmod": now_str})
    for legal_slug in LEGAL_PAGES_DATA.keys():
        urls.append({
            "loc": f"{domain}/{legal_slug}",
            "priority": "0.5",
            "changefreq": "monthly",
            "lastmod": now_str
        })
    for post in BLOG_ARTICLES:
        urls.append({
            "loc": f"{domain}/blog/{post['slug']}",
            "priority": "0.7",
            "changefreq": "weekly",
            "lastmod": post.get("date", now_str)
        })
    for tool in TOOLS_CATALOG:
        urls.append({
            "loc": f"{domain}/tool/{tool['slug']}",
            "priority": "0.9",
            "changefreq": "weekly",
            "lastmod": now_str
        })

    xml_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xhtml="http://www.w3.org/1999/xhtml" xsi:schemaLocation="http://www.sitemaps.org/schemas/sitemap/0.9 http://www.sitemaps.org/schemas/sitemap/0.9/sitemap.xsd">'
    ]
    for u in urls:
        xml_lines.append("  <url>")
        xml_lines.append(f"    <loc>{u['loc']}</loc>")
        xml_lines.append(f"    <lastmod>{u['lastmod']}</lastmod>")
        xml_lines.append(f"    <changefreq>{u['changefreq']}</changefreq>")
        xml_lines.append(f"    <priority>{u['priority']}</priority>")
        for hl, hurl in u.get("alternates", []):
            xml_lines.append(f'    <xhtml:link rel="alternate" hreflang="{hl}" href="{hurl}"/>')
        xml_lines.append("  </url>")
    xml_lines.append('</urlset>')
    return Response("\n".join(xml_lines), mimetype='application/xml')


HELP_PAGE_MAP = {
    "help/about": "/about",
    "help/faq": "/faq",
    "help/privacy": "/privacy",
    "help/terms": "/terms",
    "help/cookies": "/cookies",
    "help/legal": "/disclaimer",
    "help/security": "/privacy",
    "help/documentation": "/blog",
}


# Direct route for language pages, help aliases, and iLovePDF-style tool URLs
@app.route('/<path:tool_path>')
def direct_tool_route(tool_path):
    tool_path = tool_path.strip('/')
    if tool_path == 'favicon.ico':
        return favicon()
    if tool_path.startswith('api/') or tool_path.startswith('static/'):
        abort(404)
    if tool_path == 'robots.txt':
        return robots_txt()
    if tool_path == 'sitemap.xml':
        return sitemap_xml()
    if tool_path in LEGAL_PAGES_DATA:
        return legal_pages_route()
    if tool_path in HELP_PAGE_MAP:
        return redirect(HELP_PAGE_MAP[tool_path], code=301)
    if tool_path == 'blog':
        return blog_index()
    if tool_path.startswith('blog/'):
        return blog_post(tool_path[5:])

    # Language-prefixed routes: /hi, /es, /hi/merge_pdf, /hi/tool/merge-pdf, etc.
    lower_path = tool_path.lower()
    if lower_path in I18N_DATA:
        if lower_path == 'en':
            return redirect('/', code=301)
        return render_localized_home(lower_path)
    if '/' in lower_path:
        first_seg, rest = lower_path.split('/', 1)
        if first_seg in I18N_DATA:
            if rest.startswith('tool/'):
                rest = rest[5:]
            if rest in HELP_PAGE_MAP:
                return redirect(HELP_PAGE_MAP[rest], code=301)
            if rest in LEGAL_PAGES_DATA:
                return redirect(f"/{rest}", code=301)
            tool_path = rest

    clean = tool_path.strip('/').replace('_', '-')
    tool = TOOLS_BY_SLUG.get(tool_path) or TOOLS_BY_SLUG.get(clean) or TOOLS_BY_ID.get(tool_path) or TOOLS_BY_ID.get(clean)
    if not tool:
        alias = SLUG_ALIASES.get(tool_path) or SLUG_ALIASES.get(clean)
        if alias:
            tool = TOOLS_BY_SLUG.get(alias)
    if tool:
        seo_data = get_tool_seo_data(tool)
        return render_template(
            'tool.html',
            tool=tool,
            all_tools=TOOLS_CATALOG,
            languages=SUPPORTED_LANGUAGES,
            seo=seo_data
        )
    abort(404)


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug_mode = os.environ.get('FLASK_DEBUG', 'true').lower() == 'true'
    print(f"Starting All-In-One Free PDF Tools Server on http://127.0.0.1:{port} ...")
    app.run(host='0.0.0.0', port=port, debug=debug_mode)
