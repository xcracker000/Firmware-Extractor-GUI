#!/usr/bin/env bash
#
# setup_wsl.sh
# Installs all packages required to run Firmware_extractor inside an Ubuntu WSL2 distro.
#
#   Usage:
#   From Windows PowerShell:   setup_wsl.bat
#   From inside WSL:           bash setup_wsl.sh
#

echo "==> Updating package lists..."
sudo apt-get update || { echo "WARNING: apt-get update failed (network?)."; }

pkg_installed() {
    dpkg -s "$1" >/dev/null 2>&1
}

pkg_available() {
    apt-cache show "$1" >/dev/null 2>&1
}

install() {
    # Try a list of candidate package names, picks the first available one.
    for p in "$@"; do
        if pkg_available "$p"; then
            echo "  installing $p"
            sudo apt-get install -y "$p"
            return 0
        fi
    done
    echo "  WARNING: none of [$*] is available; skipping."
    return 1
}

echo "==> Installing system packages..."
install 7zip p7zip-full p7zip
install unzip
install zip
install xz-utils liblzma-dev
install brotli
install lz4 liblz4-tool
install python3 python-is-python3
install python3-pip python-pip
install gawk
install git
install curl
install rename
install cabextract
install unrar unrar-free
install sharutils
install mpack
install uudeview
install arj
install unace
install p7zip-rar rar
install protobuf-compiler protobuf-c-compiler

# lz4 CLI ships with liblz4-tool on older releases.
if ! command -v lz4 >/dev/null 2>&1; then
    sudo apt-get install -y liblz4-tool 2>/dev/null || true
fi

if ! command -v 7z >/dev/null 2>&1; then
    echo "WARNING: '7z' still not found."
fi

echo "==> Installing Python packages (best effort)..."
# backports.lzma/pycrypto are legacy (require a C toolchain); pycryptodome
# and protobuf are what the extractor's Python tools actually need.
python3 -m pip install --break-system-packages --no-cache-dir \
    protobuf pycryptodome

echo "==> Firmware_extractor dependencies installed."
echo "    The prebuilt tools in 'tools/' (simg2img, lpunpack, etc.) are already"
echo "    included in this repo; oppo_ozip_decrypt is cloned automatically by"
echo "    extractor.sh on first run."

echo "==> Done."