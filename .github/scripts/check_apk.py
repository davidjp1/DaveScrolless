"""Fail unless the built APK asks for only the permissions we expect and has backup off."""

import re
import subprocess
import sys

APP_ID = "com.davidjp1.davescrolless"
ALLOWED = {
    # Lets you exempt the app from battery optimisation so blocking keeps running.
    "android.permission.REQUEST_IGNORE_BATTERY_OPTIMIZATIONS",
    # Internal to the app, added by AndroidX.
    f"{APP_ID}.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION",
}


def check(badging: str, manifest: str) -> list[str]:
    problems = []
    package = re.search(r"^package: name='([^']+)'", badging, re.M)
    if not package or package.group(1) != APP_ID:
        problems.append(f"Unexpected app ID: {package and package.group(1)}")
    if not re.search(r"^application-label:'DaveScrolless'", badging, re.M):
        problems.append("App name is not DaveScrolless")
    found = set(re.findall(r"^uses-permission[^:]*: name='([^']+)'", badging, re.M))
    print("Permissions in APK:", sorted(found) or "none")
    problems += [f"Permission not allowed: {name}" for name in sorted(found - ALLOWED)]
    if not re.search(r"allowBackup\(0x[0-9a-f]+\)=(false|\(type 0x12\)0x0\b)", manifest):
        problems.append("Android backup is not switched off")
    return problems


def main() -> int:
    aapt2, apk = sys.argv[1:3]

    def dump(*args: str) -> str:
        return subprocess.run([aapt2, "dump", *args], check=True, capture_output=True, text=True).stdout

    problems = check(dump("badging", apk), dump("xmltree", "--file", "AndroidManifest.xml", apk))
    for problem in problems:
        print(f"::error::{problem}")
    if not problems:
        print("APK passed: no network permissions, backup off.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
