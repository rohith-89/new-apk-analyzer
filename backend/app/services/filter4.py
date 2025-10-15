import re

def parse_drozer_report(raw_output: str) -> dict:
    report = {}

    # Existing extractions here...
    # [omitted for brevity]

    # Version info
    version_match = re.search(r"version:\s*([^\n\r]+)", raw_output, re.IGNORECASE)
    if version_match:
        report['Version Info'] = version_match.group(1).strip()

    # Application label
    label_match = re.search(r"Application Label:\s*([^\n\r]+)", raw_output, re.IGNORECASE)
    if label_match:
        report['Application Label'] = label_match.group(1).strip()

    # Shared Libraries
    shared_libs_match = re.search(r"Shared Libraries:\s*\[(.*?)\]", raw_output, re.DOTALL)
    if shared_libs_match:
        libs = [lib.strip().strip('\"') for lib in shared_libs_match.group(1).split(',')]
        report['Shared Libraries'] = [lib for lib in libs if lib]

    # Services
    services = re.findall(r"^\s+([\S]+\.[\w]+)\s*\r?$", raw_output, re.MULTILINE)
    if services:
        report['Services'] = list(set(services))

    # Broadcast receivers (try to capture similarly)
    broadcast_receivers = re.findall(r"Broadcast Receiver:\s*([^\n\r]+)", raw_output, re.IGNORECASE)
    if broadcast_receivers:
        report['Broadcast Receivers'] = broadcast_receivers

    # Process name
    process_match = re.search(r"Process Name:\s*([^\n\r]+)", raw_output, re.IGNORECASE)
    if process_match:
        report['Process Name'] = process_match.group(1).strip()

    # UID and GID
    uid_match = re.search(r"UID:\s*(\d+)", raw_output, re.IGNORECASE)
    gid_match = re.search(r"GID:\s*(\[.*?\])", raw_output, re.IGNORECASE)
    if uid_match:
        report['UID'] = uid_match.group(1)
    if gid_match:
        report['GID'] = gid_match.group(1)

    # Security & Warnings flags (example demo searching keywords)
    warnings = []
    if re.search(r"debuggable", raw_output, re.I):
        warnings.append("App is marked as debuggable (risk of reverse engineering).")
    if re.search(r"cleartextTrafficPermitted", raw_output, re.I):
        warnings.append("App allows cleartext network traffic.")

    if warnings:
        report['Security Warnings'] = warnings

    return report
