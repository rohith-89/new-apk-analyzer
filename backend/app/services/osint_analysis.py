import os
import json
import hashlib
import requests
from datetime import datetime
from androguard.core.bytecodes.apk import APK
import apkutils
def analyze(apk_path: str) -> dict:
    VIRUSTOTAL_API_KEY = "5d2ae75d3f9aa9872e293b88bf9b4e1a80add8ef6711033949359f76a29c74ec"
    HYBRID_ANALYSIS_API_KEY = "n50ym09n2f75af30rhmlkbcn52b25844h2yswy5vf8eb60141f6hu62y7109e040"

    def calculate_hashes(file_path):
        hashes = {"md5": "", "sha1": "", "sha256": ""}
        try:
            with open(file_path, "rb") as f:
                data = f.read()
                hashes["md5"] = hashlib.md5(data).hexdigest()
                hashes["sha1"] = hashlib.sha1(data).hexdigest()
                hashes["sha256"] = hashlib.sha256(data).hexdigest()
        except Exception as e:
            hashes["error"] = str(e)
        return hashes

    def get_apk_metadata(file_path):
        try:
            apk = APK(file_path)
            metadata = {
                "app_name": apk.get_app_name(),
                "package_name": apk.get_package(),
                "version_name": apk.get_androidversion_name(),
                "version_code": apk.get_androidversion_code(),
                "permissions": apk.get_permissions(),
                "activities": apk.get_activities(),
                "services": apk.get_services(),
                "receivers": apk.get_receivers(),
                "providers": apk.get_providers(),
            }
        except Exception as e:
            try:
                a = apkutils.APK(file_path)
                d = a.get_manifest()
                metadata = {
                    "app_name": d.get("application", {}).get("@android:label"),
                    "package_name": d.get("@package"),
                    "version_name": d.get("@android:versionName"),
                    "version_code": d.get("@android:versionCode"),
                    "permissions": [p["@android:name"] for p in d.get("uses-permission", [])],
                }
            except Exception as e2:
                metadata = {"error": f"Both extractors failed: {str(e2)}"}
        return metadata

    def check_virustotal(file_hash):
        url = f"https://www.virustotal.com/api/v3/files/{file_hash}"
        headers = {"x-apikey": VIRUSTOTAL_API_KEY}
        try:
            res = requests.get(url, headers=headers)
            if res.status_code == 200:
                data = res.json()
                stats = data["data"]["attributes"]["last_analysis_stats"]
                return {
                    "status": "found",
                    "malicious": stats["malicious"],
                    "suspicious": stats["suspicious"],
                    "undetected": stats["undetected"],
                }
            elif res.status_code == 404:
                return {"status": "not_found"}
            else:
                return {"error": f"VT API error: {res.status_code}"}
        except Exception as e:
            return {"error": str(e)}

    def check_hybrid_analysis(file_hash):
        url = f"https://www.hybrid-analysis.com/api/v2/search/hash"
        headers = {
            "api-key": HYBRID_ANALYSIS_API_KEY,
            "User-Agent": "Falcon Sandbox",
            "accept": "application/json",
        }
        try:
            res = requests.post(url, headers=headers, data={"hash": file_hash})
            if res.status_code == 200 and res.json():
                return {"status": "found", "result": res.json()}
            elif res.status_code == 404 or not res.json():
                return {"status": "not_found"}
            else:
                return {"error": f"Hybrid Analysis API error: {res.status_code}"}
        except Exception as e:
            return {"error": str(e)}

    def get_apk_osint_report(file_path, verbose=False):
        """Returns full OSINT analysis report dict, no saving."""
        if verbose:
            print(f"[+] Analyzing: {file_path}")

        result = {
            "file_name": os.path.basename(file_path),
            "file_path": os.path.abspath(file_path),
            "timestamp": datetime.now().isoformat(),
        }

        result["hashes"] = calculate_hashes(file_path)
        result["metadata"] = get_apk_metadata(file_path)

        # VirusTotal
        if VIRUSTOTAL_API_KEY != "YOUR_VIRUSTOTAL_API_KEY":
            result["virustotal"] = check_virustotal(result["hashes"]["sha256"])
        else:
            result["virustotal"] = {"error": "VirusTotal API key not set"}

        # Hybrid Analysis
        if HYBRID_ANALYSIS_API_KEY != "YOUR_HYBRID_ANALYSIS_API_KEY":
            result["hybrid_analysis"] = check_hybrid_analysis(result["hashes"]["sha256"])
        else:
            result["hybrid_analysis"] = {"error": "Hybrid Analysis API key not set"}
        return result
    return get_apk_osint_report(apk_path, verbose=True)
