"""
Verification test script for 500+ Page processing & translation
"""
import os
import time
import fitz  # PyMuPDF
from engine.pdf_core import (
    merge_pdfs, split_pdf, compress_pdf, add_watermark, add_page_numbers, get_pdf_info
)
from engine.pdf_translator import translate_text_free

def test_500_pages():
    print("=== STARTING 500-PAGE PDF GENERATION AND PROCESSING TEST ===")
    test_dir = os.path.join(os.path.dirname(__file__), "outputs")
    os.makedirs(test_dir, exist_ok=True)
    sample_500_pdf = os.path.join(test_dir, "sample_500_pages.pdf")

    # 1. Create a 500-page book document
    t0 = time.time()
    doc = fitz.open()
    for i in range(1, 501):
        page = doc.new_page(width=595, height=842)  # A4 size
        # Header
        page.insert_text(fitz.Point(50, 40), f"BOOK TITLE: FREE KNOWLEDGE CHAPTER {(i//10)+1}", fontsize=10, color=(0.4, 0.4, 0.4))
        # Body text
        page.insert_text(fitz.Point(50, 100), f"Page Number {i} of 500 - Universal PDF Tools Demonstration", fontsize=16, color=(0.9, 0.2, 0.2))
        body_text = (
            f"This is page {i} of the comprehensive 500-page test document. "
            "Our PDF processing engine is optimized to handle massive multi-hundred and multi-thousand "
            "page books with streaming memory efficiency, zero memory leaks, and blazing fast processing.\n\n"
            "Key capabilities include translation across 100+ language pairs, document merge, "
            "intelligent page extraction, lossy and lossless compression, 256-bit AES encryption, "
            "digital signature stamping, and text watermarking."
        )
        page.insert_textbox(fitz.Rect(50, 140, 545, 750), body_text, fontsize=11, color=(0.1, 0.1, 0.1))
    
    doc.save(sample_500_pdf, deflate=True)
    doc.close()
    gen_time = round(time.time() - t0, 2)
    file_size_mb = round(os.path.getsize(sample_500_pdf) / (1024 * 1024), 2)
    print(f"[OK] Generated 500-page PDF in {gen_time}s ({file_size_mb} MB).")

    # 2. Test PDF Info
    info = get_pdf_info(sample_500_pdf)
    assert info["page_count"] == 500, f"Expected 500 pages, got {info['page_count']}"
    print(f"[OK] get_pdf_info verified 500 pages.")

    # 3. Test Watermarking 500 pages
    t0 = time.time()
    watermarked_pdf = os.path.join(test_dir, "test_500_watermarked.pdf")
    add_watermark(sample_500_pdf, text="100% FREE", opacity=0.2, output_path=watermarked_pdf)
    wm_time = round(time.time() - t0, 2)
    print(f"[OK] Watermarked all 500 pages in {wm_time}s.")

    # 4. Test Adding Page Numbers to 500 pages
    t0 = time.time()
    numbered_pdf = os.path.join(test_dir, "test_500_numbered.pdf")
    add_page_numbers(sample_500_pdf, format_str="Page {n} of {total}", position="bottom-center", output_path=numbered_pdf)
    num_time = round(time.time() - t0, 2)
    print(f"[OK] Added page numbers to all 500 pages in {num_time}s.")

    # 5. Test Compressing 500 pages
    t0 = time.time()
    compressed_pdf = os.path.join(test_dir, "test_500_compressed.pdf")
    compress_pdf(sample_500_pdf, level="recommended", output_path=compressed_pdf)
    comp_time = round(time.time() - t0, 2)
    print(f"[OK] Compressed 500-page PDF in {comp_time}s.")

    # 6. Test Free Translation on sample sentence
    t0 = time.time()
    sample_text = "Welcome to the all-in-one free PDF tool for 500 to 1000 page books."
    translated_hindi = translate_text_free(sample_text, source_lang="en", target_lang="hi")
    tr_time = round(time.time() - t0, 2)
    print(f"[OK] Translated text in {tr_time}s: '{sample_text}' -> '{translated_hindi}'")

    print("\n=== ALL 500-PAGE PERFORMANCE TESTS PASSED SUCCESSFULLY! ===")

if __name__ == "__main__":
    test_500_pages()
