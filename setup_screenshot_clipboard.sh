#!/bin/bash
# One-time setup: point macOS screenshots at ~/Temp_images.
# Re-run any time you want to re-apply the setting.

set -euo pipefail

TARGET="$HOME/Temp_images"
mkdir -p "$TARGET"

echo "→ Setting macOS screenshot save location to $TARGET"
defaults write com.apple.screencapture location -string "$TARGET"
defaults write com.apple.screencapture type    -string "png"
killall SystemUIServer

echo
echo "✓ Done."
echo "  Take a screenshot with  Shift+Cmd+4  (or Shift+Cmd+3)."
echo "  It will land in:        $TARGET"
echo
echo "Next: install Hammerspoon (one time):"
echo "  1. Download from https://www.hammerspoon.org/"
echo "  2. Move Hammerspoon.app to /Applications and launch it."
echo "  3. Grant Accessibility permission when prompted."
echo "  4. The config is already at ~/.hammerspoon/init.lua — click"
echo "     Hammerspoon menu → Reload Config (or just relaunch the app)."
echo
echo "Hotkeys after Hammerspoon is running:"
echo "  Cmd + V         → pastes the screenshot IMAGE"
echo "  Cmd + Shift + V → pastes the screenshot FILE PATH"
