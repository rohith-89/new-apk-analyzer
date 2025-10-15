# mobsf_dynamic_auto.py
"""
Automate: upload APK -> trigger Static Analysis -> poll for STATIC JSON report (file readiness) 
-> extract package name with Androguard -> start MobSF dynamic analysis -> poll for DYNAMIC JSON report -> save it.
Edit MOBSF_URL, API_KEY and APK_PATH before running.
"""

import requests
import time
import os
import json
from pathlib import Path
from androguard.core.bytecodes.apk import APK

# ---------- CONFIG ----------
MOBSF_URL = "http://127.0.0.1:8000"   # MobSF URL
API_KEY =  "3e2c93a0fcf82074e81b32883b860fb2997d3310ce26301683c3fda379004b5f"  # Enter your API key here
# NOTE: Ensure this path is correct on the machine running the script.
APK_PATH = r"C:\Users\ROHITH\OneDrive\Desktop\cbsecurity\Spotify_ Music and Podcasts_9.0.62.603_APKPure.apk"
OUT_FOLDER = Path.cwd() / "mobsf_reports"
POLL_INTERVAL = 8         # seconds between poll attempts
# *** INCREASED TIMEOUT to 30 minutes for large apps like Spotify ***
POLL_TIMEOUT_READY = 30 * 60 # max wait time for static analysis to complete (seconds) 
POLL_TIMEOUT_DYNAMIC = 15 * 60 # max wait time for dynamic report (seconds)
HEADERS = {"Authorization": API_KEY}
# ----------------------------

def get_apk_package_name(apk_path: str) -> str:
    """Extract Android package name from APK using Androguard."""
    try:
        apk = APK(apk_path)
        return apk.get_package()
    except Exception as e:
        raise RuntimeError(f"Failed to extract package name with Androguard: {e}")

def upload_apk(apk_path: str) -> dict:
    """Upload APK to MobSF, returns JSON response."""
    if not os.path.isfile(apk_path):
        raise FileNotFoundError(f"APK not found: {apk_path}")
    url = f"{MOBSF_URL.rstrip('/')}/api/v1/upload"
    with open(apk_path, "rb") as fh:
        files = {"file": (os.path.basename(apk_path), fh, "application/vnd.android.package-archive")}
        print("[*] Uploading APK to MobSF...")
        resp = requests.post(url, headers=HEADERS, files=files, timeout=120)
    resp.raise_for_status()
    response_json = resp.json()
    print("[+] Upload response keys:", list(response_json.keys()))
    return response_json

# --- FUNCTION WITH INCREASED TIMEOUT ---
def trigger_static_scan(app_hash: str, file_name: str) -> dict:
    """Explicitly trigger static analysis using /api/v1/scan."""
    url = f"{MOBSF_URL.rstrip('/')}/api/v1/scan"
    payload = {
        "hash": app_hash,
        "file_name": file_name,
        "scan_type": "apk" # Assuming an APK, adjust if necessary
    }
    print(f"[*] Explicitly triggering static analysis via {url}...")
    # *** CHANGE: Increased timeout to 300 seconds (5 minutes) ***
    resp = requests.post(url, headers=HEADERS, data=payload, timeout=300) 
    # MobSF will return 200 even if the scan was already in progress
    resp.raise_for_status() 
    return resp.json()
# -------------------------------------

def wait_for_file_readiness(app_hash: str, timeout: int = POLL_TIMEOUT_READY, interval: int = POLL_INTERVAL):
    """Poll MobSF until static analysis is fully complete with all expected report keys."""
    url = f"{MOBSF_URL.rstrip('/')}/api/v1/report_json"
    payload = {"hash": app_hash}
    start_time = time.time()
    print("[*] Polling MobSF status to confirm static analysis is fully complete...")

    expected_keys = [
        "analysis_start_time",
        "security_score",
        "apk_info",
        # Add other keys that indicate report completeness if known
    ]

    while True:
        elapsed = time.time() - start_time
        try:
            # The individual poll request timeout should also be sufficient
            resp = requests.post(url, headers=HEADERS, data=payload, timeout=300)

            if resp.status_code == 200:
                try:
                    report_json = resp.json()
                    # Check if all expected keys exist to confirm full readiness
                    if all(key in report_json for key in expected_keys):
                        print(f"[+] Static analysis complete in {elapsed:.2f}s. Report fully ready.")
                        return
                    else:
                        missing_keys = [k for k in expected_keys if k not in report_json]
                        print(f"[*] Report incomplete, missing keys {missing_keys}. Waiting... (Elapsed: {elapsed:.0f}s)")
                except ValueError:
                    print(f"[*] Response not valid JSON yet (200). Waiting... (Elapsed: {elapsed:.0f}s)")
            elif resp.status_code == 404:
                print(f"[*] Report not found (404), static analysis running... (Elapsed: {elapsed:.0f}s)")
            else:
                print(f"[*] Unexpected HTTP {resp.status_code} during polling. Retrying... (Elapsed: {elapsed:.0f}s)")

        except requests.RequestException as e:
            print(f"[!] Polling request failed: {e}")

        if elapsed > timeout:
            raise TimeoutError(f"Polling for file readiness timed out after {timeout} seconds. Report never fully completed.")
        time.sleep(interval)

def start_dynamic_analysis(hash_value: str, package_name: str, avd: str = "emulator-5554") -> dict:
    """Start dynamic analysis on MobSF."""
    print("[+] Starting dynamic analysis...")
    url = f"{MOBSF_URL}/api/v1/dynamic/start_analysis"
    data = {"hash": hash_value, "package": package_name, "avd": avd, "scan_type": "android"}
    
    resp = requests.post(url, headers=HEADERS, data=data)
    
    # Check for the specific 500 error that's causing issues.
    if resp.status_code != 200 and "Cannot get package name from checksum" in resp.text:
         # Raise a specific error to indicate the polling for file readiness failed.
        raise RuntimeError(f"MobSF failed to start dynamic analysis: 'Cannot get package name from checksum'. Static processing is incomplete or failed. Response: {resp.text}")
        
    resp.raise_for_status()
    
    return resp.json()

def poll_dynamic_report(app_hash: str, timeout: int = POLL_TIMEOUT_DYNAMIC, interval: int = POLL_INTERVAL) -> dict:
    """Poll MobSF until dynamic analysis report is ready or timeout occurs."""
    url = f"{MOBSF_URL.rstrip('/')}/api/v1/dynamic/report_json"
    payload = {"hash": app_hash}
    start_time = time.time()
    print("[*] Polling for dynamic report...")
    while True:
        elapsed = time.time() - start_time
        try:
            # NOTE: dynamic report endpoint uses JSON payload, not form-data
            resp = requests.post(url, headers=HEADERS, json=payload, timeout=30) 
            if resp.status_code == 200:
                try:
                    report_json = resp.json()
                    if report_json.get("analysis_duration"): # Check for a key expected in a finished dynamic report
                        print(f"[+] Dynamic report ready. Received in {elapsed:.2f}s.")
                        return report_json
                    print(f"[*] Report JSON received (200), but incomplete. Still processing... (Elapsed: {elapsed:.0f}s)")
                except ValueError:
                    print(f"[*] Response not valid JSON (200), still processing... (Elapsed: {elapsed:.0f}s)")
            elif resp.status_code == 202:
                print(f"[*] Report generation in progress (202)... (Elapsed: {elapsed:.0f}s)")
            elif resp.status_code == 404:
                # 404 is often seen if the dynamic analysis is running but the report hasn't been written yet.
                print(f"[*] Dynamic report not found (404), analysis likely running... (Elapsed: {elapsed:.0f}s)")
            else:
                print(f"[*] Unexpected HTTP {resp.status_code} during polling. Retrying... (Elapsed: {elapsed:.0f}s)")
        except requests.RequestException as e:
            print("[!] Polling request failed:", e)
        if elapsed > timeout:
            raise TimeoutError(f"Polling timed out after {timeout} seconds waiting for dynamic report.")
        time.sleep(interval)

def save_report(report: dict, app_hash: str) -> Path:
    """Save dynamic analysis report as formatted JSON."""
    OUT_FOLDER.mkdir(parents=True, exist_ok=True)
    out_path = OUT_FOLDER / f"dynamic_report_{app_hash}.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print("[+] Saved dynamic report to:", out_path)
    return out_path

def analyze(apk_path: str):
    
    # 1. Upload APK
    upload_response = upload_apk(apk_path)
    app_hash = upload_response.get("hash")
    file_name = upload_response.get("file_name") # Get file name from upload response
    if not app_hash or not file_name:
        raise RuntimeError("MobSF upload did not return a hash or file_name. Aborting.")
    
    # 2. Trigger Static Scan (This request needs enough time to be processed by MobSF)
    trigger_static_scan(app_hash, file_name)
    
    # 3. Wait for File Readiness (The long wait for static analysis report generation)
    wait_for_file_readiness(app_hash)
    
    # 4. Get Package Name (from Androguard)
    package_name = get_apk_package_name(apk_path)
    print("[*] Extracted package name from APK:", package_name)
    
    # 5. Start Dynamic Analysis
    start_response = start_dynamic_analysis(app_hash, package_name)
    print("[+] Dynamic analysis started. Response:", start_response)
    
    # 6. Poll for Dynamic Report
    report = poll_dynamic_report(app_hash)
    
    # 7. Save Dynamic Report
    report_path = save_report(report, app_hash)
    
    return {
        "hash": app_hash,
        "package": package_name,
        "report_path": str(report_path)
    }

if __name__ == "__main__":
    try:
        if not Path(APK_PATH).is_file():
            raise FileNotFoundError(f"Configuration Error: The APK file path is incorrect or the file doesn't exist: {APK_PATH}")
            
        result = analyze(APK_PATH)
        print("\n=== DONE ===")
        print(f"Hash: {result['hash']}")
        print(f"Package: {result['package']}")
        print(f"Report saved at: {result['report_path']}")
    except Exception as error:
        print(f"\n[ERROR] {type(error).__name__}: {error}")