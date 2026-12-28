# Anatoly Scherbakov's dotfiles

## Goal

The same Linux workflow problem should rarely happen twice.

This repository turns repeated workstation, development, and agent-workflow
friction into durable configuration, automation, or guidance. Once a problem is
understood, future encounters should be prevented, shortened, or made routine.

## Features

This repo contains my personal settings and configurations for a number of software tools I am regularly using. For example:

* Custom `xkb` setup for Microsoft Natural 4000 keyboard. It helps me typing special characters like ⇔, ∨, ∧, ∪, ∩, ∀, ∃, × and quite a few others.
* Custom `XCompose` setup which allows to input more characters like ⇒, ≠, →, α, ψ.
* Custom key bindings for `i3` window manager which make using it more intuitive for my humble self. Plus, config for IntelliJ IDEA and its sister products to help it work under i3 properly.
* [organize](https://github.com/tfeldmann/organize) configuration to put my stuff into a resemblance of order.
* User-space AI assistant skills, linked into Claude Code, Codex, and Gemini CLI.

Forking this config is pointless because your preferences are going to be very different from mine. But you might be interested to copy-paste something. Enjoy!

## Prose linting

Check a Markdown draft against the reusable 50-word paragraph limit:

```shell
lint-prose draft.md
cat draft.md | lint-prose
```

Run these commands from any directory. Paragraphs of exactly 50 words pass;
longer paragraphs produce an error and exit status 1. Wrapped source lines
remain one paragraph. Blockquotes and list items are checked separately.

Install [Vale](https://docs.vale.sh/topics/installation) 3.21 or later, then
run `./install --only link` to make `lint-prose` available in `~/bin`.

The configuration lives in `vale/vale.ini`, with the limit in
`vale/styles/Prose/ParagraphLength.yml`. It uses Vale's built-in word count,
which excludes code and link destinations. The wrapper selects this
configuration explicitly, so it works across projects.

## Hardware setup

### System XKB map

`./install` applies the custom XKB map to the current X session. Xorg needs a
system copy to apply the same map when a keyboard is reconnected, as happens
when switching a KVM. Install that copy and its hotplug configuration once on
each machine:

```shell
./install-keyboard
```

The command runs Dotbot as the current user and uses `sudo install` only for
the files under `/usr/share/X11/xkb` and `/etc/X11/xorg.conf.d`. It is safe to
rerun after changing the map; `./install` reports system copies that are
missing or outdated. Restart the graphical session after the first
installation so Xorg loads the new input class.

### SDINNOVATION SIDE-KEYBOARD

To configure the keyboards through the WebHID configurator at
https://www.sdcx-tech.com/, install the udev rules once after a fresh OS
installation:

```shell
sudo cp udev/70-sdinnovation-keyboard.rules /etc/udev/rules.d/
sudo udevadm control --reload-rules && sudo udevadm trigger
```

The rules match the `SDINNOVATION` USB manufacturer string, so they cover
different product and firmware IDs. They grant access to the active desktop
session through udev's `uaccess` mechanism.

### Keychron keyboards

To configure Keychron keyboards at https://launcher.keychron.com/, install the
udev rule once after a fresh OS installation, then reconnect the keyboard:

```shell
sudo install -m 0644 udev/70-keychron-keyboard.rules /etc/udev/rules.d/
sudo udevadm control --reload-rules
```

Without the rule, Chrome lists the keyboard in its device dialog but cannot
open it. The rule matches the Keychron USB vendor ID `3434`.

### Intel AX201 Bluetooth passthrough to the win11 VM

The internal Intel AX201 Bluetooth (`8087:0026`) is passed through to the
`win11` libvirt VM. Two host-side settings keep it stable:

- `/etc/modprobe.d/vm-bluetooth-passthrough.conf` (`install btusb /bin/true`)
  stops the host `btusb` driver from racing qemu for the adapter.
- The udev rule below disables host USB autosuspend for the adapter; without
  it, an idle autosuspend/resume cycle resets the radio and wedges it in the
  guest (Windows shows the adapter present but with no Bluetooth). Install it
  once after a fresh OS installation:

```shell
sudo cp udev/72-intel-bt-passthrough.rules /etc/udev/rules.d/
sudo udevadm control --reload-rules
sudo udevadm trigger --action=add --subsystem-match=usb \
    --attr-match=idVendor=8087 --attr-match=idProduct=0026
```

Scope the `trigger` to the adapter as shown. A bare
`udevadm trigger --action=add` re-emits add events for *every* device,
which re-adds input and DRM devices and restarts the graphical session.

If the adapter still goes dead after a device reset (visible as
`usb 3-14: reset ...` in `dmesg`), re-establish the passthrough live — no root
needed — with a vendor/product-only hostdev XML:

```shell
virsh detach-device win11 bt-hostdev.xml --live
virsh attach-device win11 bt-hostdev.xml --live
```

## systemd OOM policy

Ubuntu monitors the entire `user@.service` for sustained memory pressure.
When `systemd-oomd` selects its `init.scope`, systemd stops the user manager
and every process in the graphical session. The drop-ins in `systemd/` move
pressure monitoring to `app.slice`, where the kill candidate is a descendant
application scope such as a browser.

`./install` links the per-user drop-in. Install the system override for the
current user's service instance, then reload both managers:

```shell
sudo install -D -m 0644 \
  systemd/system/user@.service.d/20-oomd-app-slice.conf \
  "/etc/systemd/system/user@$(id -u).service.d/20-oomd-app-slice.conf"
sudo systemctl daemon-reload
systemctl --user daemon-reload
```

`oomctl dump` should list the user's `app.slice` with a 50% memory-pressure
limit and should not list the enclosing `user@<uid>.service`.

## Prerequisites

```shell script
xargs -a requirements.apt.txt sudo apt install -y
sudo pip3 install -r requirements.txt
```

## Installation

```shell script
./install
```
