# Firmware Extractor GUI

> **Developed by Rasheed**

A simple Tkinter GUI for [R0rt1z2/Firmware_extractor](https://github.com/R0rt1z2/Firmware_extractor).
The GUI lets you pick a firmware archive, choose an output folder, and run the
extraction inside **WSL2** (where all the required Linux tools live). Output and
warnings are streamed to an in-app log.

**Download the portable Windows EXE from the [Releases](https://github.com/xcracker000/Firmware-Extractor-GUI/releases) page.**

## Requirements

- Windows 10/11 with **WSL2** installed and an Ubuntu distro set up
  (`wsl --install`).
- Python 3 with Tkinter (bundled with the standard Windows installer).

## Setup

1. Clone this repo (submodules included so the `tools/` binaries existing):

   ```
   git clone https://github.com/R0rt1z2/Firmware_extractor.git
   ```

2. Run WSL once to set up the distro (first time may take a while):

   ```powershell
   wsl --install -d Ubuntu
   wsl -d Ubuntu
   ```

3. Install the Linux dependencies **inside WSL**:

   ```powershell
   wsl -d Ubuntu bash setup_wsl.sh
   ```

   This installs `7z`, `brotli`, `lz4`, Python libraries, etc. The prebuilt tools
   (`simg2img`, `lpunpack`, `sdat2img`, ...) are already committed under `tools/`.
   `oppo_ozip_decrypt` is cloned automatically by `extractor.sh` on first run.

## Usage

Double-click `run_gui.bat`, or run:

```powershell
python firmware_gui.py
```

1. **Firmware Archive** – Browse to your firmware (`.zip`, `.ozip`, `.kdz`, ...).
2. **Output Directory** – Choose where extracted images go (defaults to `out/` next to the firmware).
3. Click **Extract**. The app converts your Windows paths to WSL paths and runs:

   ```
   wsl bash extractor.sh <firmware> <output>
   ```

4. Watch the live log. **Stop** kills the running WSL process.

## Notes

- To target a specific WSL distro, set `DEFAULT_WSL_DISTRO` in `firmware_gui.py`
  (empty = default distro).
- The GUI only supports the **extractor** workflow. The `patcher.sh` (A/B OTA
  patching) is not wired into the GUI yet.