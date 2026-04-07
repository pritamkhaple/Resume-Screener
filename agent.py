import os
import io
import time
import base64
import json
import hashlib
import re

import gspread
import fitz  # PyMuPDF for high-speed text extraction
from litellm import completion
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
from datetime import datetime
# For professional formatting engine
from gspread_formatting import *

# ==========================================
#  CHANGE ONLY THIS SECTION TO SWITCH AI
# ==========================================

# Please uncomment the model you want to use. 
# The code is designed to work with any of these models.

# CHOSEN_MODEL = "gemini/gemini-1.5-pro"       # Gemini  (High Accuracy)
# CHOSEN_MODEL = "claude-3-5-sonnet-20240620" # Claude  (Best overall)
# CHOSEN_MODEL = "gpt-4o"                    # OpenAI  (Fast)

# --- GOOGLE GEMINI (Free Versions) ---
# CHOSEN_MODEL = "gemini/gemini-flash-latest" 
# API_KEY = os.environ.get("AI_API_KEY", "AIzaSyASMFqq6aVlIEpT_0GYtpPErFk00tkKLfU")

# --- GROQ llama (UNCOMMENT THESE TO USE FAST/FREE VERSION) ---
CHOSEN_MODEL = "groq/openai/gpt-oss-120b"
API_KEY = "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"  # Get this from console.groq.com

# ==========================================
#  GOOGLE DRIVE + SHEET SETTINGS
# ==========================================
APPLICANTS_FOLDER_ID = "1iulYy8_v6A9K5Y3RgTTjTgVB_aJ7iHdS"
REFERENCE_FOLDER_ID  = "14qFLOwL9oECVjQllYPIueyPUjdj0hmCl"
SHEET_NAME           = "Cluster Resume Screening Results "
CREDENTIALS_FILE     = "credentials.json"
# ==========================================

SCOPES = [
    "https://www.googleapis.com/auth/drive",
    "https://www.googleapis.com/auth/spreadsheets"
]

HEADERS = [
    "Name", "Current Role", "Total MW",
    "Project Type", "Skills Matched", "Skill Gaps",
    "Score (1-10)", "Relevance", "Recruiter Summary", "Resume Link"
]

# ──────────────────────────────────────────
#  UNIVERSAL BRAIN & PDF LOGIC
# ──────────────────────────────────────────

def extract_text_from_pdf(pdf_bytes):
    """Universal: Turns any PDF into text so any AI can read it reliably."""
    text = ""
    try:
        with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
            for page in doc:
                text += page.get_text()
        return text
    except Exception as e:
        return f"[Error extracting text from PDF: {e}]"

def call_ai_universal(text_prompt, pdf_list, max_tokens=2500):
    """
    The Master AI Caller:
    1. Extracts text from PDFs to work with all providers (Groq, Gemini, Claude).
    2. Uses strict JSON formatting.
    3. Handles Retry logic for busy servers.
    """
    # Combine instructions with extracted text
    combined_prompt = text_prompt + "\n\n"
    for filename, pdf_bytes in pdf_list:
        content = extract_text_from_pdf(pdf_bytes)
        combined_prompt += f"\n--- DOCUMENT CONTENT: {filename} ---\n{content}\n"

    # Retry Loop (Up to 5 attempts)
    for attempt in range(5):
        try:
            response = completion(
                model=CHOSEN_MODEL,
                messages=[{"role": "user", "content": combined_prompt}],
                api_key=API_KEY,
                max_tokens=max_tokens,
                temperature=0.1,
                response_format={ "type": "json_object" } 
            )
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            error_str = str(e).lower()
            if "429" in error_str or "503" in error_str or "rate_limit" in error_str:
                wait_time = 30 * (attempt + 1)
                print(f"  ⏳ AI Busy (Quota). Waiting {wait_time}s... (Attempt {attempt+1}/5)")
                time.sleep(wait_time)
            else:
                print(f"  ❌ Critical AI Error: {e}")
                return None
    return None

def safe_parse_json(raw_text):
    """Robust JSON extraction using Regex."""
    if not raw_text: return None
    try:
        match = re.search(r'\{.*\}', raw_text, re.DOTALL)
        if match:
            return json.loads(match.group(0))
        return json.loads(raw_text)
    except:
        return None

# ──────────────────────────────────────────
#  GOOGLE & DEDUPLICATION UTILITIES
# ──────────────────────────────────────────

def setup_google_services():
    creds = Credentials.from_service_account_file(CREDENTIALS_FILE, scopes=SCOPES)
    drive = build("drive", "v3", credentials=creds)
    sheets = gspread.authorize(creds)
    return drive, sheets

def get_pdf_bytes(drive, file_id):
    request = drive.files().get_media(fileId=file_id)
    buf = io.BytesIO()
    downloader = MediaIoBaseDownload(buf, request)
    done = False
    while not done:
        _, done = downloader.next_chunk()
    return buf.getvalue()

def deduplicate_applicants(applicants, drive):
    """Prevents processing the same file multiple times to save API quota."""
    seen_hashes = set()
    unique = []
    skipped_count = 0
    for person in applicants:
        try:
            pdf_bytes = get_pdf_bytes(drive, person["id"])
            file_hash = hashlib.md5(pdf_bytes).hexdigest()
            if file_hash not in seen_hashes:
                seen_hashes.add(file_hash)
                person["_pdf_bytes"] = pdf_bytes # Cache for processing
                unique.append(person)
            else:
                skipped_count += 1
        except:
            unique.append(person)
    return unique, skipped_count

def format_sheet_professionally(sheet):
    """Applies high-end business formatting to the Google Sheet."""
    print("🎨 Styling the Google Sheet...")
    # Header Style
    header_fmt = cellFormat(
        backgroundColor=color(0.9, 0.9, 0.9),
        textFormat=textFormat(bold=True, fontSize=11),
        horizontalAlignment='CENTER'
    )
    format_cell_range(sheet, 'A1:J1', header_fmt)
    set_frozen(sheet, rows=1)

    # Columns Widths
    set_column_width(sheet, 'A', 170) # Name
    set_column_width(sheet, 'B', 200) # Role
    set_column_width(sheet, 'C', 70)  # MW
    set_column_width(sheet, 'E:F', 200) # Skills
    set_column_width(sheet, 'I', 450) # Summary
    set_column_width(sheet, 'J', 100) # Link

    # Text Alignment and Wrapping
    body_fmt = cellFormat(wrapStrategy='WRAP', verticalAlignment='TOP')
    format_cell_range(sheet, 'A2:J100', body_fmt)

# ──────────────────────────────────────────
#  CORE AGENT LOGIC
# ──────────────────────────────────────────

def run_agent():
    # 1. Progress Dashboard Start
    print("=" * 65)
    print("  ☀  INFISOL ENERGY — PROFESSIONAL AI RECRUITMENT AGENT")
    print("=" * 65)
    print(f"  Model       : {CHOSEN_MODEL}")
    print(f"  Start Time  : {datetime.now().strftime('%d-%m-%Y %H:%M')}")
    print("=" * 65 + "\n")

    drive, sheets_client = setup_google_services()
    
    # 2. Get Sheet
    try:
        spreadsheet = sheets_client.open(SHEET_NAME)
        sheet = spreadsheet.sheet1
    except:
        spreadsheet = sheets_client.create(SHEET_NAME)
        spreadsheet.share(None, perm_type="anyone", role="reader")
        sheet = spreadsheet.sheet1

    # Ensure Headers
    if not sheet.row_values(1):
        sheet.insert_row(HEADERS, 1)

    # 3. Load Benchmarks (JD + Best Resumes)
    print("📂 Loading reference files from Drive...")
    ref_meta = drive.files().list(q=f"'{REFERENCE_FOLDER_ID}' in parents and trashed=false").execute().get('files', [])
    reference_files = [(f["name"], get_pdf_bytes(drive, f["id"])) for f in ref_meta]
    
    print("🧠 Building the Master Scoring Benchmark...")
    bench_prompt = """You are a senior recruiter for Infisol Energy.
    Read the attached JD and Best-Fit resumes. Create a unified recruitment benchmark.
    Return ONLY JSON: {"role_title": "string", "must_haves": [], "mw_target": "string", "benchmark_summary": "string"}"""
    
    raw_bench = call_ai_universal(bench_prompt, reference_files)
    benchmark = safe_parse_json(raw_bench)
    
    if not benchmark:
        print("❌ Failed to build benchmark. Please check AI settings.")
        return
    print(f"✅ Benchmark Ready for: {benchmark.get('role_title', 'Role')}\n")

    # 4. Process Applicants
    print("📋 Checking for new applicant resumes...")
    applicants_meta = drive.files().list(q=f"'{APPLICANTS_FOLDER_ID}' in parents and trashed=false").execute().get('files', [])
    unique_applicants, skipped = deduplicate_applicants(applicants_meta, drive)
    
    print(f"  Found in Folder : {len(applicants_meta)}")
    print(f"  Duplicates Found: {skipped} (Skipped ✅)")
    print(f"  Queue Size      : {len(unique_applicants)} unique resumes\n")

    summary_stats = {"high": 0, "mid": 0, "low": 0, "scores": []}

    # 5. The Screening Loop
    for i, person in enumerate(unique_applicants, 1):
        print(f"🧐 [{i}/{len(unique_applicants)}] Judging: {person['name']}")
        
        pdf_bytes = person.get("_pdf_bytes") or get_pdf_bytes(drive, person["id"])
        
        eval_prompt = f"""
        INFISOL ENERGY BENCHMARK: {json.dumps(benchmark)}
        
        TASK: Grade this applicant strictly. 
        Note: Use the Name and Title ONLY from the applicant's resume.
        Output ONLY JSON: {{ "name": "string", "current_role": "string", "total_mw": "string", "project_type": "string", "skills_matched": [], "skill_gaps": [], "score": 10, "relevance": "High/Mid/Low", "summary": "2 sentences" }}
        """
        
        raw_eval = call_ai_universal(eval_prompt, [(person['name'], pdf_bytes)])
        res = safe_parse_json(raw_eval)
        
        if res:
            score = res.get("score", 0)
            row = [
                res.get("name", person["name"]),
                res.get("current_role", "—"),
                res.get("total_mw", "—"),
                res.get("project_type", "—"),
                ", ".join(res.get("skills_matched", [])) if isinstance(res.get("skills_matched"), list) else "—",
                ", ".join(res.get("skill_gaps", [])) if isinstance(res.get("skill_gaps"), list) else "—",
                score,
                res.get("relevance", "Low"),
                res.get("summary", "—"),
                f"https://drive.google.com/file/d/{person['id']}/view"
            ]
            sheet.append_row(row)
            
            # Update Statistics
            summary_stats["scores"].append(score)
            if score >= 8: summary_stats["high"] += 1
            elif score >= 5: summary_stats["mid"] += 1
            else: summary_stats["low"] += 1
            
            print(f"  ✅ Added to Sheet. Fit: {res.get('relevance')} ({score}/10)")
        else:
            print(f"  ❌ AI Error evaluating {person['name']}")

        # Speed adjustment: Groq is very fast, Gemini needs more time
        time.sleep(3 if "groq" in CHOSEN_MODEL else 20)

    # 6. Apply Final Styling
    format_sheet_professionally(sheet)

    # 7. Final Terminal Report
    total = len(summary_stats["scores"])
    avg = round(sum(summary_stats["scores"]) / total, 1) if total else 0
    print("\n" + "=" * 65)
    print("  🏁 BATCH SCREENING COMPLETE")
    print("=" * 65)
    print(f"  Total Processed   : {total}")
    print(f"  High Fit (8-10)   : {summary_stats['high']}")
    print(f"  Mid Fit  (5-7)    : {summary_stats['mid']}")
    print(f"  Low Fit  (1-4)    : {summary_stats['low']}")
    print(f"  Average Score     : {avg}/10")
    print(f"  Duplicates Saved  : {skipped}")
    print("=" * 65)

if __name__ == "__main__":
    run_agent()