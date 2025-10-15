def filter_malicious_only(report: str) -> str:
   
    malicious_lines = []
    ignore_keywords = [
        "drawable", "layout", "password_eye", "keyboard", ".png",
        "avd_", "design_password", "activity_set_password"
    ]

    lines = report.strip().split("\n")
    for line in lines:
        lower_line = line.lower()

        
        if any(keyword in lower_line for keyword in ignore_keywords):
            continue
        elif "dangerous permission" in lower_line:
            malicious_lines.append(line)
        elif line.strip().startswith("- android.permission."):
            malicious_lines.append(line)
        elif "debuggable" in lower_line:
            malicious_lines.append(line)
        elif "internet permission granted" in lower_line:
            malicious_lines.append(line)
        elif "hardcoded secret found" in lower_line:
            malicious_lines.append(line)
        elif "❌" in line:  
            malicious_lines.append(line)
        elif "🔍" in line: 
            malicious_lines.append(line)

    if not malicious_lines:
        return "✅ No obvious malicious indicators found after filtering noise."
    return "\n".join(malicious_lines)
