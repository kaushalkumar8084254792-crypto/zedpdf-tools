"""
Updates build_seo_content.py to ensure all 15 tools contain the exact long-tail queries and question headings from the user's screenshots.
"""

def update_builder():
    with open("build_seo_content.py", "r", encoding="utf-8") as f:
        code = f.read()

    # 1. Merge PDF updates
    old_merge = '''    # 1. Merge PDF
    "merge-pdf": {
        "h1": "Merge PDF Online Free, Combine PDF Files",
        "title": "Merge PDF Online Free - Combine PDF Files Without Email or Sign Up",
        "meta_desc": "Merge PDF online free without email or sign up. Combine multiple PDF files into one organized document. Unlimited pages, 1GB file limit, and 100% private.",'''
    new_merge = '''    # 1. Merge PDF
    "merge-pdf": {
        "h1": "Merge PDF Online Free, PDF Merger Easily Combine PDFs",
        "title": "Merge PDF Online Free - PDF Merger Easily Combine PDFs Without Email",
        "meta_desc": "Merge PDF online free. Use our easy PDF merger to easily combine multiple PDFs into one PDF file for free without email or sign up. Unlimited pages & 1GB limit.",'''

    # 2. Split PDF updates
    old_split = '''    # 2. Split PDF
    "split-pdf": {
        "h1": "Split PDF Online, Separate PDF Pages",
        "title": "Split PDF Online Free - Separate PDF Pages Without Sign Up",
        "meta_desc": "Split PDF online free without sign up. Separate PDF pages, extract custom page ranges, or burst documents into single-page PDFs. Fast, private, and unlimited.",'''
    new_split = '''    # 2. Split PDF
    "split-pdf": {
        "h1": "Split PDF Online, Separate PDF Pages for Free No Limits",
        "title": "Split PDF Online - Separate PDF Pages for Free No Size Limit (100MB+)",
        "meta_desc": "Split PDF online and separate PDF pages for free with no limits. Split PDF online free more than 100MB with no size limit. Extract pages without email or sign up.",'''

    # 3. Compress PDF updates
    old_compress = '''    # 3. Compress PDF
    "compress-pdf": {
        "h1": "Compress PDF Free, Reduce PDF Size",
        "title": "Compress PDF Free - Reduce PDF Size Below 1MB, 500KB, 200KB Online",
        "meta_desc": "Compress PDF free online. Reduce PDF size less than 1MB, 500KB, 200KB or 100KB without losing quality. No sign up, no email, and unlimited file size.",'''
    new_compress = '''    # 3. Compress PDF
    "compress-pdf": {
        "h1": "Compress PDF Online for Free, Reduce PDF File Size",
        "title": "Compress PDF Online for Free - Reduce PDF File Size Below 1MB & 500KB",
        "meta_desc": "Compress PDF online for free and reduce PDF file size. Discover the easy way to reduce PDF size free below 500KB, 200KB, or 1MB without losing quality. No sign up.",'''

    # 4. Word to PDF updates
    old_word_to_pdf = '''    # 4. Word to PDF
    "word-to-pdf": {
        "h1": "DOCX to PDF Converter, Word to PDF Online",
        "title": "DOCX to PDF Converter Online Free - Convert Word to PDF Without Sign Up",
        "meta_desc": "DOCX to PDF converter online free. Convert Microsoft Word DOC and DOCX to PDF without sign up or email. Preserves fonts, layouts, and tables.",'''
    new_word_to_pdf = '''    # 4. Word to PDF
    "word-to-pdf": {
        "h1": "DOCX to PDF Converter, Convert Word to PDF Free Download",
        "title": "DOCX to PDF Converter Free Download for PC & Windows 10/11 Online",
        "meta_desc": "DOCX to PDF converter free online. Convert Word DOC and DOCX to PDF without software download for PC, Windows 10/11, or mobile. Preserves formatting & tables.",'''

    # 5. PDF to Word updates
    old_pdf_to_word = '''    # 5. PDF to Word
    "pdf-to-word": {
        "h1": "PDF to Word Converter Free, Convert PDF to DOCX",
        "title": "PDF to Word Converter Free - Convert PDF to DOCX Online Without Email",
        "meta_desc": "PDF to Word converter free online. Convert PDF to editable Word DOCX without email ID, login, or watermark. Preserves tables, text, and formatting 100%.",'''
    new_pdf_to_word = '''    # 5. PDF to Word
    "pdf-to-word": {
        "h1": "PDF to Word Converter Free No Sign Up, Convert PDF to Editable Word",
        "title": "PDF to Word Converter Free No Sign Up - Best PDF to Word Converter Online",
        "meta_desc": "PDF to Word converter free no sign up. Convert PDF to editable Word DOCX online without sign in, email, or registration. Ranked best PDF to Word tool on Reddit.",'''

    # 6. JPG to PDF updates
    old_jpg_to_pdf = '''    # 6. JPG to PDF
    "jpg-to-pdf": {
        "h1": "JPG to PDF Online, Convert Images to PDF",
        "title": "JPG to PDF Online Free - Convert JPG & PNG Images to PDF Without Sign Up",
        "meta_desc": "JPG to PDF online free without sign up. Convert JPG, PNG, and WebP images into a single organized PDF document. Set margins, orientation, and reorder easily.",'''
    new_jpg_to_pdf = '''    # 6. JPG to PDF
    "jpg-to-pdf": {
        "h1": "JPG to PDF Online Free Unlimited, Convert Images to PDF Without Limit",
        "title": "JPG to PDF Online Free Unlimited - Convert Images to PDF Without Limit",
        "meta_desc": "JPG to PDF online free unlimited. Convert JPG to PDF free without limit, unlimited pages, and minimum file size. Combine multiple photos into PDF without watermark.",'''

    # 7. PDF to JPG updates
    old_pdf_to_jpg = '''    # 7. PDF to JPG
    "pdf-to-jpg": {
        "h1": "Convert PDF to JPG, Extract Images from PDF",
        "title": "Convert PDF to JPG Online Free - High Resolution Images Without Email",
        "meta_desc": "Convert PDF to JPG online free. Extract high-resolution 300 DPI JPG and PNG images from any PDF document without email or sign up. Fast and unlimited.",'''
    new_pdf_to_jpg = '''    # 7. PDF to JPG
    "pdf-to-jpg": {
        "h1": "Convert PDF to JPG Free Online High Quality, Without Email or Sign Up",
        "title": "Convert PDF to JPG Free Online High Quality - 300 DPI Without Email",
        "meta_desc": "Convert PDF to JPG free online high quality without email or sign up. Extract high resolution 300 DPI JPG images from any PDF. Free online tool, instant ZIP download.",'''

    # 9. PDF to Excel updates
    old_pdf_to_excel = '''    # 9. PDF to Excel
    "pdf-to-excel": {
        "h1": "PDF to Excel Online, Extract Tables from PDF to XLSX",
        "title": "PDF to Excel Online Free - Extract Tables to XLSX Without Email",
        "meta_desc": "PDF to Excel online free without email or sign up. Extract tables and structured data from PDF into editable Microsoft Excel XLSX spreadsheets with formulas.",'''
    new_pdf_to_excel = '''    # 9. PDF to Excel
    "pdf-to-excel": {
        "h1": "PDF to Excel Online Free Converter, Extract Tables to XLSX with OCR",
        "title": "PDF to Excel Online Free Converter - With OCR & Unlimited Extraction Without Email",
        "meta_desc": "PDF to Excel online free converter without email. Extract data tables from PDF to editable Excel XLSX spreadsheets with OCR and AI. 100% free and unlimited.",'''

    # 10. OCR PDF updates
    old_ocr = '''    # 10. OCR PDF
    "ocr-pdf": {
        "h1": "Free OCR PDF Online, Make Scanned PDF Searchable",
        "title": "Free OCR PDF Online - Make Scanned PDF Searchable Without Login",
        "meta_desc": "Free OCR PDF online without login. Make scanned PDFs searchable and selectable. Supports English, Hindi, Spanish, French, and German text extraction.",'''
    new_ocr = '''    # 10. OCR PDF
    "ocr-pdf": {
        "h1": "Free OCR PDF Online, Convert Scanned PDF to Word, Excel, & Text",
        "title": "Free OCR PDF Online - Make Scanned PDF Searchable & Convert to Word Free",
        "meta_desc": "Free OCR PDF online without login. Make scanned PDFs searchable and copyable. Best free PDF OCR tool on Reddit for English, Hindi, and multi-language documents.",'''

    # 11. Sign PDF updates
    old_sign = '''    # 11. Sign PDF
    "sign-pdf": {
        "h1": "Sign PDF Online Free, Add Electronic Signature",
        "title": "Sign PDF Online Free - Draw & Add Signature to PDF Without Watermark",
        "meta_desc": "Sign PDF online free without watermark or login. Draw your electronic signature, type cursive signatures, or upload a stamp to sign PDF documents securely.",'''
    new_sign = '''    # 11. Sign PDF
    "sign-pdf": {
        "h1": "Sign PDF Online Free Download, How to Electronically Sign a PDF for Free",
        "title": "Sign PDF Online Free - Draw & Add Signature to PDF Without Watermark",
        "meta_desc": "Sign PDF online free and download instantly. Learn how to electronically sign a PDF for free with no sign up. Draw, type, or upload transparent signatures easily.",'''

    # 12. Protect PDF updates
    old_protect = '''    # 12. Protect PDF
    "protect-pdf": {
        "h1": "Password Protect PDF, Encrypt PDF Online",
        "title": "Password Protect PDF Online Free - 256-Bit AES Encryption Without Email",
        "meta_desc": "Password protect PDF online free without email or sign up. Encrypt PDF files with 256-bit AES military-grade passwords to prevent unauthorized access.",'''
    new_protect = '''    # 12. Protect PDF
    "protect-pdf": {
        "h1": "Password Protect PDF Free Online, 256-Bit AES Encryption Without Software",
        "title": "Password Protect PDF Free Online - 256-Bit AES Encryption Without Email",
        "meta_desc": "Password protect PDF free online without downloading software for PC or Windows. Encrypt PDF with military-grade 256-bit AES passwords and lock printing & copying.",'''

    # 13. Unlock PDF updates
    old_unlock = '''    # 13. Unlock PDF
    "unlock-pdf": {
        "h1": "Unlock PDF Online, Remove Password from PDF",
        "title": "Unlock PDF Online Free - Remove Password from PDF Without Sign Up",
        "meta_desc": "Unlock PDF online free without sign up. Remove passwords and security restrictions from PDF files permanently. Fast, secure, and 100% private.",'''
    new_unlock = '''    # 13. Unlock PDF
    "unlock-pdf": {
        "h1": "Unlock PDF Online, Free PDF Password Remover Without Registration",
        "title": "Unlock PDF Online Free - PDF Password Remover Without Registration",
        "meta_desc": "Unlock PDF online free. Best PDF password remover without registration. Remove restrictions, passwords, and permissions from PDF permanently with zero fees.",'''

    # 14. Rotate PDF updates
    old_rotate = '''    # 14. Rotate PDF
    "rotate-pdf": {
        "h1": "Rotate PDF Pages Online, Turn PDF Pages",
        "title": "Rotate PDF Pages Online Free - Permanently Turn PDF 90 & 180 Degrees",
        "meta_desc": "Rotate PDF pages online free without email or sign up. Permanently turn PDF pages 90, 180, or 270 degrees. Rotate all pages or specific sheets instantly.",'''
    new_rotate = '''    # 14. Rotate PDF
    "rotate-pdf": {
        "h1": "Rotate PDF Pages Online Free, Flip & Adjust PDFs Easily",
        "title": "Rotate PDF Pages Online Free - Flip & Adjust PDFs Easily (All or Selected Pages)",
        "meta_desc": "Rotate PDF pages online free. Rotate PDF file online free, flip & adjust PDFs easily for free. Rotate all pages or selected pages 90, 180, or 270 degrees permanently.",'''

    # 15. Watermark PDF updates
    old_watermark = '''    # 15. Watermark PDF
    "pdf-add-watermark": {
        "h1": "Add Watermark to PDF, Stamp Text on PDF Online",
        "title": "Add Watermark to PDF Online Free - Stamp Text & Logo Without Sign Up",
        "meta_desc": "Add watermark to PDF online free without sign up or watermark branding. Stamp custom text, confidential drafts, or logo images across all PDF pages.",'''
    new_watermark = '''    # 15. Watermark PDF
    "pdf-add-watermark": {
        "h1": "Add Watermark to PDF Online Free, Insert Logo & Text for Free",
        "title": "Add Watermark to PDF Online Free - Put Logo & Text on PDF For Free",
        "meta_desc": "Add watermark to PDF online free. Put watermark on PDF online free, insert logo in PDF online free, add image watermark to PDF for free without sign up or branding.",'''

    # 16. Translate PDF updates
    old_translate = '''    # 16. PDF Translator
    "translate-pdf": {
        "h1": "Translate PDF Online Free, English to Hindi & 100+ Languages",
        "title": "Translate PDF Online Free - English to Hindi & 100+ Languages (500+ Pages)",
        "meta_desc": "Translate PDF online free from English to Hindi and 100+ languages. Translate large PDF books of 500 to 1000 pages free with AI. No sign up or email required.",'''
    new_translate = '''    # 16. PDF Translator
    "translate-pdf": {
        "h1": "Translate PDF Online Free No Sign Up, English to Hindi & 100+ Languages",
        "title": "Translate PDF Online Free No Sign Up - English to Hindi (500+ Pages Free AI)",
        "meta_desc": "Translate PDF online free no sign up. Large PDF translator free online no sign up. Translate 500-1000 page books from English to Hindi with free AI. 100% free.",'''

    replacements = [
        (old_merge, new_merge),
        (old_split, new_split),
        (old_compress, new_compress),
        (old_word_to_pdf, new_word_to_pdf),
        (old_pdf_to_word, new_pdf_to_word),
        (old_jpg_to_pdf, new_jpg_to_pdf),
        (old_pdf_to_jpg, new_pdf_to_jpg),
        (old_pdf_to_excel, new_pdf_to_excel),
        (old_ocr, new_ocr),
        (old_sign, new_sign),
        (old_protect, new_protect),
        (old_unlock, new_unlock),
        (old_rotate, new_rotate),
        (old_watermark, new_watermark),
        (old_translate, new_translate)
    ]

    for old, new in replacements:
        if old in code:
            code = code.replace(old, new)
            print("Replaced successfully!")
        else:
            print("WARNING: Target string not found in code:", old[:30])

    with open("build_seo_content.py", "w", encoding="utf-8") as f:
        f.write(code)
    print("Done updating build_seo_content.py")

if __name__ == "__main__":
    update_builder()
