---
layout: default
title: Wi-Fi on the Orange Pi 5
type: troubleshooting
audience: operator
slug: sorter-wifi
kicker: SorterOS — Operate
lede: Use Ethernet if you can. The AP6275P Wi-Fi module can stop passing large packets under steady traffic, and the sorter software now resets it when that happens.
permalink: /sorter/wifi/
---

**Prefer Ethernet.** A cable to your router, or to a mesh satellite's Ethernet port, avoids the problem below entirely.

## What goes wrong

The AP6275P, the M.2 Wi-Fi module for the [Orange Pi 5]({{ '/hardware/orange-pi-5/' | relative_url }}#wifi), can get stuck under the steady traffic a sorting machine makes. Small packets still get through, so the machine looks connected, but every packet near full size is lost:

<ul class="bulleted-list">
  <li>Piece identifications time out.</li>
  <li>The UI loads partly, or not at all.</li>
  <li>SSH connects, then hangs.</li>
</ul>

It stays that way until the chip is reset. The cause is the module's firmware, not your router, your signal or your settings. Every Orange Pi image ships the same firmware, and no version without the problem is known.

## What the machine does about it

The sorter software watches for it. Once a minute it pings your router with a full-size packet. When those fail while small ones still pass, it reconnects to the network, and if that does not clear it, it restarts the Wi-Fi chip, which takes about 12 seconds. The machine does not reboot.

**Settings**, then **Networking**, then **Wi-Fi watchdog** under the Wi-Fi panel shows whether it is on and how many resets it has made. It runs only on an Orange Pi 5 with the AP6275P, while the machine is online over Wi-Fi. On Ethernet it stays idle, and on any other machine it is off and changes nothing.

## What to check

<ol class="numbered-steps">
  <li>Look at <strong>Wi-Fi watchdog</strong> in Settings, Networking. If it says <strong>Off</strong>, the line after it says why. A machine installed by hand under a normal user, rather than from the SorterOS image, cannot reset its Wi-Fi.</li>
  <li>Test for the fault from another computer on the same network, with the machine's address. Small pings pass and these fail while it is stuck:
    <ul class="bulleted-list">
      <li>Windows: <code>ping -f -l 1472 ADDRESS</code></li>
      <li>macOS: <code>ping -D -s 1472 ADDRESS</code></li>
      <li>Linux: <code>ping -M do -s 1472 ADDRESS</code></li>
    </ul>
  </li>
  <li>Check that both antenna leads are clipped onto the module. A loose lead weakens the link, though it does not cause this fault.</li>
  <li>If the watchdog resets often, or the problem stays after a reset, use Ethernet, or a USB Wi-Fi adapter with a Linux driver, instead of the module.</li>
</ol>

How to join a network is in [Networking]({{ '/sorter/networking/' | relative_url }}#join-a-wi-fi-network).
