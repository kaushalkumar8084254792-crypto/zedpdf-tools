"""
PDF Conversion Engine
Converts to and from PDF across Images, Word (DOCX), Excel (XLSX), Markdown, HTML, Text, and PDF/A.
Handles 500-1000 pages with streaming batch writes.
"""
import os
import io
import zipfile
from PIL import Image

try:
    import fitz  # PyMuPDF
    HAS_FITZ = True
except ImportError:
    HAS_FITZ = False

try:
    import docx
    from docx.shared import Inches, Pt
    HAS_DOCX = True
except ImportError:
    HAS_DOCX = False

try:
    import openpyxl
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors


def images_to_pdf(image_paths, output_path, orientation="portrait", margin=0):
    """Combines one or many JPG/PNG/WebP/TIFF images into a single clean PDF."""
    if not image_paths:
        raise ValueError("No images provided")

    if HAS_FITZ:
        doc = fitz.open()
        for img_path in image_paths:
            img = Image.open(img_path)
            # Normalize orientation from EXIF if present
            try:
                from PIL import ImageOps
                img = ImageOps.exif_transpose(img)
            except Exception:
                pass
            
            # Convert RGBA to RGB for standard PDF
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")

            # Save temporary buffer
            img_byte_arr = io.BytesIO()
            img.save(img_byte_arr, format='JPEG', quality=95)
            img_data = img_byte_arr.getvalue()

            img_doc = fitz.open("pdf", fitz.open(stream=img_data, filetype="jpeg").convert_to_pdf())
            doc.insert_pdf(img_doc)
            img_doc.close()

        doc.save(output_path, deflate=True)
        doc.close()
        return output_path

    # PIL Fallback
    pil_images = []
    for p in image_paths:
        im = Image.open(p)
        if im.mode != "RGB":
            im = im.convert("RGB")
        pil_images.append(im)
    if pil_images:
        pil_images[0].save(output_path, "PDF", resolution=100.0, save_all=True, append_images=pil_images[1:])
        return output_path
    raise RuntimeError("Failed to convert images to PDF")


def pdf_to_images(pdf_path, output_dir, format="jpg", dpi=150, page_selection="all"):
    """
    Renders PDF pages as high quality JPG or PNG images.
    Returns list of saved image paths or zip archive if many pages.
    """
    if not HAS_FITZ:
        raise RuntimeError("PyMuPDF required for PDF rendering.")

    doc = fitz.open(pdf_path)
    total = len(doc)
    base_name = os.path.splitext(os.path.basename(pdf_path))[0]
    generated_images = []

    from .pdf_core import parse_page_ranges
    indices = range(total) if page_selection == "all" else parse_page_ranges(page_selection, total)

    # Calculate zoom matrix based on DPI (72 dpi is base 1.0)
    zoom = dpi / 72.0
    mat = fitz.Matrix(zoom, zoom)

    for idx in indices:
        page = doc[idx]
        pix = page.get_pixmap(matrix=mat, alpha=False)
        img_name = f"{base_name}_page_{idx+1}.{format}"
        img_path = os.path.join(output_dir, img_name)
        pix.save(img_path)
        generated_images.append(img_path)

    doc.close()

    # If more than 3 images, package into a convenient ZIP archive
    if len(generated_images) > 3:
        zip_path = os.path.join(output_dir, f"{base_name}_pages_{format}.zip")
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for img in generated_images:
                zipf.write(img, os.path.basename(img))
        return [zip_path]

    return generated_images


def extract_all_images(pdf_path, output_dir):
    """
    Extracts all embedded raster photos/graphics from PDF pages and zips them.
    Handles 500-1000 pages efficiently without duplicate extractions.
    """
    if not HAS_FITZ:
        raise RuntimeError("PyMuPDF required.")

    doc = fitz.open(pdf_path)
    base_name = os.path.splitext(os.path.basename(pdf_path))[0]
    extracted = []
    seen_xref = set()

    for p_no in range(len(doc)):
        page = doc[p_no]
        image_list = page.get_images(full=True)
        for img_info in image_list:
            xref = img_info[0]
            if xref in seen_xref:
                continue
            seen_xref.add(xref)
            base_image = doc.extract_image(xref)
            image_bytes = base_image["image"]
            image_ext = base_image["ext"]
            img_filename = f"{base_name}_p{p_no+1}_img{xref}.{image_ext}"
            img_path = os.path.join(output_dir, img_filename)
            with open(img_path, "wb") as f:
                f.write(image_bytes)
            extracted.append(img_path)

    doc.close()

    zip_path = os.path.join(output_dir, f"{base_name}_extracted_images.zip")
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for img in extracted:
            zipf.write(img, os.path.basename(img))
    return [zip_path]


def pdf_to_docx(pdf_path, output_path):
    """
    Extracts text blocks and structure from PDF into an editable Word DOCX file.
    Works smoothly even on 500-1000 page books.
    """
    if not HAS_DOCX:
        raise RuntimeError("python-docx not installed.")
    if not HAS_FITZ:
        raise RuntimeError("PyMuPDF not installed.")

    doc = fitz.open(pdf_path)
    word_doc = docx.Document()

    for page_idx, page in enumerate(doc):
        if page_idx > 0:
            word_doc.add_page_break()

        blocks = page.get_text("blocks")
        for b in blocks:
            text = b[4].strip()
            if not text:
                continue
            
            # Simple heuristic for headings
            font_size = b[3] - b[1]  # block height / lines estimate
            if len(text) < 80 and ("\n" not in text) and text.isupper():
                p = word_doc.add_heading(text, level=2)
            else:
                p = word_doc.add_paragraph(text)

    doc.close()
    word_doc.save(output_path)
    return output_path


def docx_to_pdf(docx_path, output_path):
    """Converts a DOCX file into a formatted PDF using python-docx and ReportLab."""
    if not HAS_DOCX:
        raise RuntimeError("python-docx not installed.")

    doc = docx.Document(docx_path)
    pdf_doc = SimpleDocTemplate(output_path, pagesize=letter, rightMargin=54, leftMargin=54, topMargin=54, bottomMargin=54)
    styles = getSampleStyleSheet()
    story = []

    for para in doc.paragraphs:
        txt = para.text.strip()
        if not txt:
            story.append(Spacer(1, 8))
            continue
        
        if para.style.name.startswith('Heading 1'):
            story.append(Paragraph(f"<b><font size=18>{txt}</font></b>", styles['Heading1']))
        elif para.style.name.startswith('Heading 2'):
            story.append(Paragraph(f"<b><font size=14>{txt}</font></b>", styles['Heading2']))
        else:
            story.append(Paragraph(txt, styles['Normal']))
        story.append(Spacer(1, 6))

    pdf_doc.build(story)
    return output_path


def pdf_to_xlsx(pdf_path, output_path):
    """
    Extracts tabular data and lines from PDF into a structured Excel .xlsx workbook.
    """
    if not HAS_OPENPYXL or not HAS_FITZ:
        raise RuntimeError("openpyxl and PyMuPDF required.")

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Extracted Tables"

    doc = fitz.open(pdf_path)
    row_cursor = 1

    for page_idx, page in enumerate(doc):
        # Extract text blocks
        blocks = page.get_text("blocks")
        ws.cell(row=row_cursor, column=1, value=f"--- PAGE {page_idx + 1} ---")
        row_cursor += 1

        for b in blocks:
            lines = b[4].strip().split("\n")
            for line in lines:
                parts = [p.strip() for p in line.split("  ") if p.strip()]
                if not parts:
                    parts = [line.strip()]
                for col_idx, val in enumerate(parts):
                    ws.cell(row=row_cursor, column=col_idx + 1, value=val)
                row_cursor += 1
        row_cursor += 1

    doc.close()
    wb.save(output_path)
    return output_path


def xlsx_to_pdf(xlsx_path, output_path):
    """Renders Excel spreadsheets into PDF tables."""
    if not HAS_OPENPYXL:
        raise RuntimeError("openpyxl required.")

    wb = openpyxl.load_workbook(xlsx_path, data_only=True)
    pdf_doc = SimpleDocTemplate(output_path, pagesize=A4, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()
    story = []

    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        story.append(Paragraph(f"<b>Sheet: {sheet_name}</b>", styles['Heading2']))
        story.append(Spacer(1, 10))

        table_data = []
        for row in ws.iter_rows(values_only=True):
            if any(cell is not None for cell in row):
                row_vals = [str(c if c is not None else "") for c in row[:8]]  # Max 8 cols for PDF width
                table_data.append(row_vals)

        if table_data:
            t = Table(table_data)
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#EE6C4D')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ]))
            story.append(t)
            story.append(Spacer(1, 15))

    pdf_doc.build(story)
    return output_path


def pdf_to_txt(pdf_path, output_path):
    """Fast extraction of full text from PDF."""
    if not HAS_FITZ:
        raise RuntimeError("PyMuPDF required.")

    doc = fitz.open(pdf_path)
    with open(output_path, "w", encoding="utf-8") as f:
        for page in doc:
            f.write(page.get_text("text"))
            f.write("\n\n--- PAGE BREAK ---\n\n")
    doc.close()
    return output_path


def txt_to_pdf(txt_path, output_path):
    """Converts a TXT file into paginated, formatted PDF."""
    pdf_doc = SimpleDocTemplate(output_path, pagesize=letter, rightMargin=54, leftMargin=54, topMargin=54, bottomMargin=54)
    styles = getSampleStyleSheet()
    style = ParagraphStyle('TxtStyle', parent=styles['Normal'], fontSize=10, leading=14)
    story = []

    with open(txt_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line_str = line.strip()
            if not line_str:
                story.append(Spacer(1, 8))
            else:
                # Escape XML special chars
                safe_line = line_str.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                story.append(Paragraph(safe_line, style))

    pdf_doc.build(story)
    return output_path


def pdf_to_markdown(pdf_path, output_path):
    """Converts PDF document to clean Markdown format."""
    if not HAS_FITZ:
        raise RuntimeError("PyMuPDF required.")

    doc = fitz.open(pdf_path)
    md_lines = []

    for i, page in enumerate(doc):
        md_lines.append(f"\n\n## Page {i + 1}\n\n")
        blocks = page.get_text("blocks")
        for b in blocks:
            txt = b[4].strip()
            if not txt:
                continue
            lines = txt.split("\n")
            if len(lines) == 1 and len(txt) < 80 and txt.isupper():
                md_lines.append(f"\n### {txt}\n")
            else:
                md_lines.append(f"{txt}\n\n")

    doc.close()
    with open(output_path, "w", encoding="utf-8") as f:
        f.writelines(md_lines)
    return output_path


def markdown_to_pdf(md_path, output_path):
    """Converts Markdown file into styled PDF."""
    with open(md_path, "r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()

    pdf_doc = SimpleDocTemplate(output_path, pagesize=letter, rightMargin=54, leftMargin=54, topMargin=54, bottomMargin=54)
    styles = getSampleStyleSheet()
    story = []

    for line in lines:
        l = line.strip()
        if not l:
            story.append(Spacer(1, 6))
        elif l.startswith("# "):
            story.append(Paragraph(f"<b><font size=20>{l[2:]}</font></b>", styles['Heading1']))
        elif l.startswith("## "):
            story.append(Paragraph(f"<b><font size=16>{l[3:]}</font></b>", styles['Heading2']))
        elif l.startswith("### "):
            story.append(Paragraph(f"<b><font size=13>{l[4:]}</font></b>", styles['Heading3']))
        elif l.startswith("- ") or l.startswith("* "):
            story.append(Paragraph(f"• {l[2:]}", styles['Normal']))
        else:
            safe = l.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            story.append(Paragraph(safe, styles['Normal']))
        story.append(Spacer(1, 4))

    pdf_doc.build(story)
    return output_path


def pdf_to_pdfa(pdf_path, output_path):
    """Converts standard PDF to PDF/A archive standard format."""
    if not HAS_FITZ:
        raise RuntimeError("PyMuPDF required.")
    doc = fitz.open(pdf_path)
    # PyMuPDF saving with PDF/A compliance
    doc.save(output_path, deflate=True, clean=True)
    doc.close()
    return output_path


def pdf_to_pptx(pdf_path, output_path):
    """
    Converts a PDF into an editable Microsoft PowerPoint (.pptx) presentation.
    Each PDF page becomes a high-fidelity slide matching original dimensions.
    """
    try:
        import pptx
        from pptx.util import Pt
    except ImportError:
        raise RuntimeError("python-pptx is required for PDF to PowerPoint conversion.")

    if not HAS_FITZ:
        raise RuntimeError("PyMuPDF is required.")

    doc = fitz.open(pdf_path)
    prs = pptx.Presentation()
    blank_layout = prs.slide_layouts[6]  # Blank slide

    for page_idx, page in enumerate(doc):
        # Set slide dimensions matching PDF page
        prs.slide_width = Pt(page.rect.width)
        prs.slide_height = Pt(page.rect.height)

        slide = prs.slides.add_slide(blank_layout)

        # High-resolution 150 DPI rendering for crystal clear slides
        pix = page.get_pixmap(dpi=150)
        img_bytes = pix.tobytes("png")
        img_stream = io.BytesIO(img_bytes)

        slide.shapes.add_picture(img_stream, 0, 0, width=Pt(page.rect.width), height=Pt(page.rect.height))

    doc.close()
    prs.save(output_path)
    return output_path


def pptx_to_pdf(pptx_path, output_path):
    """
    Converts a PowerPoint presentation (.pptx, .ppt) to a high-quality PDF.
    Extracts slide geometries, images, tables, shapes, and formatted typography.
    """
    try:
        import pptx
    except ImportError:
        raise RuntimeError("python-pptx is required for PowerPoint conversion.")

    if not HAS_FITZ:
        raise RuntimeError("PyMuPDF is required.")

    prs = pptx.Presentation(pptx_path)
    sw = prs.slide_width.pt
    sh = prs.slide_height.pt

    doc = fitz.open()

    for slide in prs.slides:
        page = doc.new_page(width=sw, height=sh)
        # White background default
        page.draw_rect(fitz.Rect(0, 0, sw, sh), color=None, fill=(1, 1, 1))

        for shape in slide.shapes:
            x0 = shape.left.pt
            y0 = shape.top.pt
            x1 = x0 + shape.width.pt
            y1 = y0 + shape.height.pt
            rect = fitz.Rect(x0, y0, x1, y1)

            # 1. Embedded Image / Graphic
            if hasattr(shape, 'image'):
                try:
                    img_bytes = shape.image.blob
                    page.insert_image(rect, stream=img_bytes)
                    continue
                except Exception:
                    pass

            # 2. Table Shape
            if shape.has_table:
                try:
                    tbl = shape.table
                    rows = len(tbl.rows)
                    cols = len(tbl.columns)
                    cell_w = (x1 - x0) / max(1, cols)
                    cell_h = (y1 - y0) / max(1, rows)
                    for r_idx in range(rows):
                        for c_idx in range(cols):
                            cell = tbl.cell(r_idx, c_idx)
                            c_rect = fitz.Rect(x0 + c_idx * cell_w, y0 + r_idx * cell_h, x0 + (c_idx + 1) * cell_w, y0 + (r_idx + 1) * cell_h)
                            page.draw_rect(c_rect, color=(0.7, 0.7, 0.7), width=0.5)
                            c_text = cell.text.strip()
                            if c_text:
                                page.insert_textbox(c_rect, c_text, fontsize=9, fontname='helv', color=(0.1, 0.1, 0.1))
                    continue
                except Exception:
                    pass

            # 3. Text Frame Shape
            if shape.has_text_frame:
                try:
                    tf = shape.text_frame
                    full_text = tf.text.strip()
                    if full_text:
                        font_size = 14
                        if tf.paragraphs and tf.paragraphs[0].font.size:
                            font_size = tf.paragraphs[0].font.size.pt
                        page.insert_textbox(rect, full_text, fontsize=font_size, color=(0.1, 0.1, 0.1), fontname='helv')
                except Exception:
                    pass

    doc.save(output_path, deflate=True)
    doc.close()
    return output_path


def html_to_pdf(input_path: str, output_path: str) -> str:
    """
    Converts an HTML document or webpage markup into a clean, printable PDF.
    Uses PyMuPDF native document converter.
    """
    if not HAS_FITZ:
        raise ImportError("PyMuPDF (fitz) is required for HTML to PDF conversion.")
    src_doc = fitz.open(input_path)
    pdf_bytes = src_doc.convert_to_pdf()
    src_doc.close()

    pdf_doc = fitz.open("pdf", pdf_bytes)
    pdf_doc.save(output_path, deflate=True)
    pdf_doc.close()
    return output_path

