"""
End-to-End Test Suite for All-In-One Free PDF Web Platform
Verifies Flask endpoints, 500-page processing, and Book Translation.
"""
import io
import time
from app import app

client = app.test_client()

def run_tests():
    print(">>> 1. Testing Web Pages...")
    r = client.get('/')
    assert r.status_code == 200, f"Expected 200, got {r.status_code}"
    print("  [PASS] Homepage (/) returned 200 OK.")

    r_tool = client.get('/tool/translate-pdf')
    assert r_tool.status_code == 200
    print("  [PASS] Dedicated Tool Page (/tool/translate-pdf) returned 200 OK.")

    r_merge = client.get('/tool/merge-pdf')
    assert r_merge.status_code == 200
    print("  [PASS] Dedicated Tool Page (/tool/merge-pdf) returned 200 OK.")

    print("\n>>> 2. Testing 500-Page Document Inspection (/api/info)...")
    sample_pdf_path = "outputs/sample_500_pages.pdf"
    with open(sample_pdf_path, "rb") as f:
        pdf_bytes = f.read()

    r_info = client.post('/api/info', data={'file': (io.BytesIO(pdf_bytes), 'book_500_pages.pdf')})
    assert r_info.status_code == 200
    info_data = r_info.json
    assert info_data['page_count'] == 500
    print(f"  [PASS] Document Info verified 500 pages ({info_data['file_size']} bytes).")

    print("\n>>> 3. Testing 500-Page Watermarking (/api/process)...")
    t0 = time.time()
    r_wm = client.post('/api/process', data={
        'tool_id': 'watermark',
        'files': (io.BytesIO(pdf_bytes), 'book.pdf'),
        'text': 'CONFIDENTIAL TEST',
        'opacity': '0.3',
        'angle': '45',
        'font_size': '40'
    })
    assert r_wm.status_code == 200, f"Failed: {r_wm.data}"
    print(f"  [PASS] Watermarked 500 pages in {round(time.time() - t0, 2)}s. Result: {r_wm.json['filename']}")

    print("\n>>> 4. Testing 500-Page Compression (/api/process)...")
    t0 = time.time()
    r_comp = client.post('/api/process', data={
        'tool_id': 'compress',
        'files': (io.BytesIO(pdf_bytes), 'book.pdf'),
        'level': 'recommended'
    })
    assert r_comp.status_code == 200
    print(f"  [PASS] Compressed 500 pages in {round(time.time() - t0, 2)}s. Result: {r_comp.json['filename']}")

    print("\n>>> 5. Testing PDF Intelligence & Analytics (/api/analytics)...")
    t0 = time.time()
    r_ana = client.post('/api/analytics', data={'file': (io.BytesIO(pdf_bytes), 'book.pdf')})
    assert r_ana.status_code == 200
    ana_data = r_ana.json
    print(f"  [PASS] Analytics: {ana_data['page_count']} pages, {ana_data['word_count']} words, reading time: {ana_data['reading_time_minutes']} mins.")

    print("\n>>> 6. Testing AI Summarizer (/api/summarize)...")
    r_sum = client.post('/api/summarize', data={'file': (io.BytesIO(pdf_bytes), 'book.pdf')})
    assert r_sum.status_code == 200
    print(f"  [PASS] Summarizer extracted: '{r_sum.json['summary'][:120]}...'")

    print("\n>>> 7. Testing Asynchronous Book Translation (/api/translate/start)...")
    r_trans = client.post('/api/translate/start', data={
        'file': (io.BytesIO(pdf_bytes), 'book.pdf'),
        'source_lang': 'en',
        'target_lang': 'hi',
        'start_page': '1',
        'end_page': '2'
    })
    assert r_trans.status_code == 200
    job_id = r_trans.json['job_id']
    print(f"  [PASS] Translation job started with Job ID: {job_id}")

    # Poll for completion of the 2 test pages
    completed = False
    for _ in range(15):
        time.sleep(1)
        r_status = client.get(f'/api/translate/status/{job_id}')
        status_data = r_status.json
        print(f"    Translation progress: {status_data['percent']}% ({status_data['status']})")
        if status_data['status'] == 'completed':
            completed = True
            print(f"  [PASS] Translation finished! Download URL: {status_data['download_url']}")
            break

    assert completed, "Translation job did not finish in time"

    print("\n=======================================================")
    print("🎉 ALL END-TO-END VERIFICATION CHECKS PASSED PERFECTLY!")
    print("=======================================================")

if __name__ == "__main__":
    run_tests()
