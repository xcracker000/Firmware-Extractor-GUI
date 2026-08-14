#!/usr/bin/env python3
"""
Firmware Extractor - GUI
A Tkinter front-end that runs R0rt1z2/Firmware_extractor through WSL2.

This app requires WSL2 with a Linux distro configured (see setup_wsl.sh).
The extractor.sh script is executed inside WSL via `wsl.exe`.
"""

import os
import subprocess
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

TOOL = "extractor.sh"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


class FirmwareExtractorApp(tk.Tk):
    DEFAULT_WSL_DISTRO = ""

    SUPPORTED_FIRMWARES = [
        "A-only over-the-air update packages",
        "A/B over-the-air update packages",
        "Un-zipped packages (plain payload.bin)",
        "RAW image(s)",
        "Un-zipped packages (plain super.img)",
        "Samsung's archives (.tar.md5)",
        "Chunk image(s)",
        "QFIL packages",
        "Archive with image(s)",
        "OPPO's archives (.ozip)",
        "Sony's upgrade packages (.tft)",
        "ZTE update.zip",
        "KDDI's .bin",
        "Archive as binary (.bin)",
        "Unisoc's upgrade packages (.pac)",
        "Un-zipped packages (plain [...].pac)",
        "sign, along with auth DA, images ([...]-sign.img)",
        "Nokia's upgrade packages (.nb0)",
        "LG's update packages (.kdz)",
        "HTC's proprietary upgrade packages (RUU)",
        "Amlogic's upgrade packages",
        "Rockchip's upgrade packages",
    ]

    def __init__(self):
        super().__init__()
        self.title("Firmware Extractor - Dev by Rasheed")
        self.geometry("820x560")
        self.minsize(680, 480)

        self.firmware_var = tk.StringVar()
        self.outdir_var = tk.StringVar()

        self.process: subprocess.Popen | None = None

        self._build_ui()
        self._check_wsl()

    # ---------------- UI ----------------
    def _build_ui(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        self.notebook = ttk.Notebook(self)
        self.notebook.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)

        footer = tk.Label(
            self, text="Firmware Extractor  |  Developed by Rasheed",
            fg="#666", anchor="e", padx=10, pady=2,
        )
        footer.grid(row=1, column=0, sticky="ew")

        ex_tab = ttk.Frame(self.notebook)
        desc_tab = ttk.Frame(self.notebook)
        inst_tab = ttk.Frame(self.notebook)
        self.notebook.add(ex_tab, text="  Extractor  ")
        self.notebook.add(desc_tab, text="  Description  ")
        self.notebook.add(inst_tab, text="  Installation  ")

        self._build_extract_tab(ex_tab)
        self._build_desc_tab(desc_tab)
        self._build_install_tab(inst_tab)

    def _build_extract_tab(self, parent):
        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(3, weight=1)

        # Firmware row
        fw = tk.LabelFrame(parent, text="Firmware Archive", padx=8, pady=8)
        fw.grid(row=0, column=0, sticky="ew", padx=10, pady=6)
        fw.columnconfigure(1, weight=1)
        tk.Entry(fw, textvariable=self.firmware_var).grid(row=0, column=0, columnspan=2, sticky="ew", padx=4)
        tk.Button(fw, text="Browse...", command=self._pick_firmware).grid(row=0, column=2, padx=4)

        # Output dir row
        od = tk.LabelFrame(parent, text="Output Directory", padx=8, pady=8)
        od.grid(row=1, column=0, sticky="ew", padx=10, pady=6)
        od.columnconfigure(1, weight=1)
        tk.Entry(od, textvariable=self.outdir_var).grid(row=0, column=0, columnspan=2, sticky="ew", padx=4)
        tk.Button(od, text="Browse...", command=self._pick_outdir).grid(row=0, column=2, padx=4)

        # Actions
        actions = tk.Frame(parent)
        actions.grid(row=2, column=0, sticky="ew", padx=10, pady=6)
        self.run_btn = tk.Button(actions, text="Extract", command=self.start)
        self.run_btn.pack(side="left", padx=4)
        self.stop_btn = tk.Button(actions, text="Stop", command=self.stop, state="disabled")
        self.stop_btn.pack(side="left", padx=4)
        self.status = tk.Label(actions, text="Idle", fg="gray")
        self.status.pack(side="right", padx=4)

        # Log console
        logf = tk.LabelFrame(parent, text="Log", padx=8, pady=8)
        logf.grid(row=3, column=0, sticky="nsew", padx=10, pady=6)
        logf.columnconfigure(0, weight=1)
        logf.rowconfigure(0, weight=1)
        self.console = tk.Text(logf, state="disabled", wrap="word")
        self.console.grid(row=0, column=0, sticky="nsew")
        scroll = tk.Scrollbar(logf, command=self.console.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self.console.configure(yscrollcommand=scroll.set)
        self.console.tag_configure("info", foreground="#0a7a2a")
        self.console.tag_configure("warn", foreground="#b8860b")
        self.console.tag_configure("error", foreground="#d33")

    def _build_desc_tab(self, parent):
        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(0, weight=1)

        title = tk.Label(parent, text="Supported Firmware(s)",
                         font=("Segoe UI", 12, "bold"), anchor="w", pady=6)
        title.grid(row=0, column=0, sticky="ew", padx=12)

        text_widget = tk.Text(parent, state="disabled", wrap="word",
                              relief="flat", padx=10, pady=8)
        text_widget.grid(row=1, column=0, sticky="nsew")
        scroll = tk.Scrollbar(parent, command=text_widget.yview)
        scroll.grid(row=1, column=1, sticky="ns")
        text_widget.configure(yscrollcommand=scroll.set)

        text_widget.tag_configure("bullet", lmargin1=16, lmargin2=16, foreground="#333")
        text_widget.configure(state="normal")
        for item in self.SUPPORTED_FIRMWARES:
            text_widget.insert("end", "  •  " + item + "\n", "bullet")
        text_widget.configure(state="disabled")

    def _build_install_tab(self, parent):
        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(2, weight=1)

        steps = tk.Label(
            parent, justify="left", anchor="nw", padx=12, pady=8, wraplength=680,
            text=(
                "Installation steps\n"
                "1. Install WSL2 + Ubuntu:  (PowerShell as Administrator)\n"
                "      wsl --install\n"
                "2. Restart Windows, then set a Linux username/password when WSL opens.\n"
                "3. Click \"Run Setup\" below (or run setup_wsl.bat) to install the\n"
                "   required Linux tools (7z, brotli, lz4, python3, ...).\n"
                "4. Click \"Check Tools\" to confirm everything is ready, then use the\n"
                "   Extractor tab."
            ),
        )
        steps.grid(row=0, column=0, columnspan=2, sticky="ew")

        btns = tk.Frame(parent)
        btns.grid(row=1, column=0, sticky="w", padx=12, pady=4)
        tk.Button(btns, text="Check Tools", command=self._check_tools).pack(side="left", padx=4)
        tk.Button(btns, text="Run Setup (setup_wsl.bat)",
                  command=self._launch_setup).pack(side="left", padx=4)

        self.install_console = tk.Text(parent, state="disabled", wrap="word", height=12)
        self.install_console.grid(row=2, column=0, sticky="nsew", padx=12, pady=6)
        scroll = tk.Scrollbar(parent, command=self.install_console.yview)
        scroll.grid(row=2, column=1, sticky="ns")
        self.install_console.configure(yscrollcommand=scroll.set)
        self.install_console.tag_configure("ok", foreground="#0a7a2a")
        self.install_console.tag_configure("bad", foreground="#d33")

    # ---------------- Actions ----------------
    def _pick_firmware(self):
        path = filedialog.askopenfilename(
            title="Select firmware archive",
            filetypes=[("Firmware archives", "*"),
                       ("ZIP", "*.zip"), ("OPPO ozip", "*.ozip"),
                       ("KDZ", "*.kdz"), ("All files", "*.*")],
        )
        if path:
            self.firmware_var.set(path)

    def _pick_outdir(self):
        path = filedialog.askdirectory(title="Select output directory")
        if path:
            self.outdir_var.set(path)

    def _log(self, text, tag=None):
        self.console.configure(state="normal")
        if tag:
            self.console.insert("end", text + "\n", tag)
        else:
            self.console.insert("end", text + "\n")
        self.console.see("end")
        self.console.configure(state="disabled")

# ---------------- WSL ----------------
    def _check_wsl(self):
        try:
            subprocess.run(["wsl.exe", "true"], check=True, capture_output=True)
        except (FileNotFoundError, subprocess.CalledProcessError):
            self._log("WSL2 not available. Run `wsl --install` and set up a distro.", "error")
            self.run_btn.configure(state="disabled")

    def _write_check_script(self, content):
        """Write an LF shell script next to the GUI and return its WSL path."""
        runner = os.path.join(SCRIPT_DIR, "run_check_tmp.sh")
        with open(runner, "w", newline="\n") as f:
            f.write(content)
        return runner

    def _check_tools(self):
        if not hasattr(self, "install_console"):
            return
        self.install_console.configure(state="normal")
        self.install_console.delete("1.0", "end")
        self.install_console.configure(state="disabled")
        threading.Thread(target=self._check_tools_worker, daemon=True).start()

    def _check_tools_worker(self):
        script = (
            "#!/usr/bin/env bash\n"
            "for t in 7z brotli lz4 python3 pip unzip zip gawk git curl rename protoc unrar; do\n"
            "  if command -v \"$t\" >/dev/null 2>&1; then\n"
            "    echo \"OK   $t -> $(command -v \"$t\")\"\n"
            "  else\n"
            "    echo \"MISS $t\"\n"
            "  fi\n"
            "done\n"
        )
        runner = self._write_check_script(script)
        try:
            r = subprocess.run(
                ["wsl.exe", "bash", self._to_wsl_path(runner)],
                capture_output=True, text=True, timeout=120,
            )
            for raw in (r.stdout + r.stderr).splitlines():
                line = raw.strip()
                if not line:
                    continue
                ok = line.startswith("OK")
                self.install_console.configure(state="normal")
                self.install_console.insert("end", line + "\n", "ok" if ok else "bad")
                self.install_console.see("end")
                self.install_console.configure(state="disabled")
        except Exception as exc:
            self.install_console.configure(state="normal")
            self.install_console.insert("end", "ERROR: {}\n".format(exc), "bad")
            self.install_console.configure(state="disabled")
        finally:
            self._cleanup_check_script()

    def _cleanup_check_script(self):
        runner = os.path.join(SCRIPT_DIR, "run_check_tmp.sh")
        if os.path.isfile(runner):
            try:
                os.remove(runner)
            except OSError:
                pass

    def _launch_setup(self):
        bat = os.path.join(SCRIPT_DIR, "setup_wsl.bat")
        if not os.path.isfile(bat):
            if hasattr(self, "install_console"):
                self.install_console.configure(state="normal")
                self.install_console.insert("end", "setup_wsl.bat not found.\n", "bad")
                self.install_console.configure(state="disabled")
            return
        subprocess.Popen(["cmd.exe", "/c", "start", "", bat])

    def _find_tool(self):
        """Locate extractor.sh (project root or repo/ checkout)."""
        for base in (SCRIPT_DIR, os.path.join(SCRIPT_DIR, "repo")):
            tool = os.path.join(base, TOOL)
            if os.path.isfile(tool):
                return tool
        return None

    @staticmethod
    def _shq(s):
        """Single-quote a string for a POSIX shell."""
        return "'" + s.replace("'", "'\\''") + "'"

    @staticmethod
    def _ensure_lf(path):
        """Rewrite a script with LF endings so bash doesn't trip on CR."""
        with open(path, "rb") as f:
            data = f.read()
        if b"\r\n" in data:
            with open(path, "wb") as f:
                f.write(data.replace(b"\r\n", b"\n"))
            return True
        return False

    def _write_runner(self, script_u, fw_u, out_u):
        """Write a small runner script (LF only) so no paths/quoting must
        survive wsl.exe's command-line re-parsing."""
        runner = os.path.join(SCRIPT_DIR, "run_extract_tmp.sh")
        content = (
            "#!/usr/bin/env bash\n"
            + "exec bash {0} {1} {2}\n".format(
                self._shq(script_u), self._shq(fw_u), self._shq(out_u)
            )
        )
        with open(runner, "w", newline="\n") as f:
            f.write(content)
        return runner

    def _to_wsl_path(self, win_path):
        """Convert a Windows path to a /mnt/<drive>/... path without wslpath."""
        norm = os.path.normpath(win_path)
        drive, tail = os.path.splitdrive(norm)
        tail = tail.replace("\\", "/").lstrip("/")
        if drive:
            return "/mnt/{}/{}".format(drive[0].lower(), tail)
        return "/" + tail if tail else "/"

    # ---------------- Execution ----------------
    def start(self):
        fw = self.firmware_var.get().strip()
        if not fw or not os.path.isfile(fw):
            messagebox.showerror("Error", "Please select a valid firmware archive.")
            return
        out = self.outdir_var.get().strip() or os.path.join(os.path.dirname(fw), "out")
        self.out_dir = out

        tool = self._find_tool()
        if not tool:
            messagebox.showerror(
                "Error",
                f"Could not find '{TOOL}'. Make sure this app sits next to the "
                "Firmware_extractor checkout (or its 'repo/' folder).",
            )
            return

        self.run_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.status.configure(text="Extracting...", fg="#0a7a2a")
        self._log("=" * 60)
        self._log(f"Using WSL2 to run {TOOL}...")

        threading.Thread(target=self._run_extract, args=(fw, out), daemon=True).start()

    def stop(self):
        if self.process and self.process.poll() is None:
            self.process.kill()
            self._log("Terminated by user.", "warn")

    def _run_extract(self, fw, out):
        try:
            tool = self._find_tool()
            self._ensure_lf(tool)
            fw_u = self._to_wsl_path(fw)
            out_u = self._to_wsl_path(out)
            script_u = self._to_wsl_path(tool)

            runner_u = self._to_wsl_path(self._write_runner(script_u, fw_u, out_u))
            cmd = ["wsl.exe"]
            if self.DEFAULT_WSL_DISTRO:
                cmd += ["-d", self.DEFAULT_WSL_DISTRO]
            cmd += ["bash", runner_u]

            self._log(f"$ {' '.join(cmd)}")
            proc = subprocess.Popen(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, bufsize=1,
            )
            self.process = proc
            out_stream = proc.stdout
            assert out_stream is not None
            for line in out_stream:
                self.after(0, self._emit, line.rstrip())
            code = proc.wait()
            self._cleanup_runner()
            self.after(0, self._finish, code)
        except Exception as exc:
            self._cleanup_runner()
            self.after(0, self._fatal, str(exc))

    def _cleanup_runner(self):
        runner = os.path.join(SCRIPT_DIR, "run_extract_tmp.sh")
        if os.path.isfile(runner):
            try:
                os.remove(runner)
            except OSError:
                pass

    def _emit(self, line):
        tag = None
        low = line.lower()
        if "fatal" in low:
            tag = "error"
        elif "error" in low:
            tag = "error"
        elif "warn" in low:
            tag = "warn"
        self._log(line, tag)

    def _finish(self, code):
        self.run_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        if code == 0:
            if not self._has_output():
                self.status.configure(text="No images extracted", fg="#b8860b")
                self._log(
                    "Finished, but no images were found in the output folder.\n"
                    "This file type is likely not supported — see the "
                    "'Description' tab for the supported formats.",
                    "warn",
                )
            else:
                self.status.configure(text="Done", fg="green")
                self._log("Finished successfully.", "info")
        else:
            self.status.configure(text=f"Failed (exit {code})", fg="#d33")
            self._log(f"Process exited with code {code}.", "error")

    def _has_output(self):
        out = getattr(self, "out_dir", None)
        if not out or not os.path.isdir(out):
            return False
        for root, _dirs, files in os.walk(out):
            for f in files:
                if f.lower().endswith((".img", ".bin", ".mbn", ".xml")):
                    return True
        return False

    def _fatal(self, msg):
        self.run_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        self.status.configure(text="Failed", fg="#d33")
        self._log(msg, "error")
        messagebox.showerror("Error", msg)


if __name__ == "__main__":
    app = FirmwareExtractorApp()
    app.mainloop()