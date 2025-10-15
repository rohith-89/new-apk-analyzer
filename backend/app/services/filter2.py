# filter_mobsf_report.py
def summarize_mobsf_report(report: dict) -> dict:
    """
    Takes a full MobSF dynamic analysis report (JSON)
    and produces a simplified, human-readable summary.
    """

    summary = {}
    dyn = report.get("dynamic_analysis", {})
    app_name = report.get("package_name", "Unknown")
    summary["app_name"] = app_name

    # ----- 1️⃣ RISK SCORE -----
    score = dyn.get("summary", {}).get("score", None)
    summary["risk_score"] = score if score is not None else "N/A"

    if isinstance(score, (int, float)):
        if score >= 80:
            level = "High"
        elif score >= 50:
            level = "Moderate"
        else:
            level = "Low"
    else:
        level = "Unknown"
    summary["risk_level"] = level

 

    # ----- 3️⃣ NETWORK ISSUES -----
    network_warnings = []
    for net in dyn.get("network_requests", []):
        url = net.get("url", "")
        if url.startswith("http://"):
            network_warnings.append(f"Unencrypted request to {url}")

    # ----- 4️⃣ SENSITIVE API CALLS -----
    sensitive_calls = []
    for call in dyn.get("api_calls", []):
        if any(keyword in call.lower() for keyword in ["deviceid", "subscriberid", "sms", "contacts", "location"]):
            sensitive_calls.append(call)

    # ----- 5️⃣ CREATE HUMAN SUMMARY -----
    findings = []


    if network_warnings:
        findings.extend(network_warnings)

    if sensitive_calls:
        findings.append(f"Sensitive runtime API calls: {', '.join(sensitive_calls)}")

    if not findings:
        findings.append("No major risky behaviors detected.")

    summary["key_findings"] = findings

    # ----- 6️⃣ OVERALL HUMAN SUMMARY -----
    if level == "High":
        summary["overall_summary"] = (
            f"This APK is considered **High Risk**. "
            f"It shows privacy-invasive behavior and weak network security."
        )
    elif level == "Moderate":
        summary["overall_summary"] = (
            f"This APK shows some potential risks, but nothing critical. "
            f"Exercise caution before installing."
        )
    elif level == "Low":
        summary["overall_summary"] = (
            f"This APK appears mostly safe based on dynamic analysis."
        )
    else:
        summary["overall_summary"] = "Unable to determine risk level."

    return summary


# Example standalone use
if __name__ == "__main__":
    import json
    # Example usage: load a report file (if you have one)
    with open("dynamic_report.json") as f:
        report_data = json.load(f)

    summary = summarize_mobsf_report(report_data)
    print(json.dumps(summary, indent=2))
