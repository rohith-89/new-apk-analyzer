import subprocess
import tempfile
import os
import re
import threading
import time

# 🛑 Update these absolute paths to your system 🛑
DROZER_BIN = r"C:\Users\ROHITH\AppData\Local\Packages\PythonSoftwareFoundation.Python.3.11_qbz5n2kfra8p0\LocalCache\local-packages\Python311\Scripts\drozer.exe"
ADB_BIN = r"C:\Users\ROHITH\Downloads\tools\adb.exe"
AAPT_BIN = r"C:\Users\ROHITH\AppData\Local\Android\Sdk\build-tools\36.1.0\aapt.exe"


def extract_package_and_launcher(apk_path):
    try:
        cmd = f'"{AAPT_BIN}" dump badging "{apk_path}"'
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            check=True
        )
        output = result.stdout
        print("[DEBUG] aapt dump badging output:\n", output)
    except Exception as e:
        return {"error": f"AAPT command failed: {str(e)}"}

    package_match = re.search(r"package: name='([^']+)'", output)
    if not package_match:
        return {"error": "Failed to extract package name from APK"}
    package_name = package_match.group(1)

    launcher_match = re.search(r"launchable-activity: name='([^']+)'", output)
    if launcher_match:
        launcher_activity = launcher_match.group(1)
    else:
        activities = re.findall(r"activity: name='([^']+)'", output)
        if activities:
            print("[WARN] No launchable-activity found; falling back to first declared activity.")
            launcher_activity = activities[0]
        else:
            return {"error": "No launchable or any activity found in APK"}

    # Explicitly return tuple on success
    return package_name, launcher_activity


def run_logcat(duration=60):
    print("[INFO] Starting adb logcat capture...")
    proc = subprocess.Popen([ADB_BIN, "logcat"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    logs = []
    start_time = time.time()
    try:
        while time.time() - start_time < duration:
            line = proc.stdout.readline()
            if line:
                logs.append(line)
    finally:
        proc.terminate()
    print(f"[INFO] Captured {len(logs)} logcat lines.")
    return logs


def run_drozer_analysis(apk_path):
    print(f"[INFO] Installing APK: {apk_path}")
    try:
        subprocess.run([ADB_BIN, "install", "-r", apk_path], check=True, capture_output=True, text=True)
    except subprocess.CalledProcessError as e:
        if e.stderr and "INSTALL_FAILED_ALREADY_EXISTS" in e.stderr:
            print("[WARN] APK already installed. Proceeding...")
        else:
            return {"error": "APK install failed", "details": e.stderr}
    except FileNotFoundError:
        return {"error": f"ADB executable not found at {ADB_BIN}"}

    result = extract_package_and_launcher(apk_path)
    if not result:
        return {"error": "Package and launcher extraction returned None"}
    if isinstance(result, dict) and "error" in result:
        return result

    package_name, launcher_activity = result
    print(f"[INFO] Package: {package_name}")
    print(f"[INFO] Launcher Activity: {launcher_activity}")

    # Start adb logcat capture in background thread
    logcat_thread = threading.Thread(target=run_logcat, args=(60,), daemon=True)
    logcat_thread.start()

    print("[INFO] Launching app main activity using adb shell...")
    try:
        subprocess.run([ADB_BIN, "shell", "am", "start", "-n", f"{package_name}/{launcher_activity}"],
                       check=True, capture_output=True, text=True)
    except subprocess.CalledProcessError as e:
        print(f"[WARN] Failed to launch activity via adb: {e.stderr}")

    # Allow app to run and generate runtime output
    time.sleep(30)

    logcat_thread.join()

    commands = [
        f"run app.package.info -a {package_name}",
        f"run app.activity.info -a {package_name}",
        f"run scanner.activity.browsable -a {package_name}",
        f"run app.broadcast.info -a {package_name}",
        f"run app.service.info -a {package_name}",
        "exit"
    ]

    tmp_cmd_file = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as tmp_file:
            tmp_file.write("\n".join(commands) + "\n")
            tmp_cmd_file = tmp_file.name

        drozer_command = [
            DROZER_BIN, "console", "connect", "--server", "127.0.0.1:31415",
            "--file", tmp_cmd_file.replace("\\", "\\\\")
        ]

        result = subprocess.run(drozer_command, capture_output=True, text=False, timeout=240)
        output = result.stdout.decode('utf-8', errors='replace') if result.stdout else ''
        error_output = result.stderr.decode('utf-8', errors='replace') if result.stderr else ''

        if result.returncode != 0:
            if "Unable to connect" in output:
                return {"error": "Drozer failed to connect to Agent. Ensure device and port forwarding are set."}
            else:
                return {"error": "Drozer error", "details": error_output}

        return {
            "apk_path": apk_path,
            "package_name": package_name,
            "launcher_activity": launcher_activity,
            "drozer_output": output,
            "drozer_error": error_output,
        }

    except FileNotFoundError:
        return {"error": f"Drozer executable not found at {DROZER_BIN}"}
    except subprocess.TimeoutExpired:
        return {"error": "Drozer analysis timed out."}
    finally:
        if tmp_cmd_file and os.path.exists(tmp_cmd_file):
            os.remove(tmp_cmd_file)


if __name__ == "__main__":
    apk_path = r"C:\Users\ROHITH\OneDrive\Desktop\apks\anilab-latest.apk"
    report = run_drozer_analysis(apk_path)
    print("\n--- ANALYSIS REPORT ---")
    print(report)
    print("-----------------------")
