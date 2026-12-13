---
layout: default
title: Orange Pi 5
type: reference
section: hardware
slug: hardware-orange-pi-5
kicker: Parts — Orange Pi 5
lede: The Orange Pi 5 is the primary compute platform for Sorter. This page covers hardware selection, memory and storage requirements, and WiFi adapter options.
permalink: /hardware/orange-pi-5/
author: spencer
audience: self-builder
applies_to: hardware-v2
last_verified: 2026-05-19
---

<div class="notice">
  <strong>Main compute platform</strong>
  <p>The Orange Pi 5 is the required compute board for Sorter. The SorterOS image is built on top of the official Ubuntu image provided by Orange Pi for this board.</p>
</div>

The Orange Pi 5 is installed and wired during [Electronics assembly]({{ '/hardware/electronics/installation/orange-pi-mount/' | relative_url }}), where it connects to the Pico controllers and cameras; this page only covers selecting and configuring the board itself.

<figure class="single-figure">
  <img class="doc-figure" src="/assets/pi5-01.png" alt="Orange Pi 5 single-board computer">
  <figcaption><cite>Manufacturer photo (orangepi.org), not a Basically photo.</cite></figcaption>
</figure>

## Why the Orange Pi 5

The core reason Sorter requires the Orange Pi 5 is its **Rockchip RK3588S SoC**, which includes a dedicated neural processing unit (NPU). The NPU is what makes real-time piece classification practical:

- Over **30 fps per camera** for YOLO-based piece detection
- Over **100 fps total** across all three camera feeds simultaneously

Measured running three sustained NPU inference workers in parallel, one per camera; see [Object Detection Research]({{ '/lab/object-detection/' | relative_url }}) for the full benchmark data.

No other single-board computer at this price point sustains that inference throughput with the NPU required by the detection pipeline.

## Orange Pi 5 or 5 Pro

**Build with the Orange Pi 5.** It is the default and the supported board. The Orange Pi 5 Pro, Max and Ultra are variants that are not supported for now.

They have the same RK3588S chip and NPU, but the 5 Pro is a smaller board with a different mounting hole pattern, so it needs its own printed housing (the [housing page]({{ '/hardware/electronics/installation/orange-pi-mount/' | relative_url }}) covers both). The differences if you go that way anyway:

- **Orange Pi 5.** The [SorterOS image]({{ '/sorter/installation/sorter-os/' | relative_url }}) is built for it: flash the card and set up WiFi from your phone. It has no WiFi or Bluetooth on the board, so you add an M.2 module (see below), a USB adapter, or use Ethernet.
- **Orange Pi 5 Pro, Max or Ultra.** WiFi and Bluetooth are on the board. There is no released SorterOS image for it. A Pro image has been developed ([pull request #1028](https://github.com/basicallysource/sorter-v2/pull/1028), tracked in [issue #840](https://github.com/basicallysource/sorter-v2/issues/840)), but it is not supported at this time. Otherwise you flash Orange Pi's own Ubuntu image and run the [generic installer]({{ '/sorter/installation/linux-generic/' | relative_url }}), and the project does not support that setup either. The Pro housing holds one antenna instead of two. The Max and Ultra fit has not been checked on a build.

Either board needs 8 GB of memory. WiFi is optional on both: a cable to your router works. Sorter does not use Bluetooth.

Prices move often. Compare the board and any WiFi module in the [parts calculator](https://parts-calculator.basically.website) rather than from this page.

## Recommended configuration

| Component | Requirement |
|-----------|-------------|
| Memory | 8 GB+ |
| Storage | 32 GB+ SD card, a name-brand high-endurance one (Samsung PRO Endurance, SanDisk High Endurance or similar) |

The 4 GB variant is not supported — the backend, inference workers, and OS together exceed its available memory.

## WiFi

Some Orange Pi 5 variants do not include built-in WiFi. If yours does not, you need one of:

- A **Linux-compatible** USB WiFi adapter
- An **M.2 WiFi module** (see below)

### M.2 WiFi modules — two different connectors

The Orange Pi family uses **two distinct M.2 connector formats** depending on the board variant. They are physically incompatible and not interchangeable:

| Board | M.2 interface | Module |
|-------|--------------|--------|
| Orange Pi 5 (original) | Standard M.2 PCIe | AP6275P (Wi-Fi 6 + BT5.0) — [Amazon](https://www.amazon.com/dp/B0BZRNM6HR) |
| Orange Pi 5 Plus | PCIe M.2 E-KEY | R6 module (Wi-Fi 6 + BT5.2, 1201 Mbps) — [Amazon](https://www.amazon.com/dp/B0CFY7SJRN) |

If you order the wrong module for your board variant it will not physically seat. Double-check which board you have before purchasing.

**Telling the two slots apart by eye:** both are the same width and length, but the keying notch (the gap cut into the row of gold contacts) is in a different place. On the original Orange Pi 5's Standard M.2 PCIe (M-key) slot, the notch sits close to one end of the contact row. On the Orange Pi 5 Plus's E-key slot, the notch sits nearer the middle of the row. The module you buy has a matching notch, so a module only physically seats in the slot it's keyed for, and that mismatch is the fastest way to confirm which one you have before ordering.

### Installing the module

[Preparing the Orange Pi]({{ '/hardware/electronics/installation/orange-pi-prep/' | relative_url }}) is the procedure. Do it while the board is still loose on the bench, before it goes into its housing: the slot, the retention screw and the antenna leads are all on the underside of the board, and the housing's base sits under the board.

<div class="notice">
  <strong>Driver support</strong>
  <p>The AP6275P module for the original Orange Pi 5 requires drivers included in the official Orange Pi Ubuntu image. It works on the SorterOS image (which is based on it) but may not work on other third-party OS images out of the box.</p>
</div>

Under steady traffic the AP6275P can stop passing large packets until it is reset. Ethernet avoids it, and the sorter software resets the module when it happens: [Wi-Fi on the Orange Pi 5]({{ '/sorter/wifi/' | relative_url }}).

## USB hubs

Use a **powered USB hub** for webcams, Raspberry Pi Picos, and other attached USB devices.
We have seen bus-powered hubs let those devices brown out the Orange Pi 5 under load,
which can trigger severe system crashes instead of a clean USB disconnect.

## Cooling

If the Orange Pi 5 is pinned hard, especially when running a detection model on the CPU,
it can heat up enough to hit thermal emergency shutdown at about 105 C. A small 5V fan
(e.g. a 30-40mm USB or GPIO-powered fan) mounted over the SoC is recommended.
*The intent is to run models on the NPU; if a bug or fallback pushes them onto the CPU,
this can happen.*
