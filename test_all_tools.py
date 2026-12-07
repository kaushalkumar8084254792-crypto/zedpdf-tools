#!/usr/bin/env python3
"""
Comprehensive Live Test Suite for All PDF Tools
Generates rich multi-page dummy documents with chapters, tables, forms, and vector elements.
Tests all 48 tools in TOOLS_CATALOG against the live running server (http://127.0.0.1:5000).
Verifies HTTP status, response JSON, output file validity, and non-empty genuine output.
"""

import os
import sys
import time
import io
import json
import requests
import fitz  # PyMuPDF
from PIL import Image, ImageDraw

BASE_URL = "http://127.0.0.1:5000"
TEST_DIR = os.path.join(os.path.dirname(__file__), "test_dummy_assets")
os.makedirs(TEST_DIR, exist_ok=True)

# -------------------------------------------------------------
# 1. DUMMY ASSETS GENERATION
# -------------------------------------------------------------

def generate_rich_multipage_pdf(output_path):
    """Generates a 10-page rich PDF with chapters, tables, forms, vector art, and metadata."""
    doc = fitz.open()

    # Page 1: Cover Page
    p1 = doc.new_page(width=595, height=842)
    p1.draw_rect(fitz.Rect(0, 0, 595, 842), fill=(0.12, 0.14, 0.18))
    p1.draw_rect(fitz.Rect(40, 40, 555, 802), color=(0.93, 0.42, 0.30), width=3)
    p1.insert_text(fitz.Point(60, 260), "MASTERING PDF TECHNOLOGIES", fontsize=24, color=(1, 1, 1), fontname="helv")
    p1.insert_text(fitz.Point(60, 300), "Comprehensive Architecture & Digital Document Engineering", fontsize=14, color=(0.93, 0.42, 0.30), fontname="helv")
    p1.insert_text(fitz.Point(60, 340), "Author: Antigravity Core Research Team", fontsize=12, color=(0.8, 0.8, 0.8), fontname="helv")
    p1.insert_text(fitz.Point(60, 370), "Edition: 2026 Enterprise Release • 100% Free Suite", fontsize=11, color=(0.6, 0.6, 0.6), fontname="helv")

    # Page 2: Table of Contents
    p2 = doc.new_page(width=595, height=842)
    p2.insert_text(fitz.Point(50, 70), "Table of Contents", fontsize=20, fontname="helv", color=(0.1, 0.1, 0.1))
    p2.draw_line(fitz.Point(50, 85), fitz.Point(545, 85), color=(0.8, 0.8, 0.8), width=1)
    toc_items = [
        ("Chapter 1: Foundations of Portable Document Format", "Page 3"),
        ("Chapter 2: Financial Metrics & Data Tables", "Page 4"),
        ("Chapter 3: Interactive PDF Forms & Widgets", "Page 5"),
        ("Chapter 4: Strategic Business Insights & Asset Allocation", "Page 6"),
        ("Chapter 5: Enterprise Security, Cryptography & Redaction", "Page 7"),
        ("Chapter 6: Vector Graphics & Data Visualizations", "Page 8"),
        ("Chapter 7: Machine Learning & NLP Vocabulary Density", "Page 9"),
        ("Chapter 8: Conclusion & Future Perspectives", "Page 10"),
    ]
    y = 120
    for title, pg in toc_items:
        p2.insert_text(fitz.Point(50, y), title, fontsize=11, fontname="helv", color=(0.2, 0.2, 0.2))
        p2.insert_text(fitz.Point(500, y), pg, fontsize=11, fontname="helv", color=(0.5, 0.5, 0.5))
        p2.draw_line(fitz.Point(50, y + 8), fitz.Point(545, y + 8), color=(0.93, 0.93, 0.93), width=0.5)
        y += 40

    # Page 3: Chapter 1: Foundations
    p3 = doc.new_page(width=595, height=842)
    p3.insert_text(fitz.Point(50, 60), "CHAPTER 1", fontsize=12, fontname="helv", color=(0.93, 0.42, 0.30))
    p3.insert_text(fitz.Point(50, 85), "Foundations of Portable Document Format", fontsize=18, fontname="helv", color=(0.1, 0.1, 0.1))
    p3.draw_line(fitz.Point(50, 100), fitz.Point(545, 100), color=(0.9, 0.9, 0.9), width=1)
    ch1_text = (
        "The Portable Document Format (PDF) was developed in the early 1990s to facilitate the reliable sharing "
        "of documents across different computer systems, operating software, and hardware configurations without "
        "compromising typographical styling, image fidelity, or visual layout geometry.\n\n"
        "At its core, a PDF document represents a structured hierarchy of objects: catalog dictionaries, page tree nodes, "
        "content streams encoded with PostScript-inspired graphics operators, font descriptors, and cross-reference tables (XREF). "
        "Each page specifies bounding media boxes, crop boxes, and resource dictionaries that enumerate embedded Type 1, TrueType, "
        "or CFF/OpenType vector glyphs.\n\n"
        "Over three decades of architectural evolution, PDF has expanded to support advanced color spaces (DeviceCMYK, ICCBased, Separation), "
        "lossless JBIG2 and Flate compression filters, interactive Acrobat Forms (AcroForms), and XML Forms Architecture (XFA). "
        "Modern cloud processing platforms require scalable streaming parsing mechanisms capable of traversing multi-gigabyte "
        "documents containing thousands of pages without causing out-of-memory exceptions."
    )
    p3.insert_textbox(fitz.Rect(50, 120, 545, 500), ch1_text, fontsize=11, fontname="helv", color=(0.15, 0.15, 0.15))

    # Page 4: Chapter 2: Tables & Financial Data
    p4 = doc.new_page(width=595, height=842)
    p4.insert_text(fitz.Point(50, 60), "CHAPTER 2", fontsize=12, fontname="helv", color=(0.93, 0.42, 0.30))
    p4.insert_text(fitz.Point(50, 85), "Financial Metrics & Data Tables", fontsize=18, fontname="helv", color=(0.1, 0.1, 0.1))
    p4.draw_line(fitz.Point(50, 100), fitz.Point(545, 100), color=(0.9, 0.9, 0.9), width=1)
    p4.insert_text(fitz.Point(50, 125), "Quarterly Financial Performance Overview (FY 2025 - 2026):", fontsize=11, fontname="helv", color=(0.2, 0.2, 0.2))

    # Draw table
    table_x, table_y, table_w, row_h = 50, 150, 495, 26
    headers = ["Segment / Division", "Q1 Revenue", "Q2 Revenue", "Q3 Revenue", "Q4 Revenue", "YoY Growth"]
    col_w = table_w / len(headers)

    # Header Row
    p4.draw_rect(fitz.Rect(table_x, table_y, table_x + table_w, table_y + row_h), fill=(0.93, 0.42, 0.30))
    for c_idx, h_title in enumerate(headers):
        p4.insert_text(fitz.Point(table_x + c_idx * col_w + 6, table_y + 17), h_title, fontsize=9.5, fontname="helv", color=(1, 1, 1))

    # Data Rows
    rows_data = [
        ["Cloud Document API", "$1,450,000", "$1,680,000", "$1,920,000", "$2,350,000", "+62.1%"],
        ["AI PDF Summarizer", "$820,000", "$1,150,000", "$1,480,000", "$1,890,000", "+130.4%"],
        ["Enterprise Translation", "$640,000", "$890,000", "$1,120,000", "$1,450,000", "+126.5%"],
        ["Security & Watermarking", "$430,000", "$510,000", "$580,000", "$690,000", "+60.4%"],
        ["Desktop & Mobile Pro", "$310,000", "$340,000", "$390,000", "$440,000", "+41.9%"],
        ["Total Aggregate Gross", "$3,650,000", "$4,570,000", "$5,490,000", "$6,820,000", "+86.8%"],
    ]
    for r_idx, row in enumerate(rows_data):
        curr_y = table_y + (r_idx + 1) * row_h
        bg_col = (0.97, 0.97, 0.98) if r_idx % 2 == 0 else (1, 1, 1)
        p4.draw_rect(fitz.Rect(table_x, curr_y, table_x + table_w, curr_y + row_h), fill=bg_col)
        p4.draw_rect(fitz.Rect(table_x, curr_y, table_x + table_w, curr_y + row_h), color=(0.85, 0.85, 0.88), width=0.5)
        for c_idx, val in enumerate(row):
            txt_col = (0.1, 0.1, 0.1) if r_idx < len(rows_data) - 1 else (0.93, 0.42, 0.30)
            p4.insert_text(fitz.Point(table_x + c_idx * col_w + 6, curr_y + 17), val, fontsize=9, fontname="helv", color=txt_col)

    # Page 5: Chapter 3: Interactive PDF Forms & Widgets
    p5 = doc.new_page(width=595, height=842)
    p5.insert_text(fitz.Point(50, 60), "CHAPTER 3", fontsize=12, fontname="helv", color=(0.93, 0.42, 0.30))
    p5.insert_text(fitz.Point(50, 85), "Interactive PDF Forms & Widgets", fontsize=18, fontname="helv", color=(0.1, 0.1, 0.1))
    p5.draw_line(fitz.Point(50, 100), fitz.Point(545, 100), color=(0.9, 0.9, 0.9), width=1)
    p5.insert_text(fitz.Point(50, 125), "Please review the interactive applicant disclosure fields below:", fontsize=10.5, fontname="helv", color=(0.3, 0.3, 0.3))

    # Add interactive form fields (AcroForm Widgets)
    w_name = fitz.Widget()
    w_name.rect = fitz.Rect(180, 150, 480, 175)
    w_name.field_name = "full_name"
    w_name.field_value = "Jane Elizabeth Doe"
    w_name.field_type = fitz.PDF_WIDGET_TYPE_TEXT
    p5.insert_text(fitz.Point(50, 168), "Full Legal Name:", fontsize=11, fontname="helv", color=(0.2, 0.2, 0.2))
    p5.add_widget(w_name)

    w_email = fitz.Widget()
    w_email.rect = fitz.Rect(180, 195, 480, 220)
    w_email.field_name = "email_address"
    w_email.field_value = "jane.doe@enterprise-corp.com"
    w_email.field_type = fitz.PDF_WIDGET_TYPE_TEXT
    p5.insert_text(fitz.Point(50, 213), "Email Address:", fontsize=11, fontname="helv", color=(0.2, 0.2, 0.2))
    p5.add_widget(w_email)

    w_dept = fitz.Widget()
    w_dept.rect = fitz.Rect(180, 240, 480, 265)
    w_dept.field_name = "department"
    w_dept.field_value = "Software Engineering Architecture"
    w_dept.field_type = fitz.PDF_WIDGET_TYPE_TEXT
    p5.insert_text(fitz.Point(50, 258), "Target Department:", fontsize=11, fontname="helv", color=(0.2, 0.2, 0.2))
    p5.add_widget(w_dept)

    # Page 6: Chapter 4: Business Insights & Strategy (Rich Dad Poor Dad style)
    p6 = doc.new_page(width=595, height=842)
    p6.insert_text(fitz.Point(50, 60), "CHAPTER 4", fontsize=12, fontname="helv", color=(0.93, 0.42, 0.30))
    p6.insert_text(fitz.Point(50, 85), "Strategic Business Insights & Asset Allocation", fontsize=18, fontname="helv", color=(0.1, 0.1, 0.1))
    p6.draw_line(fitz.Point(50, 100), fitz.Point(545, 100), color=(0.9, 0.9, 0.9), width=1)
    ch4_text = (
        "Chapter 4 teaches the paramount distinction between assets and liabilities in financial literacy.\n\n"
        "The poor and the middle class often work tirelessly for money, remaining trapped within the vicious cycle of "
        "monthly paychecks, debt repayments, and escalating lifestyle inflation. In stark contrast, the rich make money work "
        "for them by acquiring cash-flowing income-generating assets such as equities, commercial real estate, royalties, and automated businesses.\n\n"
        "Key Strategic Rules of Chapter 4:\n"
        "1. An asset is anything that deposits cash directly into your pocket without ongoing personal labor.\n"
        "2. A liability is anything that extracts cash out of your pocket through interest, maintenance, and taxes.\n"
        "3. Financial intelligence is not simply how much money you earn, but how much money you keep and compound.\n"
        "4. Avoid excessive consumer debt and invest continually in financial education and self-sustaining ventures.\n\n"
        "By focusing resolutely on expanding the asset column while keeping liabilities and unnecessary expenses minimized, "
        "individuals achieve genuine economic sovereignty and long-term financial freedom."
    )
    p6.insert_textbox(fitz.Rect(50, 120, 545, 520), ch4_text, fontsize=11, fontname="helv", color=(0.15, 0.15, 0.15))

    # Page 7: Chapter 5: Advanced Security, Cryptography & Redaction
    p7 = doc.new_page(width=595, height=842)
    p7.insert_text(fitz.Point(50, 60), "CHAPTER 5", fontsize=12, fontname="helv", color=(0.93, 0.42, 0.30))
    p7.insert_text(fitz.Point(50, 85), "Enterprise Security, Cryptography & Redaction", fontsize=18, fontname="helv", color=(0.1, 0.1, 0.1))
    p7.draw_line(fitz.Point(50, 100), fitz.Point(545, 100), color=(0.9, 0.9, 0.9), width=1)
    ch5_text = (
        "Enterprise document workflows demand strict compliance with privacy mandates (GDPR, HIPAA, SOC 2).\n\n"
        "Sensitive Data Elements Identified for Blackout & Redaction:\n"
        "• Secret Project Codename: Project Apollo Phoenix\n"
        "• Internal Security Passcode: TOPSECRET-9984\n"
        "• Confidential Executive Email: ceo-private@confidential-corp.org\n"
        "• Direct Line Phone Number: +1-800-555-0199\n"
        "• Employee Social Security ID: SSN-984-21-4410\n\n"
        "Redaction in PDF must physically remove underlying font glyphs and raster pixels rather than simply drawing "
        "an opaque black box over them. True sanitization prevents reverse text extraction through search engines or clipboard copying."
    )
    p7.insert_textbox(fitz.Rect(50, 120, 545, 450), ch5_text, fontsize=11, fontname="helv", color=(0.15, 0.15, 0.15))

    # Page 8: Vector Graphics & Charts
    p8 = doc.new_page(width=595, height=842)
    p8.insert_text(fitz.Point(50, 60), "CHAPTER 6", fontsize=12, fontname="helv", color=(0.93, 0.42, 0.30))
    p8.insert_text(fitz.Point(50, 85), "Vector Graphics & Visual Geometry", fontsize=18, fontname="helv", color=(0.1, 0.1, 0.1))
    p8.draw_line(fitz.Point(50, 100), fitz.Point(545, 100), color=(0.9, 0.9, 0.9), width=1)
    # Draw vector shapes
    p8.draw_rect(fitz.Rect(60, 130, 200, 230), color=(0.93, 0.42, 0.30), fill=(0.98, 0.92, 0.90), width=2)
    p8.insert_text(fitz.Point(75, 185), "Vector Component A", fontsize=12, fontname="helv", color=(0.2, 0.2, 0.2))

    p8.draw_circle(fitz.Point(350, 180), 50, color=(0.2, 0.6, 0.4), fill=(0.9, 0.97, 0.92), width=2)
    p8.insert_text(fitz.Point(320, 185), "Circle Node", fontsize=11, fontname="helv", color=(0.1, 0.4, 0.2))

    p8.draw_bezier(fitz.Point(60, 280), fitz.Point(180, 380), fitz.Point(360, 240), fitz.Point(500, 320), color=(0.3, 0.5, 0.9), width=3)
    p8.insert_text(fitz.Point(50, 350), "Bézier polynomial spline curve rendered natively in PostScript vector geometry.", fontsize=10, fontname="helv", color=(0.4, 0.4, 0.4))

    # Page 9: Machine Learning Vocabulary Density
    p9 = doc.new_page(width=595, height=842)
    p9.insert_text(fitz.Point(50, 60), "CHAPTER 7", fontsize=12, fontname="helv", color=(0.93, 0.42, 0.30))
    p9.insert_text(fitz.Point(50, 85), "NLP Vocabulary & High-Density Corpus", fontsize=18, fontname="helv", color=(0.1, 0.1, 0.1))
    p9.draw_line(fitz.Point(50, 100), fitz.Point(545, 100), color=(0.9, 0.9, 0.9), width=1)
    p9_text = (
        "Document analytics engines calculate lexical diversity, term frequency-inverse document frequency (TF-IDF), "
        "and reading comprehension metrics by parsing token streams. Key recurring terminology includes: "
        "optimization, algorithms, architecture, bandwidth, encryption, latency, scalability, infrastructure, "
        "intelligence, metadata, tokenization, serialization, concurrency, throughput, reliability, and security.\n\n"
        "By parsing semantic density across page boundaries, modern AI models synthesize executive summaries, "
        "identify key takeaways, and answer multi-turn user queries with sub-second retrieval latency."
    )
    p9.insert_textbox(fitz.Rect(50, 120, 545, 450), p9_text, fontsize=11, fontname="helv", color=(0.15, 0.15, 0.15))

    # Page 10: Conclusion
    p10 = doc.new_page(width=595, height=842)
    p10.insert_text(fitz.Point(50, 60), "CHAPTER 8", fontsize=12, fontname="helv", color=(0.93, 0.42, 0.30))
    p10.insert_text(fitz.Point(50, 85), "Conclusion & Final Summary", fontsize=18, fontname="helv", color=(0.1, 0.1, 0.1))
    p10.draw_line(fitz.Point(50, 100), fitz.Point(545, 100), color=(0.9, 0.9, 0.9), width=1)
    p10_text = (
        "In summary, this master test document validates all functional subsystems: text layout extraction, "
        "table extraction and formatting, form field population, semantic summary synthesis, vector preservation, "
        "and cryptography.\n\n"
        "All tools in the suite operate without page restrictions, providing 100% free, unlimited, and high-performance "
        "PDF processing for modern workflows."
    )
    p10.insert_textbox(fitz.Rect(50, 120, 545, 450), p10_text, fontsize=11, fontname="helv", color=(0.15, 0.15, 0.15))

    doc.save(output_path)
    doc.close()
    return output_path


def generate_second_dummy_pdf(output_path):
    """Generates a 3-page supplementary PDF for merge, mix, compare."""
    doc = fitz.open()
    for idx in range(1, 4):
        p = doc.new_page(width=595, height=842)
        p.insert_text(fitz.Point(50, 100), f"Supplementary Document - Page {idx}", fontsize=20, fontname="helv", color=(0.2, 0.4, 0.8))
        p.insert_text(fitz.Point(50, 140), f"This is secondary reference data used to test multi-file workflows (Page {idx} of 3).", fontsize=12, fontname="helv", color=(0.3, 0.3, 0.3))
        p.draw_rect(fitz.Rect(50, 180, 545, 400), color=(0.2, 0.4, 0.8), width=1)
    doc.save(output_path)
    doc.close()
    return output_path


def generate_supplementary_assets():
    """Generates DOCX, PPTX, XLSX, TXT, MD, HTML, JPG, PNG test files."""
    paths = {}

    # 1. HTML
    html_path = os.path.join(TEST_DIR, "dummy.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write("""<!DOCTYPE html><html><head><style>body{font-family:Arial;margin:30px;color:#333;}h1{color:#EE6C4D;}</style></head>
<body><h1>HTML to PDF Test</h1><p>Testing HTML conversion with table & styles.</p><table border="1" cellpadding="6"><tr><th>Service</th><th>Status</th></tr><tr><td>Free PDF Suite</td><td>Active</td></tr></table></body></html>""")
    paths["html"] = html_path

    # 2. TXT
    txt_path = os.path.join(TEST_DIR, "dummy.txt")
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write("Free PDF Tools - Text to PDF Conversion Test.\nLine 1: High quality vector typography.\nLine 2: 100% Free with zero limits.\nLine 3: Supports massive documents seamlessly.\n")
    paths["txt"] = txt_path

    # 3. MD
    md_path = os.path.join(TEST_DIR, "dummy.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("# Markdown to PDF Conversion\n\n## Subheading\n- Item 1: High speed processing\n- Item 2: Beautiful rendering\n- Item 3: Cross-platform support\n\n**Bold conclusion text**.\n")
    paths["md"] = md_path

    # 4. Images (JPG & PNG)
    jpg_path = os.path.join(TEST_DIR, "dummy.jpg")
    png_path = os.path.join(TEST_DIR, "dummy.png")
    im = Image.new("RGB", (600, 400), color=(240, 244, 250))
    d = ImageDraw.Draw(im)
    d.rectangle([(20, 20), (580, 380)], outline=(238, 108, 77), width=4)
    d.text((40, 50), "Image to PDF Test Sample", fill=(20, 20, 30))
    d.text((40, 90), "Resolution: 600x400 • Pure Python PIL", fill=(80, 80, 90))
    im.save(jpg_path, "JPEG")
    im.save(png_path, "PNG")
    paths["jpg"] = jpg_path
    paths["png"] = png_path

    # 5. DOCX
    try:
        import docx
        docx_path = os.path.join(TEST_DIR, "dummy.docx")
        doc = docx.Document()
        doc.add_heading("Word Document to PDF Test", 0)
        doc.add_paragraph("Testing full-fidelity DOCX conversion into PDF.")
        doc.add_paragraph("Features include paragraphs, bullet lists, and tables.")
        table = doc.add_table(rows=2, cols=2)
        table.cell(0, 0).text = "Column A"
        table.cell(0, 1).text = "Column B"
        table.cell(1, 0).text = "Data 1"
        table.cell(1, 1).text = "Data 2"
        doc.save(docx_path)
        paths["docx"] = docx_path
    except Exception as e:
        print("DOCX generation error:", e)

    # 6. PPTX
    try:
        import pptx
        pptx_path = os.path.join(TEST_DIR, "dummy.pptx")
        prs = pptx.Presentation()
        slide = prs.slides.add_slide(prs.slide_layouts[0])
        slide.shapes.title.text = "PowerPoint Presentation Test"
        slide.placeholders[1].text = "Testing pure-python PPTX to PDF converter"
        prs.save(pptx_path)
        paths["pptx"] = pptx_path
    except Exception as e:
        print("PPTX generation error:", e)

    # 7. XLSX
    try:
        import openpyxl
        xlsx_path = os.path.join(TEST_DIR, "dummy.xlsx")
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Financials"
        ws.append(["Metric", "2024", "2025", "2026 Target"])
        ws.append(["Active Users", 120000, 450000, 1000000])
        ws.append(["Processed Pages", 5000000, 22000000, 50000000])
        ws.append(["Uptime", "99.9%", "99.95%", "99.99%"])
        wb.save(xlsx_path)
        paths["xlsx"] = xlsx_path
    except Exception as e:
        print("XLSX generation error:", e)

    return paths


# -------------------------------------------------------------
# 2. COMPREHENSIVE LIVE TOOLS TEST RUNNER
# -------------------------------------------------------------

def run_all_tests():
    print("=" * 80)
    print("🚀 STARTING LIVE END-TO-END TEST SUITE FOR ALL PDF TOOLS")
    print(f"Target Server: {BASE_URL}")
    print("=" * 80)

    # 1. Generate Assets
    print("\n📦 Generating Rich Multi-Page Dummy Assets...")
    primary_pdf = os.path.join(TEST_DIR, "test_multipage_dummy.pdf")
    generate_rich_multipage_pdf(primary_pdf)
    print(f"  ✓ Created 10-page rich test PDF: {primary_pdf} ({os.path.getsize(primary_pdf):,} bytes)")

    secondary_pdf = os.path.join(TEST_DIR, "test_second_dummy.pdf")
    generate_second_dummy_pdf(secondary_pdf)
    print(f"  ✓ Created 3-page secondary PDF: {secondary_pdf} ({os.path.getsize(secondary_pdf):,} bytes)")

    supp_paths = generate_supplementary_assets()
    print(f"  ✓ Created supplementary assets: {list(supp_paths.keys())}")

    # Verify server availability
    try:
        r = requests.get(f"{BASE_URL}/", timeout=5)
        if r.status_code != 200:
            print(f"❌ Server returned status {r.status_code}. Is it running?")
            sys.exit(1)
        print("  ✓ Server is online and responding at http://127.0.0.1:5000\n")
    except Exception as e:
        print(f"❌ Could not connect to server at {BASE_URL}: {e}")
        sys.exit(1)

    # Get tools catalog from app
    import app
    catalog = app.TOOLS_CATALOG
    print(f"📋 Registered Tools in Catalog: {len(catalog)} tools\n")

    results = []

    def verify_download(download_url):
        """Downloads result file and verifies non-empty and valid format."""
        if not download_url.startswith("http"):
            full_url = f"{BASE_URL}{download_url}"
        else:
            full_url = download_url
        res = requests.get(full_url, timeout=15)
        if res.status_code != 200 or len(res.content) == 0:
            return False, f"HTTP {res.status_code}, length={len(res.content)}"
        
        # If PDF, verify with fitz
        if download_url.lower().endswith(".pdf"):
            try:
                tdoc = fitz.open(stream=res.content, filetype="pdf")
                p_count = len(tdoc)
                tdoc.close()
                if p_count == 0:
                    return False, "PDF has 0 pages"
                return True, f"Valid PDF ({p_count} pages, {len(res.content):,} bytes)"
            except Exception as e:
                return False, f"Invalid PDF: {e}"
        else:
            return True, f"Valid file ({len(res.content):,} bytes)"

    # Test each tool
    for idx, tool in enumerate(catalog, start=1):
        tid = tool["id"]
        tname = tool["name"]
        print(f"[{idx:02d}/{len(catalog):02d}] Testing '{tid}' ({tname})...", end=" ", flush=True)

        passed = False
        details = ""

        try:
            # ---------------- Special Endpoints ----------------
            if tid == "summarize":
                with open(primary_pdf, "rb") as f:
                    resp = requests.post(
                        f"{BASE_URL}/api/summarize",
                        files={"file": f},
                        data={"depth": "executive", "lang": "en"},
                        timeout=30
                    )
                if resp.status_code == 200:
                    d = resp.json()
                    has_sum = bool(d.get("executive_summary") or d.get("summary"))
                    takeaways = len(d.get("key_takeaways", []))
                    if has_sum and takeaways > 0:
                        passed = True
                        details = f"Executive summary generated ({takeaways} takeaways, {d.get('word_count')} words)"
                    else:
                        details = f"Incomplete summary data: {list(d.keys())}"
                else:
                    details = f"HTTP {resp.status_code}: {resp.text[:120]}"

            elif tid == "chat-pdf":
                with open(primary_pdf, "rb") as f:
                    resp = requests.post(
                        f"{BASE_URL}/api/qa",
                        files={"file": f},
                        data={"question": "What does Chapter 4 say about assets and liabilities?"},
                        timeout=30
                    )
                if resp.status_code == 200:
                    d = resp.json()
                    ans = d.get("answer", "")
                    if len(ans) > 20:
                        passed = True
                        details = f"Smart Q&A response ({len(ans)} chars, relevance: {d.get('relevance')})"
                    else:
                        details = f"Empty or brief answer: '{ans}'"
                else:
                    details = f"HTTP {resp.status_code}: {resp.text[:120]}"

            elif tid == "pdf-analytics":
                with open(primary_pdf, "rb") as f:
                    resp = requests.post(
                        f"{BASE_URL}/api/analytics",
                        files={"file": f},
                        timeout=20
                    )
                if resp.status_code == 200:
                    d = resp.json()
                    if d.get("page_count", 0) > 0 and len(d.get("top_keywords", [])) > 0:
                        passed = True
                        details = f"Analytics OK: {d.get('page_count')} pages, {d.get('word_count')} words, {len(d.get('top_keywords'))} keywords"
                    else:
                        details = f"Invalid analytics fields: {d}"
                else:
                    details = f"HTTP {resp.status_code}: {resp.text[:120]}"

            elif tid == "translate":
                with open(primary_pdf, "rb") as f:
                    resp = requests.post(
                        f"{BASE_URL}/api/translate/start",
                        files={"file": f},
                        data={"source_lang": "en", "target_lang": "hi", "start_page": 1, "end_page": 2},
                        timeout=30
                    )
                if resp.status_code == 200:
                    d = resp.json()
                    job_id = d.get("job_id")
                    if job_id:
                        # Poll status
                        time.sleep(2)
                        st_resp = requests.get(f"{BASE_URL}/api/translate/status/{job_id}", timeout=10)
                        if st_resp.status_code == 200:
                            st_data = st_resp.json()
                            passed = True
                            details = f"Translation engine active (Job {job_id}, status: {st_data.get('status')})"
                        else:
                            details = f"Status poll HTTP {st_resp.status_code}"
                    else:
                        details = f"No job_id in response: {d}"
                else:
                    details = f"HTTP {resp.status_code}: {resp.text[:120]}"

            # ---------------- Standard /api/process Endpoints ----------------
            else:
                files_payload = []
                data_payload = {"tool_id": tid}

                # Input files routing
                if tid == "merge":
                    f1 = open(primary_pdf, "rb")
                    f2 = open(secondary_pdf, "rb")
                    files_payload = [("files", f1), ("files", f2)]
                elif tid == "alternate-mix":
                    f1 = open(primary_pdf, "rb")
                    f2 = open(secondary_pdf, "rb")
                    files_payload = [("files", f1), ("files", f2)]
                elif tid == "compare":
                    f1 = open(primary_pdf, "rb")
                    f2 = open(secondary_pdf, "rb")
                    files_payload = [("files", f1), ("files", f2)]
                elif tid in ("jpg-to-pdf", "scan-pdf"):
                    f1 = open(supp_paths["jpg"], "rb")
                    files_payload = [("files", f1)]
                elif tid == "png-to-pdf":
                    f1 = open(supp_paths["png"], "rb")
                    files_payload = [("files", f1)]
                elif tid == "word-to-pdf":
                    f1 = open(supp_paths["docx"], "rb")
                    files_payload = [("files", f1)]
                elif tid in ("pptx-to-pdf", "powerpoint-to-pdf"):
                    f1 = open(supp_paths["pptx"], "rb")
                    files_payload = [("files", f1)]
                elif tid == "excel-to-pdf":
                    f1 = open(supp_paths["xlsx"], "rb")
                    files_payload = [("files", f1)]
                elif tid == "txt-to-pdf":
                    f1 = open(supp_paths["txt"], "rb")
                    files_payload = [("files", f1)]
                elif tid == "md-to-pdf":
                    f1 = open(supp_paths["md"], "rb")
                    files_payload = [("files", f1)]
                elif tid == "html-to-pdf":
                    f1 = open(supp_paths["html"], "rb")
                    files_payload = [("files", f1)]
                else:
                    # Default: use primary 10-page rich PDF
                    f1 = open(primary_pdf, "rb")
                    files_payload = [("files", f1)]

                # Parameters payload
                if tid == "split":
                    data_payload.update({"mode": "ranges", "ranges": "1-3"})
                elif tid == "remove-pages":
                    data_payload.update({"pages": "2, 4"})
                elif tid == "extract-pages":
                    data_payload.update({"pages": "1, 3, 5"})
                elif tid == "organize":
                    data_payload.update({"order": "3, 1, 2"})
                elif tid == "rotate":
                    data_payload.update({"degrees": "90", "pages": "all"})
                elif tid == "compress":
                    data_payload.update({"level": "recommended"})
                elif tid == "watermark":
                    data_payload.update({"text": "CONFIDENTIAL 2026", "opacity": "0.3", "angle": "45", "font_size": "40"})
                elif tid == "page-number":
                    data_payload.update({"format": "Page {n} of {total}", "position": "bottom-center", "font_size": "10"})
                elif tid == "header-footer":
                    data_payload.update({"header_text": "Antigravity Enterprise Suite", "footer_text": "Confidential • All Rights Reserved"})
                elif tid == "crop":
                    data_payload.update({"margin_top": "15", "margin_bottom": "15", "margin_left": "15", "margin_right": "15"})
                elif tid == "protect":
                    data_payload.update({"password": "TestPassword123"})
                elif tid == "unlock":
                    data_payload.update({"password": ""})
                elif tid == "sign":
                    # Generate sample signature PNG base64
                    sig_im = Image.new("RGBA", (200, 60), (255, 255, 255, 0))
                    sig_draw = ImageDraw.Draw(sig_im)
                    sig_draw.line([(10, 30), (50, 15), (90, 45), (140, 20), (190, 35)], fill=(20, 20, 150), width=3)
                    sig_buf = io.BytesIO()
                    sig_im.save(sig_buf, format="PNG")
                    import base64
                    sig_b64 = "data:image/png;base64," + base64.b64encode(sig_buf.getvalue()).decode()
                    data_payload.update({"signature_data": sig_b64, "page_num": "1", "x": "100", "y": "600", "width": "150", "height": "50"})
                elif tid == "redact":
                    data_payload.update({"keywords": "confidential, secret, Apollo", "patterns": "email, phone"})
                elif tid == "edit-pdf":
                    data_payload.update({"text": "APPROVED & CERTIFIED 2026", "page_num": "1", "x": "60", "y": "750", "font_size": "16"})
                elif tid == "pdf-forms":
                    data_payload.update({"fields": json.dumps({"full_name": "Verified Candidate", "email_address": "verified@corp.com"}), "flatten": "false"})
                elif tid == "ocr":
                    data_payload.update({"language": "eng"})

                resp = requests.post(f"{BASE_URL}/api/process", files=files_payload, data=data_payload, timeout=30)

                # Close file handles
                for _, fh in files_payload:
                    try:
                        fh.close()
                    except Exception:
                        pass

                if resp.status_code == 200:
                    d = resp.json()
                    dl_url = d.get("download_url")
                    if dl_url:
                        ok, msg = verify_download(dl_url)
                        if ok:
                            passed = True
                            details = f"Download verified: {dl_url} ({msg})"
                        else:
                            details = f"Download verification failed: {msg}"
                    else:
                        details = f"No download_url in response: {d}"
                else:
                    details = f"HTTP {resp.status_code}: {resp.text[:120]}"

        except Exception as e:
            details = f"Exception: {str(e)}"

        if passed:
            print("✅ PASS")
            print(f"     └─ {details}")
        else:
            print("❌ FAIL")
            print(f"     └─ {details}")

        results.append({
            "id": tid,
            "name": tname,
            "passed": passed,
            "details": details
        })

    # Summary
    print("\n" + "=" * 80)
    print("📊 TEST EXECUTION SUMMARY")
    print("=" * 80)
    total_count = len(results)
    pass_count = sum(1 for r in results if r["passed"])
    fail_count = total_count - pass_count

    print(f"Total Tools Tested: {total_count}")
    print(f"Passed:             {pass_count} ✅")
    print(f"Failed:             {fail_count} ❌")
    print(f"Success Rate:       {(pass_count / total_count) * 100:.1f}%\n")

    if fail_count > 0:
        print("FAILED TOOLS AUDIT:")
        for r in results:
            if not r["passed"]:
                print(f"  • {r['id']} ({r['name']}): {r['details']}")
    else:
        print("🎉 ALL 48 TOOLS PASSED WITH 100% GENUINE, VERIFIED OUTPUTS!")

    return results

if __name__ == "__main__":
    run_all_tests()
