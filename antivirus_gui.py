import os
import hashlib
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from pathlib import Path
import threading
import tempfile


# ============================================================
# KULDEEP ANTIVIRUS V2
# Windows File Scanner
# ============================================================

APP_NAME = "KULDEEP ANTIVIRUS"
VERSION = "V2.0"


# Demo signature.
# SHA-256 of an empty file.
# This is NOT a real malware signature.
KNOWN_HASHES = {
    "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
}


# ============================================================
# SHA-256
# ============================================================

def calculate_sha256(file_path):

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


# ============================================================
# SCAN ONE FILE
# ============================================================

def scan_file(file_path):

    file_hash = calculate_sha256(file_path)

    if file_hash is None:
        return "SKIPPED", None

    if file_hash in KNOWN_HASHES:
        return "THREAT", file_hash

    return "CLEAN", file_hash


# ============================================================
# MAIN APPLICATION
# ============================================================

class AntivirusApp:

    def __init__(self, root):

        self.root = root

        self.root.title(f"{APP_NAME} {VERSION}")

        self.root.geometry("950x700")

        self.root.resizable(True, True)

        self.scanning = False

        self.total_files = 0
        self.threats = 0
        self.skipped = 0

        self.selected_folder = None

        # ----------------------------------------------------
        # TITLE
        # ----------------------------------------------------

        title = tk.Label(
            root,
            text="🛡 KULDEEP ANTIVIRUS",
            font=("Segoe UI", 26, "bold")
        )

        title.pack(pady=(20, 3))

        subtitle = tk.Label(
            root,
            text="Windows Security Scanner - V2.0",
            font=("Segoe UI", 11)
        )

        subtitle.pack()

        # ----------------------------------------------------
        # QUICK SCAN BUTTONS
        # ----------------------------------------------------

        quick_frame = tk.Frame(root)

        quick_frame.pack(pady=20)

        self.temp_button = tk.Button(
            quick_frame,
            text="SCAN TEMP",
            width=18,
            height=2,
            font=("Segoe UI", 10, "bold"),
            command=self.scan_temp
        )

        self.temp_button.grid(
            row=0,
            column=0,
            padx=5
        )

        self.prefetch_button = tk.Button(
            quick_frame,
            text="SCAN PREFETCH",
            width=18,
            height=2,
            font=("Segoe UI", 10, "bold"),
            command=self.scan_prefetch
        )

        self.prefetch_button.grid(
            row=0,
            column=1,
            padx=5
        )

        self.download_button = tk.Button(
            quick_frame,
            text="SCAN DOWNLOADS",
            width=18,
            height=2,
            font=("Segoe UI", 10, "bold"),
            command=self.scan_downloads
        )

        self.download_button.grid(
            row=0,
            column=2,
            padx=5
        )

        self.desktop_button = tk.Button(
            quick_frame,
            text="SCAN DESKTOP",
            width=18,
            height=2,
            font=("Segoe UI", 10, "bold"),
            command=self.scan_desktop
        )

        self.desktop_button.grid(
            row=0,
            column=3,
            padx=5
        )

        # ----------------------------------------------------
        # CUSTOM FOLDER
        # ----------------------------------------------------

        custom_frame = tk.Frame(root)

        custom_frame.pack(pady=5)

        self.select_button = tk.Button(
            custom_frame,
            text="SELECT CUSTOM FOLDER",
            width=25,
            height=2,
            font=("Segoe UI", 10, "bold"),
            command=self.select_folder
        )

        self.select_button.grid(
            row=0,
            column=0,
            padx=5
        )

        self.scan_button = tk.Button(
            custom_frame,
            text="START CUSTOM SCAN",
            width=25,
            height=2,
            font=("Segoe UI", 10, "bold"),
            state=tk.DISABLED,
            command=self.start_selected_scan
        )

        self.scan_button.grid(
            row=0,
            column=1,
            padx=5
        )

        # ----------------------------------------------------
        # SELECTED FOLDER
        # ----------------------------------------------------

        self.folder_label = tk.Label(
            root,
            text="No custom folder selected",
            font=("Segoe UI", 9)
        )

        self.folder_label.pack(pady=8)

        # ----------------------------------------------------
        # STATUS
        # ----------------------------------------------------

        self.status_label = tk.Label(
            root,
            text="Status: Ready",
            font=("Segoe UI", 11, "bold")
        )

        self.status_label.pack(pady=5)

        # ----------------------------------------------------
        # COUNTERS
        # ----------------------------------------------------

        stats_frame = tk.Frame(root)

        stats_frame.pack(pady=10)

        self.files_label = tk.Label(
            stats_frame,
            text="Files Scanned: 0",
            font=("Segoe UI", 11)
        )

        self.files_label.grid(
            row=0,
            column=0,
            padx=30
        )

        self.threat_label = tk.Label(
            stats_frame,
            text="Threats Found: 0",
            font=("Segoe UI", 11)
        )

        self.threat_label.grid(
            row=0,
            column=1,
            padx=30
        )

        self.skipped_label = tk.Label(
            stats_frame,
            text="Skipped: 0",
            font=("Segoe UI", 11)
        )

        self.skipped_label.grid(
            row=0,
            column=2,
            padx=30
        )

        # ----------------------------------------------------
        # OUTPUT
        # ----------------------------------------------------

        self.output = scrolledtext.ScrolledText(
            root,
            width=115,
            height=25,
            font=("Consolas", 9)
        )

        self.output.pack(
            padx=15,
            pady=10,
            fill=tk.BOTH,
            expand=True
        )

        self.log(APP_NAME)
        self.log("=" * 50)
        self.log("Version: " + VERSION)
        self.log("Status: Ready")
        self.log("")
        self.log("Quick Scan options:")
        self.log("• Windows TEMP")
        self.log("• Windows PREFETCH")
        self.log("• Downloads")
        self.log("• Desktop")
        self.log("• Custom Folder")
        self.log("")


    # ========================================================
    # LOG
    # ========================================================

    def log(self, message):

        self.output.insert(
            tk.END,
            message + "\n"
        )

        self.output.see(tk.END)


    # ========================================================
    # SELECT CUSTOM FOLDER
    # ========================================================

    def select_folder(self):

        if self.scanning:
            return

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


    # ========================================================
    # CUSTOM SCAN
    # ========================================================

    def start_selected_scan(self):

        if not self.selected_folder:
            return

        self.start_scan(
            self.selected_folder,
            "CUSTOM FOLDER"
        )


    # ========================================================
    # TEMP SCAN
    # ========================================================

    def scan_temp(self):

        temp_paths = []

        # User TEMP
        user_temp = tempfile.gettempdir()

        if os.path.isdir(user_temp):
            temp_paths.append(user_temp)

        # Windows TEMP
        windows_temp = os.path.join(
            os.environ.get("SystemRoot", r"C:\Windows"),
            "Temp"
        )

        if os.path.isdir(windows_temp):
            temp_paths.append(windows_temp)

        self.start_scan(
            temp_paths,
            "WINDOWS TEMP"
        )


    # ========================================================
    # PREFETCH SCAN
    # ========================================================

    def scan_prefetch(self):

        windows_prefetch = os.path.join(
            os.environ.get("SystemRoot", r"C:\Windows"),
            "Prefetch"
        )

        if not os.path.isdir(windows_prefetch):

            messagebox.showwarning(
                APP_NAME,
                "Windows Prefetch folder could not be accessed."
            )

            return

        self.start_scan(
            windows_prefetch,
            "WINDOWS PREFETCH"
        )


    # ========================================================
    # DOWNLOADS SCAN
    # ========================================================

    def scan_downloads(self):

        downloads = os.path.join(
            Path.home(),
            "Downloads"
        )

        if not os.path.isdir(downloads):

            messagebox.showwarning(
                APP_NAME,
                "Downloads folder was not found."
            )

            return

        self.start_scan(
            downloads,
            "DOWNLOADS"
        )


    # ========================================================
    # DESKTOP SCAN
    # ========================================================

    def scan_desktop(self):

        desktop = os.path.join(
            Path.home(),
            "Desktop"
        )

        if not os.path.isdir(desktop):

            messagebox.showwarning(
                APP_NAME,
                "Desktop folder was not found."
            )

            return

        self.start_scan(
            desktop,
            "DESKTOP"
        )


    # ========================================================
    # RESET COUNTERS
    # ========================================================

    def reset_counters(self):

        self.total_files = 0
        self.threats = 0
        self.skipped = 0

        self.update_counters()


    # ========================================================
    # START SCAN
    # ========================================================

    def start_scan(self, target, scan_name):

        if self.scanning:
            messagebox.showinfo(
                APP_NAME,
                "A scan is already running."
            )

            return

        self.scanning = True

        self.reset_counters()

        self.output.delete(
            "1.0",
            tk.END
        )

        self.set_buttons(False)

        self.status_label.config(
            text=f"Status: Scanning {scan_name}..."
        )

        thread = threading.Thread(
            target=self.scan_targets,
            args=(target, scan_name),
            daemon=True
        )

        thread.start()


    # ========================================================
    # SCAN TARGETS
    # ========================================================

    def scan_targets(self, target, scan_name):

        self.log("=" * 55)
        self.log(f"KULDEEP ANTIVIRUS - {scan_name}")
        self.log("=" * 55)
        self.log("")

        if isinstance(target, list):

            targets = target

        else:

            targets = [target]

        try:

            for folder in targets:

                if not os.path.isdir(folder):
                    continue

                self.log(f"Scanning: {folder}")
                self.log("")

                for root, dirs, files in os.walk(
                    folder,
                    topdown=True
                ):

                    for filename in files:

                        if not self.scanning:
                            return

                        file_path = Path(root) / filename

                        self.total_files += 1

                        result, file_hash = scan_file(
                            file_path
                        )

                        if result == "THREAT":

                            self.threats += 1

                            self.log(
                                f"[THREAT] {file_path}"
                            )

                            if file_hash:

                                self.log(
                                    f"          SHA256: {file_hash}"
                                )

                        elif result == "SKIPPED":

                            self.skipped += 1

                            self.log(
                                f"[SKIPPED] {file_path}"
                            )

                        else:

                            self.log(
                                f"[CLEAN] {file_path}"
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


    # ========================================================
    # UPDATE COUNTERS
    # ========================================================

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


    # ========================================================
    # ENABLE / DISABLE BUTTONS
    # ========================================================

    def set_buttons(self, enabled):

        state = tk.NORMAL if enabled else tk.DISABLED

        self.temp_button.config(
            state=state
        )

        self.prefetch_button.config(
            state=state
        )

        self.download_button.config(
            state=state
        )

        self.desktop_button.config(
            state=state
        )

        self.select_button.config(
            state=state
        )

        if self.selected_folder:

            self.scan_button.config(
                state=state
            )

        else:

            self.scan_button.config(
                state=tk.DISABLED
            )


    # ========================================================
    # SCAN FINISHED
    # ========================================================

    def scan_finished(self):

        self.scanning = False

        self.set_buttons(True)

        self.status_label.config(
            text="Status: Scan Complete"
        )

        self.log("")
        self.log("=" * 55)
        self.log("SCAN RESULT")
        self.log("=" * 55)
        self.log(
            f"Files scanned : {self.total_files}"
        )
        self.log(
            f"Threats found : {self.threats}"
        )
        self.log(
            f"Skipped       : {self.skipped}"
        )
        self.log("=" * 55)

        if self.threats > 0:

            messagebox.showwarning(
                APP_NAME,
                f"Scan complete!\n\n"
                f"Threats found: {self.threats}\n\n"
                f"Do NOT delete files automatically."
            )

        else:

            messagebox.showinfo(
                APP_NAME,
                "Scan complete!\n\n"
                "No matching signatures were found."
            )


# ============================================================
# START PROGRAM
# ============================================================

if __name__ == "__main__":

    root = tk.Tk()

    app = AntivirusApp(root)

    root.mainloop()
