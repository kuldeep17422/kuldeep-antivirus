import os
import hashlib
from pathlib import Path

# ==============================
# KULDEEP ANTIVIRUS - V1
# Basic File Scanner
# ==============================

# Known test signatures (SHA-256)
# These are harmless demo signatures for learning.
KNOWN_HASHES = {
    "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
}


def calculate_sha256(file_path):
    """Calculate SHA-256 hash of a file."""
    sha256 = hashlib.sha256()

    try:
        with open(file_path, "rb") as file:
            while True:
                data = file.read(1024 * 1024)

                if not data:
                    break

                sha256.update(data)

        return sha256.hexdigest()

    except (PermissionError, OSError):
        return None


def scan_file(file_path):
    """Scan one file."""
    file_hash = calculate_sha256(file_path)

    if file_hash is None:
        return "SKIPPED"

    if file_hash in KNOWN_HASHES:
        return "THREAT"

    return "CLEAN"


def scan_folder(folder_path):
    """Scan all files inside a folder."""
    total = 0
    threats = 0
    skipped = 0

    print("\n===================================")
    print("      KULDEEP ANTIVIRUS V1")
    print("===================================")
    print(f"Scanning: {folder_path}\n")

    for root, dirs, files in os.walk(folder_path):

        for filename in files:
            file_path = Path(root) / filename
            total += 1

            result = scan_file(file_path)

            if result == "THREAT":
                threats += 1
                print(f"[THREAT]  {file_path}")

            elif result == "SKIPPED":
                skipped += 1

            else:
                print(f"[CLEAN]   {file_path}")

    print("\n===================================")
    print("             SCAN RESULT")
    print("===================================")
    print(f"Files scanned : {total}")
    print(f"Threats found : {threats}")
    print(f"Skipped       : {skipped}")
    print("===================================")


def main():
    print("KULDEEP ANTIVIRUS")
    print("------------------")

    folder = input("Enter folder path to scan: ").strip().strip('"')

    if not os.path.isdir(folder):
        print("\nERROR: Folder does not exist.")
        return

    scan_folder(folder)


if __name__ == "__main__":
    main()
