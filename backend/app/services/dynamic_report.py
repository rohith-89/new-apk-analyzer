# code2_filter_observations.py
import json

# === Step 1: Load JSON report ===
with open("dynamic_report.json", "r") as f:
    report = json.load(f)

# === Step 2: Extract required sections ===
apk_info = report.get("apk_info", {})
activities = set(apk_info.get("activities", []))
suspicious_behaviors = set(report.get("suspicious_behavior", []))

# === Step 3: Define risk levels ===
risk_keywords = {
    "high": ["sms", "call", "root", "inject", "exploit", "su", "keylogger"],
    "medium": ["location", "gps", "camera", "record", "contact", "file access"],
    "low": ["network", "http", "advertising", "analytics"]
}

def classify_risk(item: str) -> str:
    item_lower = item.lower()
    for word in risk_keywords["high"]:
        if word in item_lower:
            return "High"
    for word in risk_keywords["medium"]:
        if word in item_lower:
            return "Medium"
    for word in risk_keywords["low"]:
        if word in item_lower:
            return "Low"
    return "Low"  # default if nothing matches

# === Step 4: Assign risk levels ===
activities_with_risk = {act: classify_risk(act) for act in activities}
behaviors_with_risk = {bh: classify_risk(bh) for bh in suspicious_behaviors}

# === Step 5: Store structured observations ===
observations = {
    "package_name": apk_info.get("package_name"),
    "version": apk_info.get("version_name"),
    "activities": activities_with_risk,
    "suspicious_behaviors": behaviors_with_risk
}


with open("filtered_observations.json", "w") as f:
    json.dump(observations, f, indent=4)

print("[+] Filtered observations with risk levels saved as filtered_observations.json")
