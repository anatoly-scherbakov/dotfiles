#!/usr/bin/env bash
# Report system copies that `./install-keyboard` installed and that no longer
# match the repository, and copies that the running Xorg has not loaded. Exits 0
# so that a stale copy does not stop `./install`.
set -euo pipefail

repo_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
system_root="${KEYBOARD_SYSTEM_ROOT:-}"

pairs=(
  "xkb/yeti:/usr/share/X11/xkb/symbols/yeti"
  "xkb/90-yeti-keyboard.conf:/etc/X11/xorg.conf.d/90-yeti-keyboard.conf"
  "udev/70-hid-devices.rules:/etc/udev/rules.d/70-hid-devices.rules"
)

stale=0
for pair in "${pairs[@]}"; do
  source="$repo_dir/${pair%%:*}"
  destination="$system_root${pair#*:}"
  if [[ ! -e "$destination" ]]; then
    echo "Missing: $destination"
    stale=1
  elif ! cmp -s "$source" "$destination"; then
    echo "Outdated: $destination differs from ${pair%%:*}"
    stale=1
  fi
done

if (( stale )); then
  echo "Run ./install-keyboard to update the system keyboard files."
fi

# Xorg reads its configuration at startup and caches the compiled map, so a
# keyboard that reconnects gets the map from before a later installation.
xorg_started="${KEYBOARD_XORG_STARTED:-}"
if [[ -z "$xorg_started" && "${XDG_SESSION_TYPE:-}" != wayland \
  && "${DISPLAY:-}" =~ ^:([0-9]+) ]]; then
  # Xorg creates the socket of its display at startup.
  xorg_started="$(stat -c %Y "/tmp/.X11-unix/X${BASH_REMATCH[1]}" 2>/dev/null || true)"
fi

if [[ -n "$xorg_started" ]]; then
  for pair in "${pairs[@]}"; do
    destination="$system_root${pair#*:}"
    [[ "${pair#*:}" == */X11/* && -e "$destination" ]] || continue
    if (( $(stat -c %Y "$destination") > xorg_started )); then
      echo "Not loaded: $destination is newer than the running Xorg"
      echo "Restart the graphical session, or reconnected keyboards get the old map."
      break
    fi
  done
fi
