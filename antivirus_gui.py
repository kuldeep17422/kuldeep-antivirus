import os
import hashlib
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from pathlib import Path
import threading

# ==========================================
# KULDEEP ANTIVIRUS - V1
# Windows GUI Version
# ==========================================

# Educational/demo signature.
# This is the SHA-256 hash of an empty file.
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


class AntivirusApp:

    def __init__(self, root):
        self.root = root

        self.root.title("KULDEEP ANTIVIRUS V1")
        self.root.geometry("850x600")
        self.root.resizable(False, False)

        self.scanning = False

        self.total_files = 0
        self.threats = 0
        self.skipped = 0

        # =========================
        # TITLE
        # =========================

        title = tk.Label(
            root,
            text="🛡 KULDEEP ANTIVIRUS",
            font=("Segoe UI", 24, "bold")
        )
        title.pack(pady=(20, 5))

        subtitle = tk.Label(
            root,
            text="Educational Windows File Scanner - V1",
            font=("Segoe UI", 11)
        )
        subtitle.pack()

        # =========================
        # SELECT FOLDER
        # =========================

        self.folder_label = tk.Label(
            root,
            text="No folder selected",
            font=("Segoe UI", 10)
        )
        self.folder_label.pack(pady=15)

        self.select_button = tk.Button(
            root,
            text="SELECT FOLDER",
            font=("Segoe UI", 11, "bold"),
            width=20,
            height=2,
            command=self.select_folder
        )
        self.select_button.pack()

        # =========================
        # SCAN BUTTON
        # =========================

        self.scan_button = tk.Button(
            root,
            text="START SCAN",
            font=("Segoe UI", 12, "bold"),
            width=20,
            height=2,
            state=tk.DISABLED,
            command=self.start_scan
        )
        self.scan_button.pack(pady=10)

        # =========================
        # COUNTERS
        # =========================

        stats_frame = tk.Frame(root)
        stats_frame.pack(pady=10)

        self.files_label = tk.Label(
            stats_frame,
            text="Files Scanned: 0",
            font=("Segoe UI", 11)
        )
        self.files_label.grid(row=0, column=0, padx=25)

        self.threat_label = tk.Label(
            stats_frame,
            text="Threats Found: 0",
            font=("Segoe UI", 11)
        )
        self.threat_label.grid(row=0, column=1, padx=25)

        self.skipped_label = tk.Label(
            stats_frame,
            text="Skipped: 0",
            font=("Segoe UI", 11)
        )
        self.skipped_label.grid(row=0, column=2, padx=25)

        # =========================
        # STATUS
        # =========================

        self.status_label = tk.Label(
            root,
            text="Status: Ready",
            font=("Segoe UI", 11, "bold")
        )
        self.status_label.pack(pady=5)

        # =========================
        # RESULT BOX
        # =========================

        self.output = scrolledtext.ScrolledText(
            root,
            width=95,
            height=18,
            font=("Consolas", 9)
        )
        self.output.pack(padx=15, pady=10)

        self.log("KULDEEP ANTIVIRUS V1")
        self.log("----------------------")
        self.log("Ready to scan.")
        self.log("")

    # ==========================================
    # LOG
    # ==========================================

    def log(self, message):
        self.output.insert(tk.END, message + "\n")
        self.output.see(tk.END)

    # ==========================================
    # SELECT FOLDER
    # ==========================================

    def select_folder(self):

        folder = filedialog.askdirectory(
            title="Select Folder to Scan"
        )

        if folder:

            self.selected_folder = folder

            self.folder_label.config(
                text=f"Selected: {folder}"
            )

            self.scan_button.config(
                state=tk.NORMAL
            )

            self.status_label.config(
                text="Status: Folder selected"
            )

    # ==========================================
    # START SCAN
    # ==========================================

    def start_scan(self):

        if self.scanning:
            return

        if not hasattr(self, "selected_folder"):
            messagebox.showwarning(
                "KULDEEP ANTIVIRUS",
                "Please select a folder first."
            )
            return

        self.scanning = True

        self.total_files = 0
        self.threats = 0
        self.skipped = 0

        self.output.delete("1.0", tk.END)

        self.select_button.config(
            state=tk.DISABLED
        )

        self.scan_button.config(
            state=tk.DISABLED
        )

        self.status_label.config(
            text="Status: Scanning..."
        )

        self.update_counters()

        # Run scanner in background
        thread = threading.Thread(
            target=self.scan_folder,
            daemon=True
        )

        thread.start()

    # ==========================================
    # SCAN FOLDER
    # ==========================================

    def scan_folder(self):

        folder_path = self.selected_folder

        self.log("===================================")
        self.log("       KULDEEP ANTIVIRUS V1")
        self.log("===================================")
        self.log(f"Scanning: {folder_path}")
        self.log("")

        try:

            for root, dirs, files in os.walk(folder_path):

                for filename in files:

                    file_path = Path(root) / filename

                    self.total_files += 1

                    result = scan_file(file_path)

                    if result == "THREAT":

                        self.threats += 1

                        self.log(
                            f"[THREAT]  {file_path}"
                        )

                    elif result == "SKIPPED":

                        self.skipped += 1

                        self.log(
                            f"[SKIPPED]  {file_path}"
                        )

                    else:

                        self.log(
                            f"[CLEAN]   {file_path}"
                        )

                    self.root.after(
                        0,
                        self.update_counters
                    )

        except Exception as error:

            self.root.after(
                0,
                lambda: messagebox.showerror(
                    "Scan Error",
                    str(error)
                )
            )

        self.root.after(
            0,
            self.scan_finished
        )

    # ==========================================
    # UPDATE COUNTERS
    # ==========================================

    def update_counters(self):

        self.files_label.config(
            text=f"Files Scanned: {self.total_files}"
        )

        self.threat_label.config(
            text=f"Threats Found: {self.threats}"
        )

        self.skipped_label.config(
            text=f"Skipped: {self.skipped}"
        )

    # ==========================================
    # SCAN FINISHED
    # ==========================================

    def scan_finished(self):

        self.scanning = False

        self.select_button.config(
            state=tk.NORMAL
        )

        self.scan_button.config(
            state=tk.NORMAL
        )

        self.status_label.config(
            text="Status: Scan Complete"
        )

        self.log("")
        self.log("===================================")
        self.log("           SCAN RESULT")
        self.log("===================================")
        self.log(f"Files scanned : {self.total_files}")
        self.log(f"Threats found : {self.threats}")
        self.log(f"Skipped       : {self.skipped}")
        self.log("===================================")

        if self.threats > 0:

            messagebox.showwarning(
                "Scan Complete",
                f"Scan complete!\n\n"
                f"Threats found: {self.threats}"
            )

        else:

            messagebox.showinfo(
                "Scan Complete",
                "Scan complete!\n\n"
                "No matching threats found."
            )


# ==========================================
# START APPLICATION
# ==========================================

if __name__ == "__main__":

    root = tk.Tk()

    app = AntivirusApp(root)

    root.mainloop()
