"""
PDF Security, Legal & Integrity Engine
Handles Protect (Encryption), Unlock (Decryption), Sign PDF, Redaction, and Compare PDF.
"""
import os
import io
import re
import base64
from PIL import Image

try:
    import fitz  # PyMuPDF
    HAS_FITZ = True
except ImportError:
    HAS_FITZ = False

try:
    import pypdf
    from pypdf import PdfReader, PdfWriter
    HAS_PYPDF = True
except ImportError:
    HAS_PYPDF = False


def protect_pdf(input_path, user_password, owner_password=None, output_path=None):
    """Encrypts a PDF using AES-256 / AES-128 with user and optional owner password."""
    if not owner_password:
        owner_password = user_password + "_owner"

    if HAS_FITZ:
        doc = fitz.open(input_path)
        perm = fitz.PDF_PERM_ACCESSIBILITY | fitz.PDF_PERM_PRINT
        doc.save(
            output_path,
            encryption=fitz.PDF_ENCRYPT_AES_256,
            owner_pw=owner_password,
            user_pw=user_password,
            permissions=perm,
            deflate=True
        )
        doc.close()
        return output_path

    if HAS_PYPDF:
        reader = PdfReader(input_path)
        writer = PdfWriter()
        for page in reader.pages:
            writer.add_page(page)
        try:
            writer.encrypt(user_password=user_password, owner_password=owner_password, algorithm="AES-256")
        except Exception:
            writer.encrypt(user_password=user_password, owner_password=owner_password, algorithm="RC4-128")
        with open(output_path, "wb") as f:
            writer.write(f)
        return output_path

    raise RuntimeError("No PDF encryption engine available.")


def unlock_pdf(input_path, password="", output_path=None):
    """Decrypts and removes passwords from protected PDF."""
    if HAS_PYPDF:
        reader = PdfReader(input_path)
        if reader.is_encrypted:
            res = reader.decrypt(password)
            if res == 0:
                # Try empty string or fail
                raise ValueError("Incorrect password provided for encrypted PDF.")
        writer = PdfWriter()
        for page in reader.pages:
            writer.add_page(page)
        with open(output_path, "wb") as f:
            writer.write(f)
        return output_path

    if HAS_FITZ:
        doc = fitz.open(input_path)
        if doc.is_encrypted:
            if not doc.authenticate(password):
                doc.close()
                raise ValueError("Incorrect password for PDF decryption.")
        doc.save(output_path, deflate=True)
        doc.close()
        return output_path

    raise RuntimeError("No PDF engine available.")


def sign_pdf(input_path, signature_img_data, page_num=1, x=100, y=500, width=150, height=60, output_path=None):
    """
    Stamps an electronic or drawn signature on the specified page of the PDF.
    signature_img_data can be a base64 Data URL (from canvas) or a file path.
    """
    if not HAS_FITZ:
        raise RuntimeError("PyMuPDF required for signing.")

    # Parse base64 data url if provided
    img_bytes = None
    if signature_img_data.startswith("data:image"):
        header, b64_str = signature_img_data.split(",", 1)
        img_bytes = base64.b64decode(b64_str)
    elif os.path.exists(signature_img_data):
        with open(signature_img_data, "rb") as f:
            img_bytes = f.read()
    else:
        # Raw base64 string
        img_bytes = base64.b64decode(signature_img_data)

    doc = fitz.open(input_path)
    target_idx = max(0, min(page_num - 1, len(doc) - 1))
    page = doc[target_idx]

    rect = fitz.Rect(x, y, x + width, y + height)
    page.insert_image(rect, stream=img_bytes)

    doc.save(output_path, deflate=True)
    doc.close()
    return output_path


def redact_pdf(input_path, keywords=None, patterns=None, output_path=None):
    """
    Permanently black-outs sensitive data (PII, emails, credit cards, phones, custom keywords).
    Leaves zero recoverable underlying text streams.
    """
    if not HAS_FITZ:
        raise RuntimeError("PyMuPDF required for redaction.")

    doc = fitz.open(input_path)

    # Standard PII regex patterns if requested
    regex_list = []
    if patterns:
        if "email" in patterns:
            regex_list.append(re.compile(r'[\w\.-]+@[\w\.-]+\.\w+'))
        if "phone" in patterns:
            regex_list.append(re.compile(r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'))
        if "ssn" in patterns:
            regex_list.append(re.compile(r'\b\d{3}-\d{2}-\d{4}\b'))
        if "card" in patterns:
            regex_list.append(re.compile(r'\b\d{4}[ -]?\d{4}[ -]?\d{4}[ -]?\d{4}\b'))

    for page in doc:
        # Search keywords
        if keywords:
            for kw in keywords:
                if kw and kw.strip():
                    rects = page.search_for(kw.strip())
                    for r in rects:
                        page.add_redact_annot(r, fill=(0, 0, 0))

        # Search regex patterns
        if regex_list:
            text = page.get_text("text")
            for reg in regex_list:
                for match in reg.finditer(text):
                    m_str = match.group()
                    rects = page.search_for(m_str)
                    for r in rects:
                        page.add_redact_annot(r, fill=(0, 0, 0))

        page.apply_redactions()

    doc.save(output_path, deflate=True)
    doc.close()
    return output_path


def compare_pdf(pdf1_path, pdf2_path, output_path):
    """
    Compares two PDF versions and generates a side-by-side or difference-annotated PDF.
    """
    if not HAS_FITZ:
        raise RuntimeError("PyMuPDF required for comparison.")

    doc1 = fitz.open(pdf1_path)
    doc2 = fitz.open(pdf2_path)
    out_doc = fitz.open()

    max_pages = max(len(doc1), len(doc2))

    for i in range(max_pages):
        t1 = doc1[i].get_text("text") if i < len(doc1) else "(Page missing in Document 1)"
        t2 = doc2[i].get_text("text") if i < len(doc2) else "(Page missing in Document 2)"

        # Create combined double-width page (A3 landscape or double letter)
        new_page = out_doc.new_page(width=1200, height=842)
        
        # Header banner
        new_page.draw_rect(fitz.Rect(0, 0, 1200, 40), color=None, fill=(0.93, 0.93, 0.95))
        new_page.insert_text(fitz.Point(30, 26), f"PAGE {i+1} COMPARISON: Original Document (Left) vs Modified Document (Right)", fontsize=13, color=(0.2, 0.2, 0.2))

        # Left Column Box (Original)
        new_page.draw_rect(fitz.Rect(20, 50, 590, 820), color=(0.8, 0.8, 0.8), width=1)
        new_page.insert_textbox(fitz.Rect(30, 60, 580, 810), t1, fontsize=8, color=(0.15, 0.15, 0.15))

        # Right Column Box (Modified)
        new_page.draw_rect(fitz.Rect(610, 50, 1180, 820), color=(0.8, 0.8, 0.8), width=1)
        new_page.insert_textbox(fitz.Rect(620, 60, 1170, 810), t2, fontsize=8, color=(0.15, 0.15, 0.15))

    doc1.close()
    doc2.close()
    out_doc.save(output_path, deflate=True)
    out_doc.close()
    return output_path
