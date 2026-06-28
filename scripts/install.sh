#!/usr/bin/env bash
set -euo pipefail

# ──────────────────────────────────────────────────────────────
# install.sh — Install API PenTest Suite to $HOME/.local/bin
# ──────────────────────────────────────────────────────────────

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
SRC="$PROJECT_DIR/src/api_pentest.py"
INSTALL_DIR="${1:-$HOME/.local/bin}"
INSTALL_PATH="$INSTALL_DIR/api_pentest"

echo "  API PenTest Suite — Installation"
echo "  Source : $SRC"
echo "  Target : $INSTALL_PATH"
echo

# Verify source exists
if [ ! -f "$SRC" ]; then
    echo "ERROR: Source file not found: $SRC" >&2
    exit 1
fi

# Verify Python is available
if ! command -v python3 >/dev/null 2>&1; then
    echo "ERROR: python3 is required but not found in PATH" >&2
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
REQUIRED_VERSION="3.9"
if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo "ERROR: Python $REQUIRED_VERSION or later is required (found $PYTHON_VERSION)" >&2
    exit 1
fi

# Create install directory
mkdir -p "$INSTALL_DIR"

# Copy binary
cp "$SRC" "$INSTALL_PATH"
chmod +x "$INSTALL_PATH"

# Optionally create uninstall script
UNINSTALL_PATH="$INSTALL_DIR/uninstall_api_pentest.sh"
cat > "$UNINSTALL_PATH" <<EOF
#!/usr/bin/env bash
rm -f "$INSTALL_PATH"
rm -f "\$0"
echo "Uninstalled api_pentest from $INSTALL_DIR"
EOF
chmod +x "$UNINSTALL_PATH"

echo "  [OK] Installed to: $INSTALL_PATH"
echo "  [OK] Uninstaller : $UNINSTALL_PATH"
echo
echo "  Add to PATH if needed:"
echo "    export PATH=\"$INSTALL_DIR:\$PATH\""
echo
echo "  Test installation:"
echo "    $INSTALL_PATH --help"
