---
layout: default
title: Show the dashboard on a monitor
type: how-to
section: sorter
slug: sorter-show-on-a-monitor
kicker: SorterOS - Operate
author: dognobs
audience: self-hosting operator
applies_to: sorteros v4.x
last_verified: 2026-12-15
lede: Plug a monitor into the Orange Pi and have it show the dashboard by itself at every boot, fullscreen, with no keyboard or mouse.
permalink: /sorter/show-on-a-monitor/
warning: >-
  **Tested on one machine:** an Orange Pi 5 (8 GB) and a 1024x600 HDMI monitor.
  Other boards and monitors are not checked.
tools_needed:
  - A monitor and an HDMI cable
  - A computer to log in over SSH
---

The SorterOS image has no desktop and no browser, so a monitor on the Orange Pi shows boot text and nothing else. This page adds a small display service that opens the dashboard fullscreen when the machine starts. After it, the monitor is an information screen: you cannot click anything on it, so use the dashboard from another device. If a mouse is plugged in, moving it brings the browser's address bar back at the top, until the mouse stops.

Plug the monitor in before you start, then [log in over SSH]({{ '/sorter/ssh/' | relative_url }}) and run each command in order.

## 1. Install the packages

```bash
sudo apt update
sudo apt install -y cage epiphany-browser seatd xwayland xdotool dbus
sudo systemctl enable --now seatd
```

`cage` shows one program fullscreen without a desktop. `epiphany-browser` is the browser, and `xdotool` presses the fullscreen key for you.

## 2. Find the monitor's graphics device

```bash
grep -l '^connected' /sys/class/drm/card*-HDMI*/status
```

The path starts with `card0` or `card1`. Use that name in step 4. The rest of this page says `card0`.

## 3. Write the browser launcher

```bash
sudo tee /usr/local/bin/sorter-kiosk-browser >/dev/null <<'EOF'
#!/bin/sh
export GDK_BACKEND=x11
dbus-run-session -- sh -c '
gsettings set org.gnome.Epiphany.web default-zoom-level 0.9 || true
epiphany-browser --private-instance http://localhost/ &
pid=$!
sleep 20
xdotool key F11 || true
wait $pid
'
EOF
sudo chmod +x /usr/local/bin/sorter-kiosk-browser
```

It opens `http://localhost/` at 90% zoom, then goes fullscreen 20 seconds later. Change `0.9` for a different zoom (`1.0` is normal size).

## 4. Write the service

```bash
sudo tee /etc/systemd/system/sorter-kiosk.service >/dev/null <<'EOF'
[Unit]
Description=Sorter dashboard on the attached monitor
After=seatd.service sorter-backend-dev.service getty@tty1.service
Wants=seatd.service
Conflicts=getty@tty1.service

[Service]
User=orangepi
RuntimeDirectory=kiosk
RuntimeDirectoryMode=0700
Environment=XDG_RUNTIME_DIR=/run/kiosk
Environment=LIBSEAT_BACKEND=seatd
Environment=WLR_BACKENDS=drm,libinput
Environment=WLR_LIBINPUT_NO_DEVICES=1
Environment=WLR_DRM_DEVICES=/dev/dri/card0
Environment=WLR_RENDERER=pixman
Environment=WLR_NO_HARDWARE_CURSORS=1
Environment=WEBKIT_DISABLE_COMPOSITING_MODE=1
ExecStartPre=/bin/sleep 20
ExecStart=/usr/bin/cage -- /usr/local/bin/sorter-kiosk-browser
TimeoutStopSec=10
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF
```

If step 2 said `card1`, change `card0` in the `WLR_DRM_DEVICES` line.

## 5. Start it

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now sorter-kiosk
```

The dashboard appears on the monitor in about a minute. Then run `sudo reboot` and check that it comes back by itself.

## The finished result

The monitor shows the dashboard after every boot.

<figure class="single-figure">
  <img class="doc-figure" src="https://assets.basically.website/sorter-docs/sorteros-kiosk-monitor-dashboard-w1600-281fc61dd9a9.jpg" alt="A small monitor beside a Sorter V2 machine showing the dashboard: camera views on the left and the list of recent pieces on the right">
  <figcaption>The dashboard on the monitor after a boot. <cite>Photo: Andy.</cite></figcaption>
</figure>

## If it does not work

- **The screen stays on boot text.** Run `journalctl -u sorter-kiosk -n 20 --no-pager`. A `cage` error about the display usually means the wrong `card0` or `card1` in step 4.
- **The dashboard is on screen but not fullscreen.** The fullscreen key was pressed before the browser opened. Raise `sleep 20` in the launcher.
- **The screen is the wrong size.** The monitor uses the first mode it lists, its preferred one: `cat /sys/class/drm/card0-HDMI-A-1/modes`. Lower the zoom instead of changing the resolution.
- **Remove it.** `sudo systemctl disable --now sorter-kiosk`.
