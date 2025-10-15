from typing import List
from androguard.core.bytecodes.apk import APK


DANGEROUS_PERMISSIONS = [
    "android.permission.READ_SMS",
    "android.permission.SEND_SMS",
    "android.permission.RECEIVE_SMS",
    "android.permission.READ_CONTACTS",
    "android.permission.WRITE_CONTACTS",
    "android.permission.RECORD_AUDIO",
    "android.permission.CAMERA",
    "android.permission.READ_CALL_LOG",
    "android.permission.WRITE_CALL_LOG",
    "android.permission.CALL_PHONE",
]

def analyze(apk_path: str) -> str:
    
    report_lines: List[str] = []
    try:
        apk = APK(apk_path)

        report_lines.append("🔍 Static Analysis Report\n")


        permissions = apk.get_permissions() or []
        if permissions:
            report_lines.append("📃 All Permissions Declared:")
            for perm in sorted(permissions):  # Sorting for neatness
                report_lines.append(f"   - {perm}")
            report_lines.append("")
        dangerous_perms = [p for p in permissions if p in DANGEROUS_PERMISSIONS]
        if dangerous_perms:
            report_lines.append("⚠ Dangerous Permissions Detected:")
            for perm in dangerous_perms:
                report_lines.append(f"   - {perm}")
            report_lines.append("") 
        try:
            manifest_xml = apk.get_android_manifest_axml().get_xml().lower()
            if "debuggable" in manifest_xml:
                report_lines.append("⚠ App is marked as Debuggable (risk of reverse engineering).")
                report_lines.append("")
        except Exception:
            pass

   
        if "android.permission.INTERNET" in permissions and "android.permission.ACCESS_NETWORK_STATE" not in permissions:
            report_lines.append("⚠ Internet permission granted without ACCESS_NETWORK_STATE (possible misuse).")
            report_lines.append("")

 
        for file_name in apk.get_files():
            lower_file = file_name.lower()
            if "key" in lower_file or "password" in lower_file:
                report_lines.append(f"⚠ Possible hardcoded secret found in: {file_name}")
        if not report_lines or len(report_lines) == 1:
            return "✅ No obvious malicious indicators found."

        return "\n".join(report_lines)

    except Exception as e:
        return f"❌ Static analysis failed: {str(e)}"
if __name__ == "__main__":
    apk_path = r"C:\Users\ROHITH\OneDrive\Desktop\apks\Umagic_1.8.2_arm64-v8a_armeabi-v7a_mod_apkdone.apk"
    report = analyze(apk_path)
    print(report)