def safety_summary(report):
    if report is None:
        return {}
    vt = report.get("virustotal", {})
    ha = report.get("hybrid_analysis", {})

    vt_malicious = vt.get("malicious", 0)
    vt_status = vt.get("status", "unknown")
    ha_status_text = "Unknown"
    if isinstance(ha.get("result"), dict) and "verdict" in ha["result"]:
        ha_status_text = ha["result"]["verdict"]

    # Determine overall safety
    if vt_status == "not_found" and ha.get("status") == "not_found":
        overall_status = "Unknown - No data from VirusTotal or Hybrid Analysis"
    elif vt_malicious > 0 or ("malicious" in ha_status_text.lower() or "malware" in ha_status_text.lower()):
        overall_status = "Malicious - Threats detected"
    else:
        overall_status = "Safe - No threats detected"

    summary = {
        "VirusTotal": vt,
        "HybridAnalysisVerdict": ha_status_text,
        "OverallSafetyStatus": overall_status
    }

    return summary
