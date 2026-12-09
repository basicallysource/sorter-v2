---
layout: default
title: Connecting the components
type: how-to
section: hardware
slug: electronics-connecting
kicker: Electronics — Connecting the components
lede: Every cable between the PSU, the control board and the Orange Pi, and the socket each end goes into.
permalink: /hardware/electronics/connecting/
author: daddyosbricksbill
contributors: [spencer, effreek, brickcyclealice]
warning: >-
  **AI-generated first draft.** Written from the basically board v1.3 board files and the [cable
  schedule]({{ '/hardware/parts/harness-order/' | relative_url }}), not from an actual build. The
  sockets and the pinouts are read from the board itself and are real. The order of the steps is
  not checked against a machine. One step involves mains voltage: read the page fully before you
  start.
parts_needed:
  - part: usb-hub-powered-24v
    qty: 1
  - part: dc-plug-5521-male
    qty: 1
    variant_group: hub-24v-lead
    variant_name: "Barrel plug on its own two wires, one of the three plugs, screwed into the hub's terminal"
    variant_heading: "For the USB hub's 24 V lead (PWR2), one of these"
  - part: dc-lead-5521-mm
    qty: 1
    variant_group: hub-24v-lead
    variant_name: "Lead with a barrel plug at each end, into the hub's DC jack (only if the housings are far apart)"
    variant_heading: "For the USB hub's 24 V lead (PWR2), one of these"
  - part: buck-24v-5v-usbc
    qty: 1
  - part: cable-micro-usb
    qty: 1
  - part: cable-idc-2x8-long
    qty: 1
  - part: sleeving-braided-6mm
    qty: 1
    note: Optional. About 10 m (33 ft) for the machine, over every lead you make.
tools_needed: [Multimeter, "Clear tape and scissors, for the cable labels", "A small screwdriver, for the hub's power terminal", "Side cutters or wire strippers, only if the plug's two wires do not already have bare ends", "Only if you make your own control board 24 V lead (PWR1): wire strippers and a crimp tool", "Optional, for the sleeving: scissors and tape, or a hot knife"]
---

The [PSU box]({{ '/hardware/electronics/installation/psu-box/' | relative_url }}), the [control board housing]({{ '/hardware/electronics/installation/control-board-housing/' | relative_url }}) and the [Orange Pi housing]({{ '/hardware/electronics/installation/orange-pi-mount/' | relative_url }}) are all bolted to the frame, and the cables are made or bought. This page plugs them together, and screws the USB hub's power wires into the hub. Nothing here needs a soldering iron.

**Make these leads before you start.** Each has a page that builds it, and the step named plugs it in.

<div class="prep-item">
  <div class="prep-item-body">
    <p><strong>Make the <a href="{{ '/hardware/helpers/board-24v-lead/' | relative_url }}">control board's 24 V lead</a> (<code>PWR1</code>) before you start.</strong> One barrel plug at the PSU end and a JST-VH housing at the board end, 920 mm (36 in) of 18 AWG (0.82 mm²) pair between them. Step 1 plugs it in.</p>
  </div>
  <figure class="prep-item-figure">
    <img class="doc-figure" src="https://assets.basically.website/sorter-docs/pwr1-24v-lead-pin1-diagram-full-652292fec346.png" alt="Diagram of the finished lead, left to right: a barrel plug with two short leads, red and black, each joined to the 18 AWG (0.82 mm²) pair by a butt connector, the two connectors staggered; the pair, 914 mm end to end; and two VH contacts in a two-position VHR-2 housing, red in pin 1 for +24 V and black in pin 2 for ground.">
    <figcaption>The finished control board 24 V lead (<code>PWR1</code>), with a moulded plug. <cite>Diagram: author not recorded.</cite></figcaption>
  </figure>
</div>

<div class="prep-item">
  <div class="prep-item-body">
    <p><strong>Make the <a href="{{ '/hardware/helpers/pi-24v-lead/' | relative_url }}">Orange Pi's 24 V lead</a> (<code>PWR3</code>) before you start.</strong> A barrel plug on the buck converter's own input wires, with the converter's USB-C lead going on to the Pi. Step 7 plugs it in.</p>
  </div>
  <figure class="prep-item-figure">
    <img class="doc-figure" src="https://assets.basically.website/sorter-docs/pwr3-24v-lead-diagram-full-03af27eaa7dd.png" alt="Diagram of the finished lead with a moulded plug, left to right: a barrel plug with two short leads, red and black, each joined to one of the converter's red and black input wires by a butt connector, the two connectors staggered; the converter's input wires, 100 mm (4 in) or more; the buck converter; and its own USB-C lead going to the Pi's PWR IN socket.">
    <figcaption>The finished Orange Pi 24 V lead (<code>PWR3</code>), with a moulded plug. <cite>Diagram: author not recorded.</cite></figcaption>
  </figure>
</div>

<div class="prep-item">
  <div class="prep-item-body">
    <p><strong>Make four <a href="{{ '/hardware/helpers/channel-stepper-lead/' | relative_url }}">channel stepper leads</a> (<code>STP1</code> to <code>STP4</code>) before you start.</strong> Each is the motor's own lead with its Dupont plug replaced by a 4-pin JST-PH housing. Step 2 plugs them into <code>J27</code>, <code>J31</code>, <code>J35</code> and <code>J39</code>.</p>
  </div>
  <figure class="prep-item-figure">
    <img class="doc-figure" src="https://assets.basically.website/sorter-docs/channel-stepper-lead-rehouse-plug-shape-both-png-full-afd12ce6e219.png" alt="A line drawing in the style of the StepperOnline cable drawing. On the left the 6-pin PHR-6 housing at the motor end, drawn to the shape in that drawing: a lane down the mating side, two blocks with a rectangular window between them, and a flange on the wire side with chamfered corners. Positions 6 at the top down to 1 at the bottom are labelled RED B-, empty, BLU A-, GRN B+, empty and BLK A+. On the right the 4-pin PHR-4 at the board end, the same outline mirrored and scaled to four positions with its flange on the wire side, positions 4 at the top down to 1 at the bottom, labelled coil B from motor 6, coil B from motor 3, coil A from motor 4 and coil A from motor 1. Four wires join them: motor 6 to PHR-4 position 4, motor 4 to position 2, motor 3 to position 3 and motor 1 to position 1, so the wires from motor positions 4 and 3 cross.">
    <figcaption>One channel stepper lead (<code>STP1</code> to <code>STP4</code>): the motor's 6-pin housing on the left, the 4-pin board housing on the right. <cite>Diagram: author not recorded.</cite></figcaption>
  </figure>
</div>

<div class="prep-item">
  <div class="prep-item-body">
    <p><strong>Make the <a href="{{ '/hardware/helpers/chute-stepper-lead/' | relative_url }}">chute stepper lead</a> (<code>CHU1</code>) before you start.</strong> A 24 AWG (0.20 mm²) tail spliced onto the motor's four leads and ending in a 4-pin JST-PH housing. Step 2 plugs it into <code>J23</code>.</p>
  </div>
  <figure class="prep-item-figure">
    <img class="doc-figure" src="https://assets.basically.website/sorter-docs/chute-stepper-lead-butt-splice-diagram-full-03ca94566783.png" alt="Four panels. 1: the stripped end of a motor lead, 20 AWG (0.52 mm²), and of a 24 AWG (0.20 mm²) tail. 2: one wire in each end of a clear butt splice, the insulation against the barrel and the stripped ends reaching the wire stop in the centre. 3: the splice between the two jaws of a crimping die marked 24 to 20 AWG (0.2 to 0.6 mm²), crimped one end and then the other. 4: four wires, black, green, red and blue, each with its splice at a different distance along the cable.">
    <figcaption>The splices that join the tail to the motor's leads, staggered along the chute stepper lead (<code>CHU1</code>). <cite>Diagram: author not recorded.</cite></figcaption>
  </figure>
</div>

<div class="prep-item">
  <div class="prep-item-body">
    <p><strong>Make the <a href="{{ '/hardware/helpers/limit-switch-lead/' | relative_url }}">chute limit switch lead</a> (<code>LIM1</code>) before you start.</strong> A 610 mm (24 in) pair with two #187 push-on receptacles at the switch end and a 3-pin Dupont housing at the board end. Step 3 plugs it into <code>J5</code>.</p>
  </div>
  <figure class="prep-item-figure">
    <img class="doc-figure" src="https://assets.basically.website/sorter-docs/harness-limit-switch-parts-w1600-661badd2af06.jpg" alt="Laid out on a bench: the red roller-lever switch with its three bare tabs, two insulated quick-connect receptacles already crimped onto short leads, and the stripped end of a red and black 22 AWG (0.33 mm²) pair">
    <figcaption>The switch end of the limit switch lead (<code>LIM1</code>): two #187 receptacles on the pair. <cite>Photo: BrickCycleAlice.</cite></figcaption>
  </figure>
</div>

<div class="prep-item">
  <div class="prep-item-body">
    <p><strong>Prepare three <a href="{{ '/hardware/helpers/led-strip/' | relative_url }}">LED strips</a> with their cables before you start.</strong> Each lamp has a strip with a short pigtail (<code>LED2</code> to <code>LED4</code>) ending in a barrel plug, and a board cable (<code>LED2a</code> to <code>LED4a</code>) of about 920 mm (36 in) with the matching socket and a 2-pin Dupont housing. Step 4 plugs the board cables into the LED ports.</p>
  </div>
  <figure class="prep-item-figure">
    <img class="doc-figure" src="https://assets.basically.website/sorter-docs/led-two-cable-set-pin1-full-ad3551b6b708.png" alt="Diagram of two cables. Cable 1, the lamp pigtail: an LED strip, a clamp-on connector, and red and black wires ending in a barrel plug. Cable 2, the board cable: a barrel socket, two staggered butt connectors on its red and black wires, and a longer cable ending in a two-pin Dupont plug that goes to the board, red in pin 1 for +V and black in the other for GND.">
    <figcaption>The two cables of one lamp: the pigtail (<code>LED2</code>) and the board cable (<code>LED2a</code>). <cite>Diagram: author not recorded.</cite></figcaption>
  </figure>
</div>

<div class="prep-item">
  <div class="prep-item-body">
    <p><strong>Print and cut the <a href="{{ '/hardware/helpers/cable-labels/' | relative_url }}">cable labels</a> before you start.</strong> One label strip for each end of every cable, on the sheet for your paper size, or as flags on a Brother label printer. Put the two labels for each cable on as you plug it in, so a repair later can tell which cable is which.</p>
  </div>
  <figure class="prep-item-figure">
    <img class="doc-figure" src="https://assets.basically.website/sorter-docs/cable-label-strip-folded-full-7090ded43303.png" alt="Three drawings of one cable label, here with the ID PSU1. 1: the flat strip, a rectangle with the ID at each end, a blank section between them and a dashed fold line in the middle. 2: the strip folded round a cable seen end on, the two IDs together and sticking out. 3: the same label seen from the side on a cable, with the ID reading from either side.">
    <figcaption>One cable label, flat and folded round a cable. Every ID on the sheet looks like this. <cite>Drawn from the label sheet, not from a build, by Balloon.</cite></figcaption>
  </figure>
</div>

The PSU output pigtails (`PSU1` to `PSU3`) are already in the PSU box. The USB hub's lead (`PWR2`) has no page: step 6 below connects it. [Ordering the wire harness]({{ '/hardware/parts/harness-order/' | relative_url }}) has the length and gauge of every lead.

<div class="callout callout-warning">
  <span class="callout-icon" aria-hidden="true">⚠</span>
  <p><b>Do not plug the mains lead (<code>AC1</code>) into the IEC inlet until the last step.</b> The mains wiring inside the PSU box is finished and the box stays closed from here on, so nothing on this page goes near it, but the machine is not to see mains until every cable below is in and checked.</p>
</div>

## Every cable on this page

<table class="stack-table stack-table-long">
  <thead><tr><th>Cable</th><th>From, and its connector</th><th>To, and its connector</th></tr></thead>
  <tbody>
    <tr><td data-label="Cable">24 V, control board (<code>PWR1</code>)</td><td data-label="From, and its connector">PSU box jack, male DC barrel</td><td data-label="To, and its connector">Board <code>J1</code>, JST-VH 2-pin (<a href="{{ '/hardware/helpers/board-24v-lead/' | relative_url }}">make the control board's 24 V lead</a>)</td></tr>
    <tr><td data-label="Cable">24 V, USB hub (<code>PWR2</code>)</td><td data-label="From, and its connector">PSU box jack, male DC barrel</td><td data-label="To, and its connector">Hub 2-pin power terminal, bare wires (or the hub's DC jack, with a lead that has a barrel plug at each end)</td></tr>
    <tr><td data-label="Cable">24 V, Orange Pi (<code>PWR3</code>)</td><td data-label="From, and its connector">PSU box jack, male DC barrel</td><td data-label="To, and its connector">Buck converter, then USB-C into <code>PWR IN</code> (<a href="{{ '/hardware/helpers/pi-24v-lead/' | relative_url }}">make the Orange Pi's 24 V lead</a>)</td></tr>
    <tr><td data-label="Cable">Channel steppers (×4: <code>STP1</code> to <code>STP4</code>)</td><td data-label="From, and its connector">Board <code>J27</code> (<code>STP1</code>, C1), <code>J39</code> (<code>STP2</code>, C2), <code>J31</code> (<code>STP3</code>, C3), <code>J35</code> (<code>STP4</code>, C4), JST-PH 4-pin</td><td data-label="To, and its connector">The motor's own JST-PH 6-pin socket (<a href="{{ '/hardware/helpers/channel-stepper-lead/' | relative_url }}">make the channel stepper leads</a>)</td></tr>
    <tr><td data-label="Cable">Chute stepper (<code>CHU1</code>)</td><td data-label="From, and its connector">Board <code>J23</code>, 4-pin JST-PH (or <code>J24</code> beside it, 4-pin Dupont on 2.54 mm (0.1 in) pins)</td><td data-label="To, and its connector">The motor's flying leads, spliced to a thinner tail and crimped into a PH housing (<a href="{{ '/hardware/helpers/chute-stepper-lead/' | relative_url }}">make the chute stepper lead</a>)</td></tr>
    <tr><td data-label="Cable">Chute limit switch (<code>LIM1</code>)</td><td data-label="From, and its connector">Board <code>J5</code>, 3-pin Dupont, 2 positions used</td><td data-label="To, and its connector">Two #187 push-on tabs on the switch (<a href="{{ '/hardware/helpers/limit-switch-lead/' | relative_url }}">make the limit switch lead</a>)</td></tr>
    <tr><td data-label="Cable">Camera lamps (×3: <code>LED2a</code> to <code>LED4a</code>)</td><td data-label="From, and its connector">Board <code>J8</code> / <code>J9</code> / <code>J10</code>, 2-pin Dupont</td><td data-label="To, and its connector">Barrel socket, which takes the barrel plug on the lamp's pigtail (<code>LED2</code> to <code>LED4</code>) (optional but recommended; without it the cable runs to the strip) (<a href="{{ '/hardware/helpers/led-strip/' | relative_url }}">prepare the LED strip</a>)</td></tr>
    <tr><td data-label="Cable">Ribbon to the layers (<code>RIB1</code>)</td><td data-label="From, and its connector">Board <code>J17</code>, 16-pin IDC</td><td data-label="To, and its connector"><code>J3</code> on the first layer board, 16-pin IDC</td></tr>
    <tr><td data-label="Cable">Ribbons between the layer boards (<code>RIB2</code>, one fewer than the layers)</td><td data-label="From, and its connector"><code>J4</code> on a layer board, 16-pin IDC</td><td data-label="To, and its connector"><code>J3</code> on the next layer board down, 16-pin IDC</td></tr>
    <tr><td data-label="Cable">Door servos (one per layer)</td><td data-label="From, and its connector"><code>J5</code> on that layer's board, 3 pins on 2.54 mm (0.1 in) spacing</td><td data-label="To, and its connector">The servo's own lead, fixed to the servo, with a 3-pin plug</td></tr>
    <tr><td data-label="Cable">Pico to hub (<code>USB6</code>)</td><td data-label="From, and its connector">Micro USB on the Pico</td><td data-label="To, and its connector">USB-A on the hub</td></tr>
    <tr><td data-label="Cable">Hub to Orange Pi (<code>USB5</code>)</td><td data-label="From, and its connector">USB-A on the hub</td><td data-label="To, and its connector"><code>UP USB3.0</code> on the Pi</td></tr>
    <tr><td data-label="Cable">Cameras (×3: <code>USB2</code> to <code>USB4</code>)</td><td data-label="From, and its connector">The camera's own USB lead: <code>USB2</code> on C2, <code>USB3</code> on C3 (the two OV9732) and <code>USB4</code> on C4 (the IMX415)</td><td data-label="To, and its connector">USB-A on the hub</td></tr>
  </tbody>
</table>

[Ordering the wire harness]({{ '/hardware/parts/harness-order/' | relative_url }}) calls the first three `PWR1`, `PWR2` and `PWR3`, the steppers `STP1` to `STP4` and `CHU1`, the limit switch `LIM1`, the lamps `LED2a` to `LED4a`, the long ribbon `RIB1` and the short ribbons between the layer boards `RIB2`. The door servos' own leads have no ID in the schedule. The two bought USB cables between the Pico, the hub and the Orange Pi are `USB6` and `USB5`, and the cameras' own detachable USB leads are `USB2` to `USB4`, each labelled at both ends.

### The three 24 V leads (`PWR1` to `PWR3`)

All three plug into the PSU box's three DC jacks, which are the same 24 V, so it does not matter which lead goes in which jack. Push each one fully home. Nothing else runs off the supply, the two cooling fans included, and there is no spare jack.

The buck converter is the only bought part of the three. The leads themselves are:

<dl class="spec-list">
  <dt><code>PWR1</code>, control board</dt><dd>18 AWG (0.82 mm²), 920 mm (36 in). Male DC barrel plug at the PSU end, JST-VH 2-pin (VHR-2) housing at the board end. No stock cable has that pair of ends, so a vendor makes it as part of the <a href="{{ '/hardware/parts/harness-order/' | relative_url }}">harness order</a>, or you can <a href="{{ '/hardware/helpers/board-24v-lead/' | relative_url }}">make the control board's 24 V lead</a> yourself.</dd>
  <dt><code>PWR2</code>, USB hub</dt><dd>22 AWG (0.33 mm²), a moulded male DC barrel plug on its own short lead, with no second plug. Its two bare wires go into the hub, not into the board: <a href="#step-6">step 6</a> shows how.</dd>
  <dt><code>PWR3</code>, Orange Pi</dt><dd>22 AWG (0.33 mm²), 150 mm (6 in), a male DC barrel plug onto the buck converter's input wires. The buck's USB-C lead is the other half of the run.</dd>
</dl>

The machine needs three male barrel plugs for these three, plus, if you fit the optional LED plug and socket, one on each of the three LED pigtails (`LED2` to `LED4`). [Ordering the wire harness]({{ '/hardware/parts/harness-order/' | relative_url }}) has a drawing of every cable in the machine, with the gauge, the length and both end connectors on it.

<div class="callout callout-warning">
  <span class="callout-icon" aria-hidden="true">⚠</span>
  <p>Every jack on the PSU box is <b>5.5 mm (0.217 in) x 2.1 mm (0.083 in), centre-positive</b>. A 2.5 mm (0.098 in) plug looks the same and does not mate. Check the pin size before you buy a barrel lead.</p>
</div>

### Sleeving the leads you make (optional)

<div class="callout">
  <p><b>You can skip this and the machine works the same.</b> The braided sleeving keeps the wires of each lead together as one tidy cable, protects them where they run along the frame past the moving parts, and is another way of securing the cables.</p>
</div>

**Where:** over every lead you make yourself. Each helper page has the length and the step where it goes on:

<ul class="bulleted-list">
  <li>The four <a href="{{ '/hardware/helpers/channel-stepper-lead/#sleeving-optional' | relative_url }}">channel stepper leads</a> (`STP1` to `STP4`), 1 m (39 in) each.</li>
  <li>The <a href="{{ '/hardware/helpers/chute-stepper-lead/#sleeving-optional' | relative_url }}">chute stepper lead</a> (`CHU1`), about 1 m (39 in).</li>
  <li>The <a href="{{ '/hardware/helpers/board-24v-lead/#sleeving-optional' | relative_url }}">control board's 24 V lead</a> (`PWR1`), about 920 mm (36 in).</li>
  <li>The <a href="{{ '/hardware/helpers/limit-switch-lead/#sleeving-optional' | relative_url }}">limit switch lead</a> (`LIM1`), about 610 mm (24 in).</li>
  <li>The three <a href="{{ '/hardware/helpers/led-strip/#sleeving-optional' | relative_url }}">LED board cables</a> (`LED2a` to `LED4a`), about 920 mm (36 in) each, and their short lamp pigtails (`LED2` to `LED4`), 150 mm (6 in) each.</li>
  <li>The <a href="{{ '/hardware/helpers/pi-24v-lead/#sleeving-optional' | relative_url }}">Orange Pi's 24 V lead</a> (`PWR3`), about 150 mm (6 in).</li>
</ul>

The `PWR2` lead to the USB hub, the USB cables (`USB2` to `USB6`), the ribbons (`RIB1`, `RIB2`) and the servos' own leads are bought parts with no page to make them, and the PSU box pigtails (`PSU1` to `PSU3`) stay inside the box, so none of those is sleeved. In all, about 10 m (33 ft) for the machine: one 15.2 m (50 ft) roll.

**When:** while you make each lead, from the cut end, before you fit the connector that goes on it. A finished plug or housing may not go through the sleeving: the 6-pin housing on a channel stepper lead is too big for it, and a 4-pin PH housing is a tight fit that has not been tried. Do not plan on adding sleeving to a finished lead. The harness drawings sleeve the four channel stepper leads (`STP1` to `STP4`) only; sleeving the rest is a choice, not part of the drawing.

**How:** the same on every lead.

<ol class="numbered-steps">
  <li>Push the braid together lengthwise to open it: it widens as it shortens. Feed all the wires of the lead into it together, so none of them is left outside.</li>
  <li>Cut it to length with a hot knife or a soldering iron with a blade tip, so the cut melts shut. Plain scissors leave the braid fraying. With no hot tool, wrap a turn of tape around the braid where you will cut, cut through the middle of the tape with scissors, and leave the tape on.</li>
  <li>Stop the sleeving 5 to 10 mm (0.2 to 0.4 in) short of each housing or plug, so the crimped contacts and the housings can flex and the sleeving never crowds into one.</li>
  <li>Hold each end with a small piece of heat shrink or a turn of tape, so that the braid cannot creep back along the wires.</li>
</ol>

Leave the sleeving loose enough to bend. A strap that anchors a lead goes on over the sleeving: pull it tight enough to hold, but not so tight that it crushes the braid.

### Through the top plate

The C-channels, the camera lamps and the cameras stand on the [top plate]({{ '/hardware/assembly/distribution/top-interface/' | relative_url }}), and the PSU box, the control board housing and the Orange Pi housing are bolted to the hex frame below it. Ten leads start on the plate and have to come down through it, into the plate's five cable holes (the `C` holes on the top interface's hole map):

<ul class="bulleted-list">
  <li>The four channel stepper leads (`STP1` to `STP4`), one from each channel's motor.</li>
  <li>The three lamp board cables (`LED2a` to `LED4a`), from the plug on each lamp's pigtail.</li>
  <li>The three camera USB leads (`USB2` to `USB4`).</li>
</ul>

Every other lead on this page starts below the plate, so none of them goes through it. The chute stepper, the limit switch and the ribbon (`RIB1`) are all under the plate already.

Which hole takes which lead is not settled. The plate was cut before the layout-guide arrangement of the C-channels, and the [parts calculator lists it as due to change](https://parts-calculator.basically.website/changes#top-plate-for-layout-guides): new holes for the layout guides, and the cable holes moved to suit. Until that is decided, use the cable holes the plate you have already has.

### Securing the cables

Fasten the leads to the frame with **hook-and-loop (Velcro) straps rather than zip ties**, wherever a lead may have to come undone. You will take the machine apart again, from the electronics layer up, and a zip tie has to be cut each time, which is slow when the bucket is loaded and the feeder is bolted down.

- **This covers the motor leads too.** Strap the four channel stepper leads (`STP1` to `STP4`) and the chute stepper lead (`CHU1`) to the frame, and the same for the camera, LED, limit switch, USB and ribbon cables and the 24 V leads, anything that runs along the frame and may need to come loose.
- **Leave a little slack** at every connector and splice, so that nothing pulls on the thin wire when a part moves or you lift a box.
- **Do not make it neat yet.** Run the machine for a good while first, and tidy once you know where the leads sit. The chute sweeps all the way round the machine, so check that no lead is in a spot where something that moves can catch on it.

### Labelling the cables

Put a label with the cable's ID (`STP1`, `PWR2`, `RIB1` and so on) on **both ends** of every cable, close to the connector, as you plug it in. The chute stepper (`CHU1`) needs one at its board end only. The printable sheets, the Brother label printer files and the folding steps are on [Labelling the cables]({{ '/hardware/helpers/cable-labels/' | relative_url }}).

### Labels and plugs at a glance (board v1.4)

Every cable that plugs into the control board, the label it carries and the plugs the socket takes. Print the one-page sheet to keep beside the machine while you plug in: [A4](https://assets.basically.website/sorter-parts/sorter-v2-loom-labels-board-v1-4-a4-cac47e107d97.pdf) or [US Letter](https://assets.basically.website/sorter-parts/sorter-v2-loom-labels-board-v1-4-letter-4f006cb330d2.pdf). It also lists the cables that do not go to the board.

The board uses four kinds of plug: JST-VH for power, JST-PH for the steppers, a latching Molex SL housing for the limit switch, and 2.54 mm Dupont or JST-XA for the lamps. The ribbon is a keyed IDC socket.

Building on a v1.3 board? [The v1.3 tables]({{ '/hardware/electronics/connecting-board-v1-3/' | relative_url }}) have its sockets and plugs.

<table class="stack-table stack-table-long">
  <thead><tr><th>Label</th><th>Cable</th><th>Board socket</th><th>Plug you can use</th></tr></thead>
  <tbody>
    <tr><td data-label="Label"><code>PWR1</code></td><td data-label="Cable">24 V power</td><td data-label="Board socket"><code>J1</code></td><td data-label="Plug you can use">JST-VH 2-pin. Pin 1 is +24 V (red), pin 2 is ground.</td></tr>
    <tr><td data-label="Label"><code>STP1</code></td><td data-label="Cable">Stepper, C1</td><td data-label="Board socket"><code>J27</code></td><td data-label="Plug you can use">JST-PH 4-pin, or a 4-pin Dupont housing on <code>J28</code> beside it.</td></tr>
    <tr><td data-label="Label"><code>STP2</code></td><td data-label="Cable">Stepper, C2</td><td data-label="Board socket"><code>J39</code></td><td data-label="Plug you can use">JST-PH 4-pin, or a 4-pin Dupont housing on <code>J40</code>.</td></tr>
    <tr><td data-label="Label"><code>STP3</code></td><td data-label="Cable">Stepper, C3</td><td data-label="Board socket"><code>J31</code></td><td data-label="Plug you can use">JST-PH 4-pin, or a 4-pin Dupont housing on <code>J32</code>.</td></tr>
    <tr><td data-label="Label"><code>STP4</code></td><td data-label="Cable">Stepper, C4</td><td data-label="Board socket"><code>J35</code></td><td data-label="Plug you can use">JST-PH 4-pin, or a 4-pin Dupont housing on <code>J36</code>.</td></tr>
    <tr><td data-label="Label"><code>CHU1</code></td><td data-label="Cable">Chute stepper (label at the board end only)</td><td data-label="Board socket"><code>J23</code></td><td data-label="Plug you can use">JST-PH 4-pin, or a 4-pin Dupont housing on <code>J24</code>.</td></tr>
    <tr><td data-label="Label"><code>LIM1</code></td><td data-label="Cable">Chute limit switch</td><td data-label="Board socket"><code>J5</code>, printed <code>LIMIT SWITCH</code></td><td data-label="Plug you can use">2-pin latching housing (Molex SL), pin 1 ground, pin 2 signal. The 3-pin Dupont housing does not fit.</td></tr>
    <tr><td data-label="Label"><code>LED2a to LED4a</code></td><td data-label="Cable">Camera lamps</td><td data-label="Board socket"><code>J8</code>, <code>J9</code>, <code>J10</code>, in any order</td><td data-label="Plug you can use">2-pin Dupont, 2.54 mm (0.1 in), red to <code>+V</code> on the square pad. Or a JST-XA 2-pin on the white socket beside each port (<code>J11</code>, <code>J15</code>, <code>J14</code>), pin 1 is +24 V. Fit one or the other: both sockets are the same output.</td></tr>
    <tr><td data-label="Label"><code>RIB1</code></td><td data-label="Cable">Ribbon to the first layer board</td><td data-label="Board socket"><code>J17</code></td><td data-label="Plug you can use">16-pin IDC, keyed.</td></tr>
  </tbody>
</table>

## The control board, socket by socket

Steps 1 to 5 plug into this board, and step 5 goes on from it to the layer boards, which have their own drawing there. It is drawn from above, the way you look at it once the housing is open.

<figure class="harness-figure">
  <div class="diagram diagram-wide">
    <svg viewBox="0 0 930 660" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Top view of basically board v1.3 with every socket a cable plugs into labelled: the 24 V input J1, the four LED ports J8 to J11, the two switch headers J5 and J6, the five stepper outputs J23, J27, J31, J35 and J39, and the 16-pin ribbon header J17">
      <rect x="170.0" y="80.0" width="546.0" height="504.0" rx="21.0" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/>
      <rect x="573.2" y="117.8" width="75.6" height="92.4" rx="3" fill="var(--bg)" stroke="var(--ink)" stroke-width="1" stroke-dasharray="3 3"/>
      <text x="611.0" y="168.0" font-size="10" text-anchor="middle" fill="var(--muted)">TMC2209</text>
      <rect x="573.2" y="220.3" width="75.6" height="92.4" rx="3" fill="var(--bg)" stroke="var(--ink)" stroke-width="1" stroke-dasharray="3 3"/>
      <text x="611.0" y="270.5" font-size="10" text-anchor="middle" fill="var(--muted)">TMC2209</text>
      <rect x="573.2" y="323.2" width="75.6" height="92.4" rx="3" fill="var(--bg)" stroke="var(--ink)" stroke-width="1" stroke-dasharray="3 3"/>
      <text x="611.0" y="373.4" font-size="10" text-anchor="middle" fill="var(--muted)">TMC2209</text>
      <rect x="573.2" y="426.1" width="75.6" height="92.4" rx="3" fill="var(--bg)" stroke="var(--ink)" stroke-width="1" stroke-dasharray="3 3"/>
      <text x="611.0" y="476.3" font-size="10" text-anchor="middle" fill="var(--muted)">TMC2209</text>
      <rect x="237.2" y="239.6" width="75.6" height="92.4" rx="3" fill="var(--bg)" stroke="var(--ink)" stroke-width="1" stroke-dasharray="3 3"/>
      <text x="275.0" y="289.8" font-size="10" text-anchor="middle" fill="var(--muted)">TMC2209</text>
      <rect x="376.6" y="81.7" width="88.2" height="222.6" rx="3" fill="var(--bg)" stroke="var(--ink)" stroke-width="1" stroke-dasharray="3 3"/>
      <text x="420.7" y="185.0" font-size="11" text-anchor="middle" fill="var(--muted)">Pico</text>
      <rect x="403.9" y="76.5" width="33.6" height="14.7" rx="1" fill="var(--surface)" stroke="var(--ink)" stroke-width="1"/>
      <text x="420.7" y="108.0" font-size="10" text-anchor="middle" fill="var(--ink)">micro USB</text>
      <rect x="236.8" y="92.2" width="11.3" height="32.3" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <rect x="299.8" y="92.2" width="11.3" height="32.3" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <path d="M242.2 92.2 L242.2 46" stroke="var(--muted)" stroke-width="1" fill="none"/>
      <text x="236.2" y="30" font-size="12" font-weight="700" text-anchor="end" fill="var(--ink)">J5 · HALL_SW_0</text>
      <text x="236.2" y="45" font-size="11" font-weight="400" text-anchor="end" fill="var(--muted)">chute limit switch</text>
      <path d="M305.5 92.2 L305.5 46" stroke="var(--muted)" stroke-width="1" fill="none"/>
      <text x="311.5" y="30" font-size="12" font-weight="700" text-anchor="start" fill="var(--ink)">J6 · HALL_SW_1</text>
      <text x="311.5" y="45" font-size="11" font-weight="400" text-anchor="start" fill="var(--muted)">second switch input, spare</text>
      <rect x="192.0" y="162.7" width="10.9" height="21.8" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <rect x="191.8" y="207.9" width="10.9" height="21.8" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <rect x="282.1" y="161.6" width="10.9" height="21.8" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <rect x="281.1" y="207.3" width="10.9" height="21.8" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <path d="M191.8 173.7 L160 173.7" stroke="var(--muted)" stroke-width="1" fill="none"/>
      <path d="M191.8 218.6 L160 218.6" stroke="var(--muted)" stroke-width="1" fill="none"/>
      <text x="154" y="159.8" font-size="12" font-weight="700" text-anchor="end" fill="var(--ink)">J8 · LED_0_1</text>
      <text x="154" y="174.8" font-size="12" font-weight="700" text-anchor="end" fill="var(--ink)">J9 · LED_0_2</text>
      <text x="154" y="189.8" font-size="11" font-weight="400" text-anchor="end" fill="var(--muted)">both switched by GPIO 1</text>
      <path d="M282.1 172.4 L254.0 172.4 L254.0 252.2 L160 252.2" stroke="var(--muted)" stroke-width="1" fill="none"/>
      <path d="M282.1 218.2 L266.6 218.2 L266.6 264.8 L160 264.8" stroke="var(--muted)" stroke-width="1" fill="none"/>
      <text x="154" y="243.8" font-size="12" font-weight="700" text-anchor="end" fill="var(--ink)">J10 · LED_1_1</text>
      <text x="154" y="258.8" font-size="12" font-weight="700" text-anchor="end" fill="var(--ink)">J11 · LED_1_2</text>
      <text x="154" y="273.8" font-size="11" font-weight="400" text-anchor="end" fill="var(--muted)">both switched by GPIO 6</text>
      <rect x="178.4" y="295.0" width="10.5" height="36.1" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <rect x="202.8" y="266.5" width="10.5" height="36.1" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <path d="M178.4 311.0 L160 311.0" stroke="var(--muted)" stroke-width="1" fill="none"/>
      <text x="154" y="311.0" font-size="12" font-weight="700" text-anchor="end" fill="var(--ink)">J39 / J40</text>
      <text x="154" y="326.0" font-size="11" font-weight="400" text-anchor="end" fill="var(--muted)">C-channel 2 rotor</text>
      <rect x="246.0" y="550.4" width="85.3" height="21.4" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <path d="M287.6 571.8 L287.6 605.0" stroke="var(--muted)" stroke-width="1" fill="none"/>
      <text x="287.6" y="634.4" font-size="12" font-weight="700" text-anchor="middle" fill="var(--ink)">J17 · 16-pin ribbon (RIB1)</text>
      <text x="287.6" y="649.4" font-size="11" font-weight="400" text-anchor="middle" fill="var(--muted)">down to the layer boards</text>
      <rect x="317.0" y="490.8" width="63.0" height="10.5" rx="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="1" stroke-dasharray="3 3"/>
      <text x="346.4" y="479.0" font-size="10" text-anchor="middle" fill="var(--muted)">J12 · unused PWM</text>
      <rect x="566.5" y="518.5" width="16.8" height="33.6" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <path d="M574.9 552.1 L574.9 569.3 L728.6 569.3" stroke="var(--muted)" stroke-width="1" fill="none"/>
      <text x="737.0" y="558.8" font-size="12" font-weight="700" text-anchor="start" fill="var(--ink)">J1 · 24 V in</text>
      <text x="737.0" y="573.8" font-size="11" font-weight="400" text-anchor="start" fill="var(--muted)">JST-VH, pin 1 = +24 V</text>
      <rect x="696.3" y="123.7" width="12.2" height="30.2" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <path d="M708.4 138.8 L730.4 138.8" stroke="var(--muted)" stroke-width="1" fill="none"/>
      <text x="736.4" y="135.8" font-size="12" font-weight="700" text-anchor="start" fill="var(--ink)">J23 · JST-PH</text>
      <text x="736.4" y="150.8" font-size="11" font-weight="400" text-anchor="start" fill="var(--muted)">chute stepper</text>
      <rect x="696.3" y="226.2" width="12.2" height="30.2" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <path d="M708.4 241.3 L730.4 241.3" stroke="var(--muted)" stroke-width="1" fill="none"/>
      <text x="736.4" y="238.3" font-size="12" font-weight="700" text-anchor="start" fill="var(--ink)">J27 · JST-PH</text>
      <text x="736.4" y="253.3" font-size="11" font-weight="400" text-anchor="start" fill="var(--muted)">C-channel 1 rotor</text>
      <rect x="696.3" y="329.1" width="12.2" height="30.2" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <path d="M708.4 344.2 L730.4 344.2" stroke="var(--muted)" stroke-width="1" fill="none"/>
      <text x="736.4" y="341.2" font-size="12" font-weight="700" text-anchor="start" fill="var(--ink)">J31 · JST-PH</text>
      <text x="736.4" y="356.2" font-size="11" font-weight="400" text-anchor="start" fill="var(--muted)">C-channel 3 rotor</text>
      <rect x="696.3" y="432.0" width="12.2" height="30.2" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <path d="M708.4 447.1 L730.4 447.1" stroke="var(--muted)" stroke-width="1" fill="none"/>
      <text x="736.4" y="444.1" font-size="12" font-weight="700" text-anchor="start" fill="var(--ink)">J35 · JST-PH</text>
      <text x="736.4" y="459.1" font-size="11" font-weight="400" text-anchor="start" fill="var(--muted)">4th channel rotor</text>
      <rect x="672.7" y="121.2" width="10.5" height="35.3" rx="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="1" stroke-dasharray="3 3"/>
      <rect x="672.7" y="223.6" width="10.5" height="35.3" rx="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="1" stroke-dasharray="3 3"/>
      <rect x="672.7" y="326.5" width="10.5" height="35.3" rx="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="1" stroke-dasharray="3 3"/>
      <rect x="672.7" y="429.4" width="10.5" height="35.3" rx="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="1" stroke-dasharray="3 3"/>
      <text x="916" y="613.4" font-size="10" text-anchor="end" fill="var(--muted)">Dashed outlines are parts already on the board. J24 / J28 / J32 / J36 carry the same stepper signals on 2.54 mm (0.1 in) pins.</text>
    </svg>
  </div>
  <figcaption>basically board v1.3 from above. Red outlines are the sockets a cable plugs into on this page; the parts already fitted to the board are dashed.</figcaption>
</figure>

<div class="callout">
  <span class="callout-icon" aria-hidden="true">›</span>
  <p>The housing's openings reach the sockets along the edges of the board. If one of the sockets below will not reach with the cover on, take out the four countersunk screws, lift the cover, plug the cable in, and put the cover back. See <a href="{{ '/hardware/electronics/installation/control-board-housing/' | relative_url }}">Control board housing</a>, step 6.</p>
</div>

{% include step.html n="1" title="Plug 24 V into the control board (PWR1)" %}

The board's power input is `J1`, the big 2-pin socket in one corner of the board. It is the only connector of that size on the board, and the plug only goes in one way up. Pin 1 is +24 V and pin 2 is ground, and both are fused on the board. The board prints `24V` beside pin 1 and `GND` beside pin 2: the red wire goes on the `24V` side.

{% include step.html n="2" title="Plug in the five stepper cables (STP1 to STP4, CHU1)" %}

Each stepper has its own socket, and the socket decides which motor the software is driving. Plug them in as below.

<table class="stack-table stack-table-long">
  <thead><tr><th>Socket</th><th>Printed beside it</th><th>The motor that goes on it</th><th>Cable end</th></tr></thead>
  <tbody>
    <tr><td data-label="Socket"><code>J23</code></td><td data-label="Printed beside it"><code>Stepper_A2</code></td><td data-label="The motor that goes on it">Chute stepper</td><td data-label="Cable end">JST-PH 4-pin (<code>CHU1</code>), built on the motor's bare leads (a 4-pin Dupont housing goes on <code>J24</code> beside it instead): <a href="{{ '/hardware/helpers/chute-stepper-lead/' | relative_url }}">make the chute stepper lead</a></td></tr>
    <tr><td data-label="Socket"><code>J27</code></td><td data-label="Printed beside it"><code>Stepper_A3</code></td><td data-label="The motor that goes on it">C-channel 1 rotor</td><td data-label="Cable end">JST-PH 4-pin, <code>STP1</code></td></tr>
    <tr><td data-label="Socket"><code>J31</code></td><td data-label="Printed beside it"><code>Stepper_A4</code></td><td data-label="The motor that goes on it">C-channel 3 rotor</td><td data-label="Cable end">JST-PH 4-pin, <code>STP3</code></td></tr>
    <tr><td data-label="Socket"><code>J35</code></td><td data-label="Printed beside it"><code>Stepper_A5</code></td><td data-label="The motor that goes on it">Classification channel rotor (the software calls it the carousel)</td><td data-label="Cable end">JST-PH 4-pin, <code>STP4</code></td></tr>
    <tr><td data-label="Socket"><code>J39</code></td><td data-label="Printed beside it"><code>Stepper_A6</code></td><td data-label="The motor that goes on it">C-channel 2 rotor</td><td data-label="Cable end">JST-PH 4-pin, <code>STP2</code></td></tr>
  </tbody>
</table>

On every stepper socket, pin 1 is the one on the square pad and carries `A2`; the PH sockets and the 2.54 mm (0.1 in) pins both put it at the same end. A PH housing is keyed and only plugs in one way round, so its position 1 is the end that goes over the square pad. A Dupont housing has no key, so go by the pad. The [chute stepper lead]({{ '/hardware/helpers/chute-stepper-lead/' | relative_url }}#the-pin-order) (`CHU1`) page has the drawing.

Every socket has a row of 2.54 mm (0.1 in) pins beside it carrying the same signals, so a cable with a Dupont end goes on those instead: `J24` beside `J23`, `J28` beside `J27`, and so on, with each pin's coil name printed beside it so you can read them off the board rather than counting positions. `Stepper_A6` is on the far side of the board on its own; the other four are in a row along one edge. Each socket is wired to the driver printed beside it, so that driver has to carry the address for that stepper. The addresses are set in [preparing the control board]({{ '/hardware/electronics/installation/control-board-prep/' | relative_url }}), step 3.

<div class="callout callout-warning">
  <span class="callout-icon" aria-hidden="true">⚠</span>
  <p><b>Check the coils before you plug a motor in.</b> A stepper has two coils, two wires each, and the plug has four holes: holes 1 and 2 feed one coil, 3 and 4 the other. Put a <a href="{{ '/hardware/helpers/multimeter/' | relative_url }}#resistance-for-finding-a-steppers-coils">multimeter</a> across the wires that should be a pair. A pair reads a few ohms; two wires from different coils read open circuit. If holes 2 and 3 are the pair, pull those two contacts out of the housing and swap them, or the motor will buzz and barely turn. Full pinout and the board-side footprint: <a href="{{ '/hardware/electronics/wire-harness/#21--stepper-pinout-and-polarity' | relative_url }}">the wire harness page</a>.</p>
</div>

{% include step.html n="3" title="Wire the chute limit switch (LIM1)" %}

The switch tells the machine where the chute is. Its cable (`LIM1`) ends in a 3-pin Dupont housing with only two positions filled, and it goes on `J5`, the header the board prints `HALL_SW_0`. The filled positions are ground and signal, and the empty one goes over the pin the board prints `3.3V`. The housing is not keyed and fits either way round, so check that before you push it on: [the limit switch lead]({{ '/hardware/helpers/limit-switch-lead/#putting-the-housing-on-the-board' | relative_url }}) shows it.

At the switch end, push the two #187 tabs onto the switch's `COM` and `NC` terminals. The switch has three tabs and one stays empty. Wired this way the circuit is closed while the lever is free and opens when the chute presses it, which is what the machine expects. If homing runs the wrong way round later, the setting is in the software, not the wiring.

<div class="callout callout-warning">
  <span class="callout-icon" aria-hidden="true">⚠</span>
  <p><b>Board v1.4.1: the switch socket is different.</b> <code>J5</code> is a 2-pin latching Dupont socket printed <code>LIMIT SWITCH</code>, and there is no <code>J6</code> and no <code>3.3V</code> pin. The 3-pin housing on <code>LIM1</code> does not fit it. The limit switch lead page has the 2-pin version.</p>
</div>

{% include step.html n="4" title="Plug in the three camera lamps" %}

The board has four LED ports. The fan in the housing lid is already on one of them, so the three [camera lamps]({{ '/hardware/assembly/feeder/camera-lamp/' | relative_url }}) take the other three: `LED2` and `LED2a` on C2, `LED3` and `LED3a` on C3, and `LED4` and `LED4a` on the classification channel (C4). Any lamp can go on any of the three ports. Each lamp comes with a [prepared LED strip]({{ '/hardware/helpers/led-strip/' | relative_url }}) and a board cable (`LED2a` to `LED4a`) of about 920 mm (36 in) of 22 AWG (0.33 mm²) with the Dupont housing on one end. The barrel plug on the strip's pigtail (`LED2` to `LED4`) and the matching socket on the cable's other end are optional but recommended: they make maintenance easier, because the lamp's power can be disconnected close to the lamp. Without them the cable runs straight to the strip.

<table class="stack-table">
  <thead><tr><th>Port</th><th>Printed on the board</th><th>What goes on it</th></tr></thead>
  <tbody>
    <tr><td data-label="Port"><code>J8</code></td><td data-label="Printed on the board"><code>LED_0_1</code></td><td data-label="What goes on it">Camera lamp</td></tr>
    <tr><td data-label="Port"><code>J9</code></td><td data-label="Printed on the board"><code>LED_0_2</code></td><td data-label="What goes on it">Camera lamp</td></tr>
    <tr><td data-label="Port"><code>J10</code></td><td data-label="Printed on the board"><code>LED_1_1</code></td><td data-label="What goes on it">Camera lamp</td></tr>
    <tr><td data-label="Port"><code>J11</code></td><td data-label="Printed on the board"><code>LED_1_2</code></td><td data-label="What goes on it">The housing fan, fitted on the housing page</td></tr>
  </tbody>
</table>

The board prints `+V` beside the pin on the square pad of each port and `GND` beside the round one. The red wire goes to `+V`. The Dupont housing has no key and fits either way up, but the arrow moulded on it always marks the black (ground) wire on every lead here, so push it on with the arrow end over `GND`.

<div class="callout callout-warning">
  <span class="callout-icon" aria-hidden="true">⚠</span>
  <p><b>Board v1.4.1 has three LED and fan ports, not four.</b> They are <code>J8</code> to <code>J10</code>, printed <code>LED_0_1</code>, <code>LED_0_2</code> and <code>LED_1_1</code>. Each has a JST XA socket beside it wired to the same output (<code>J11</code>, <code>J15</code>, <code>J14</code>), which is an alternative plug for that port, not a fourth output. The three lamps and the fan need four.</p>
</div>

<div class="callout">
  <span class="callout-icon" aria-hidden="true">›</span>
  <p><b>Four ports, two switches (v1.3).</b> <code>J8</code> and <code>J9</code> turn on and off together, and so do <code>J10</code> and <code>J11</code>. So one lamp always comes on with the fan. Which lamp is on which output is picked in the software later, on the LED button for each channel.</p>
</div>

On a v1.3 board, the solder jumper beside each of these three ports should already be bridged, from [preparing the control board]({{ '/hardware/electronics/installation/control-board-prep/' | relative_url }}), step 4. If you skipped it, do it before the lamps go on: the 180 Ω resistor in each port is there for a bare LED board and only dims a strip. Boards from v1.4 have no resistor and no jumper.

**Plugging one in.** Push the 2-pin 2.54 mm (0.1 in) Dupont housing on the board cable (`LED2a` to `LED4a`) onto the port, red to `+V`, [metering which pin that is]({{ '/hardware/helpers/multimeter/' | relative_url }}#continuity-for-tracing-a-cable) first. If you fitted the plug and socket, push the lamp's barrel plug into the socket on the other end of that cable. Cable-tie the pair along whatever it runs down so it is not left hanging.

**The barrel pair is optional but recommended, and it makes maintenance easier.** It is the point where a lamp comes off, so the power to a lamp can be disconnected close to the lamp and the lamp unplugged without unwiring the board end. It is the same 5.5 mm (0.217 in) × 2.1 mm (0.083 in) size as a PSU output jack, so check what you are plugging into.

**Then assign the output in software**: Settings, the channel, the LED button, pick which output that lamp is on and set the brightness. **Nothing lights until an output is assigned.** The lamps' board cables are `LED2a` to `LED4a`, and their pigtails `LED2` to `LED4`, in the [cable schedule]({{ '/hardware/parts/harness-order/' | relative_url }}), which still draws every drop split at a barrel jack.

{% include step.html n="5" title="Connect the layer boards: the ribbons (RIB1, RIB2) and the door servos" %}

Every layer has a [layer adapter board]({{ '/hardware/assembly/distribution/chute/pcb/' | relative_url }}), and the boards are chained one after another. A long ribbon (`RIB1`) runs from the control board to the first board, a short ribbon (`RIB2`) joins each board to the one below it, and each board has its own layer's door servo plugged into it.

The ribbons between the boards and the servos are plugged in while the chute tower is built, because the sockets are hard to reach once it is in the frame. This step shows every connection, so you can plug in whatever is still loose and check the rest. What is left to do here is `RIB1`.

<figure class="harness-figure">
  <div class="diagram diagram-wide">
    <svg viewBox="0 0 930 600" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Cabling of a three-layer machine: a long ribbon RIB1 from J17 on the control board to J3 of the layer 1 board, a short ribbon RIB2 from J4 of each board to J3 of the next, J4 on the last board left empty, and a servo lead from each door servo into J5 of its own layer's board">
      <rect x="80" y="20" width="260" height="70" rx="6" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/>
      <text x="210.0" y="52.0" font-size="12" font-weight="700" text-anchor="middle" fill="var(--ink)">Control board</text>
      <text x="210.0" y="70.0" font-size="11" font-weight="400" text-anchor="middle" fill="var(--muted)">basically board v1.3</text>
      <rect x="170.0" y="90.0" width="80.0" height="12.0" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <text x="160.0" y="100.0" font-size="12" font-weight="700" text-anchor="end" fill="var(--ink)">J17</text>
      <rect x="190" y="102" width="40" height="58" fill="var(--bg)" stroke="var(--ink)" stroke-width="1"/>
      <path d="M203 102 L203 160" stroke="var(--muted)" stroke-width="1"/>
      <path d="M210 102 L210 160" stroke="var(--muted)" stroke-width="1"/>
      <path d="M217 102 L217 160" stroke="var(--muted)" stroke-width="1"/>
      <text x="246.0" y="129.0" font-size="12" font-weight="700" text-anchor="start" fill="var(--ink)">RIB1</text>
      <text x="246.0" y="144.0" font-size="11" font-weight="400" text-anchor="start" fill="var(--muted)">long ribbon, J17 to J3 of layer 1</text>
      <rect x="80" y="172" width="260" height="70" rx="6" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/>
      <text x="210.0" y="202.0" font-size="12" font-weight="700" text-anchor="middle" fill="var(--ink)">Layer adapter board, layer 1</text>
      <text x="210.0" y="220.0" font-size="11" font-weight="400" text-anchor="middle" fill="var(--muted)">top of the stack</text>
      <rect x="170.0" y="160.0" width="80.0" height="12.0" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <text x="160.0" y="170.0" font-size="12" font-weight="700" text-anchor="end" fill="var(--ink)">J3 · in</text>
      <rect x="170.0" y="242.0" width="80.0" height="12.0" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <text x="160.0" y="252.0" font-size="12" font-weight="700" text-anchor="end" fill="var(--ink)">J4 · out</text>
      <rect x="190" y="254" width="40" height="56" fill="var(--bg)" stroke="var(--ink)" stroke-width="1"/>
      <path d="M203 254 L203 310" stroke="var(--muted)" stroke-width="1"/>
      <path d="M210 254 L210 310" stroke="var(--muted)" stroke-width="1"/>
      <path d="M217 254 L217 310" stroke="var(--muted)" stroke-width="1"/>
      <text x="246.0" y="280.0" font-size="12" font-weight="700" text-anchor="start" fill="var(--ink)">RIB2</text>
      <text x="246.0" y="295.0" font-size="11" font-weight="400" text-anchor="start" fill="var(--muted)">short ribbon, J4 to J3 of the next board</text>
      <rect x="340.0" y="197.0" width="14.0" height="20.0" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <path d="M354 207 L640 207" stroke="var(--muted)" stroke-width="1" fill="none"/>
      <text x="366.0" y="185.0" font-size="12" font-weight="700" text-anchor="start" fill="var(--ink)">J5 · servo lead, fixed to the servo</text>
      <text x="366.0" y="200.0" font-size="11" font-weight="400" text-anchor="start" fill="var(--muted)">orange to PWM, red to V+, brown to GND</text>
      <rect x="640" y="183" width="190" height="48" rx="6" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/>
      <text x="735.0" y="203.0" font-size="12" font-weight="700" text-anchor="middle" fill="var(--ink)">Door servo, layer 1</text>
      <text x="735.0" y="220.0" font-size="11" font-weight="400" text-anchor="middle" fill="var(--muted)">MG995</text>
      <rect x="80" y="322" width="260" height="70" rx="6" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/>
      <text x="210.0" y="352.0" font-size="12" font-weight="700" text-anchor="middle" fill="var(--ink)">Layer adapter board, layer 2</text>
      <text x="210.0" y="370.0" font-size="11" font-weight="400" text-anchor="middle" fill="var(--muted)"></text>
      <rect x="170.0" y="310.0" width="80.0" height="12.0" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <text x="160.0" y="320.0" font-size="12" font-weight="700" text-anchor="end" fill="var(--ink)">J3 · in</text>
      <rect x="170.0" y="392.0" width="80.0" height="12.0" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <text x="160.0" y="402.0" font-size="12" font-weight="700" text-anchor="end" fill="var(--ink)">J4 · out</text>
      <rect x="190" y="404" width="40" height="56" fill="var(--bg)" stroke="var(--ink)" stroke-width="1"/>
      <path d="M203 404 L203 460" stroke="var(--muted)" stroke-width="1"/>
      <path d="M210 404 L210 460" stroke="var(--muted)" stroke-width="1"/>
      <path d="M217 404 L217 460" stroke="var(--muted)" stroke-width="1"/>
      <text x="246.0" y="430.0" font-size="12" font-weight="700" text-anchor="start" fill="var(--ink)">RIB2</text>
      <text x="246.0" y="445.0" font-size="11" font-weight="400" text-anchor="start" fill="var(--muted)">short ribbon, J4 to J3 of the next board</text>
      <rect x="340.0" y="347.0" width="14.0" height="20.0" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <path d="M354 357 L640 357" stroke="var(--muted)" stroke-width="1" fill="none"/>
      <text x="366.0" y="335.0" font-size="12" font-weight="700" text-anchor="start" fill="var(--ink)">J5 · servo lead, fixed to the servo</text>
      <text x="366.0" y="350.0" font-size="11" font-weight="400" text-anchor="start" fill="var(--muted)">orange to PWM, red to V+, brown to GND</text>
      <rect x="640" y="333" width="190" height="48" rx="6" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/>
      <text x="735.0" y="353.0" font-size="12" font-weight="700" text-anchor="middle" fill="var(--ink)">Door servo, layer 2</text>
      <text x="735.0" y="370.0" font-size="11" font-weight="400" text-anchor="middle" fill="var(--muted)">MG995</text>
      <rect x="80" y="472" width="260" height="70" rx="6" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/>
      <text x="210.0" y="502.0" font-size="12" font-weight="700" text-anchor="middle" fill="var(--ink)">Layer adapter board, layer 3</text>
      <text x="210.0" y="520.0" font-size="11" font-weight="400" text-anchor="middle" fill="var(--muted)">bottom of the stack</text>
      <rect x="170.0" y="460.0" width="80.0" height="12.0" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <text x="160.0" y="470.0" font-size="12" font-weight="700" text-anchor="end" fill="var(--ink)">J3 · in</text>
      <rect x="170.0" y="542.0" width="80.0" height="12.0" rx="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="1" stroke-dasharray="3 3"/>
      <text x="160.0" y="552.0" font-size="12" font-weight="700" text-anchor="end" fill="var(--ink)">J4 · nothing plugged in</text>
      <rect x="340.0" y="497.0" width="14.0" height="20.0" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <path d="M354 507 L640 507" stroke="var(--muted)" stroke-width="1" fill="none"/>
      <text x="366.0" y="485.0" font-size="12" font-weight="700" text-anchor="start" fill="var(--ink)">J5 · servo lead, fixed to the servo</text>
      <text x="366.0" y="500.0" font-size="11" font-weight="400" text-anchor="start" fill="var(--muted)">orange to PWM, red to V+, brown to GND</text>
      <rect x="640" y="483" width="190" height="48" rx="6" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/>
      <text x="735.0" y="503.0" font-size="12" font-weight="700" text-anchor="middle" fill="var(--ink)">Door servo, layer 3</text>
      <text x="735.0" y="520.0" font-size="11" font-weight="400" text-anchor="middle" fill="var(--muted)">MG995</text>
      <text x="916.0" y="590.0" font-size="10" font-weight="400" text-anchor="end" fill="var(--muted)">A three-layer machine, not to scale. Each further layer adds one board, one servo and one RIB2 ribbon.</text>
    </svg>
  </div>
  <figcaption>The ribbons and the servo leads of a three-layer machine. Red outlines are the sockets a cable plugs into.</figcaption>
</figure>

Each board has the same three sockets. They are drawn from above, the way you look at the board on the chute.

<figure class="harness-figure">
  <div class="diagram diagram-wide">
    <svg viewBox="0 0 930 450.0" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Top view of the layer adapter board with the three sockets a cable plugs into labelled: the 16-pin ribbon sockets J3 for the ribbon coming in and J4 for the ribbon going on, and the 3-pin servo header J5 printed GND, V+ and PWM">
      <rect x="190.0" y="40.0" width="490.0" height="350.0" rx="49.0" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/>
      <circle cx="239.0" cy="89.0" r="11.9" fill="var(--bg)" stroke="var(--ink)" stroke-width="1"/>
      <circle cx="631.0" cy="89.0" r="11.9" fill="var(--bg)" stroke="var(--ink)" stroke-width="1"/>
      <circle cx="239.0" cy="341.0" r="11.9" fill="var(--bg)" stroke="var(--ink)" stroke-width="1"/>
      <circle cx="631.0" cy="341.0" r="11.9" fill="var(--bg)" stroke="var(--ink)" stroke-width="1"/>
      <rect x="388.8" y="65.2" width="195.3" height="42.0" rx="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="1" stroke-dasharray="3 3"/>
      <text x="486.4" y="90.2" font-size="10" font-weight="400" text-anchor="middle" fill="var(--muted)">J1</text>
      <rect x="287.3" y="65.2" width="89.6" height="42.0" rx="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="1" stroke-dasharray="3 3"/>
      <text x="332.1" y="90.2" font-size="10" font-weight="400" text-anchor="middle" fill="var(--muted)">J6</text>
      <rect x="388.8" y="317.2" width="195.3" height="47.6" rx="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="1" stroke-dasharray="3 3"/>
      <text x="486.4" y="345.0" font-size="10" font-weight="400" text-anchor="middle" fill="var(--muted)">J2</text>
      <rect x="287.3" y="317.2" width="89.6" height="47.6" rx="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="1" stroke-dasharray="3 3"/>
      <text x="332.1" y="345.0" font-size="10" font-weight="400" text-anchor="middle" fill="var(--muted)">J7</text>
      <rect x="387.4" y="125.4" width="198.1" height="65.1" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <circle cx="424.2" cy="149.1" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="442.0" cy="149.1" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="459.8" cy="149.1" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="477.6" cy="149.1" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="495.3" cy="149.1" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="513.1" cy="149.1" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="530.9" cy="149.1" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="548.7" cy="149.1" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="424.2" cy="166.8" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="442.0" cy="166.8" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="459.8" cy="166.8" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="477.6" cy="166.8" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="495.3" cy="166.8" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="513.1" cy="166.8" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="530.9" cy="166.8" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="548.7" cy="166.8" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <text x="381.4" y="161.9" font-size="11" font-weight="700" text-anchor="end" fill="var(--ink)">J3</text>
      <rect x="387.4" y="238.1" width="198.1" height="63.7" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <circle cx="424.2" cy="261.1" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="442.0" cy="261.1" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="459.8" cy="261.1" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="477.6" cy="261.1" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="495.3" cy="261.1" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="513.1" cy="261.1" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="530.9" cy="261.1" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="548.7" cy="261.1" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="424.2" cy="278.8" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="442.0" cy="278.8" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="459.8" cy="278.8" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="477.6" cy="278.8" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="495.3" cy="278.8" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="513.1" cy="278.8" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="530.9" cy="278.8" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <circle cx="548.7" cy="278.8" r="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <text x="381.4" y="273.9" font-size="11" font-weight="700" text-anchor="end" fill="var(--ink)">J4</text>
      <rect x="265.6" y="228.3" width="82.6" height="53.9" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <circle cx="338.8" cy="238.1" r="2.2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <path d="M269.8 238.1 L330.0 238.1" stroke="var(--ink)" stroke-width="1"/>
      <text x="262.8" y="242.1" font-size="10" font-weight="400" text-anchor="end" fill="var(--muted)">GND</text>
      <circle cx="338.8" cy="255.6" r="2.2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <path d="M269.8 255.6 L330.0 255.6" stroke="var(--ink)" stroke-width="1"/>
      <text x="262.8" y="259.6" font-size="10" font-weight="400" text-anchor="end" fill="var(--muted)">V+</text>
      <circle cx="338.8" cy="273.1" r="2.2" fill="var(--bg)" stroke="var(--ink)" stroke-width="0.8"/>
      <path d="M269.8 273.1 L330.0 273.1" stroke="var(--ink)" stroke-width="1"/>
      <text x="262.8" y="277.1" font-size="10" font-weight="400" text-anchor="end" fill="var(--muted)">PWM</text>
      <path d="M585.5 157.9 L702.0 157.9" stroke="var(--muted)" stroke-width="1" fill="none"/>
      <text x="708.0" y="143.9" font-size="12" font-weight="700" text-anchor="start" fill="var(--ink)">J3 · 16-pin ribbon, in</text>
      <text x="708.0" y="158.9" font-size="11" font-weight="400" text-anchor="start" fill="var(--muted)">RIB1 from the control board on the first</text>
      <text x="708.0" y="173.9" font-size="11" font-weight="400" text-anchor="start" fill="var(--muted)">layer, RIB2 from the board above on the rest</text>
      <path d="M585.5 269.2 L702.0 269.2" stroke="var(--muted)" stroke-width="1" fill="none"/>
      <text x="708.0" y="255.2" font-size="12" font-weight="700" text-anchor="start" fill="var(--ink)">J4 · 16-pin ribbon, out</text>
      <text x="708.0" y="270.2" font-size="11" font-weight="400" text-anchor="start" fill="var(--muted)">RIB2 on to J3 of the board below,</text>
      <text x="708.0" y="285.2" font-size="11" font-weight="400" text-anchor="start" fill="var(--muted)">nothing on the last layer</text>
      <path d="M275.4 228.3 L275.4 152.0 L168.0 152.0" stroke="var(--muted)" stroke-width="1" fill="none"/>
      <text x="162.0" y="138.0" font-size="12" font-weight="700" text-anchor="end" fill="var(--ink)">J5 · servo header</text>
      <text x="162.0" y="153.0" font-size="11" font-weight="400" text-anchor="end" fill="var(--muted)">the door servo's own</text>
      <text x="162.0" y="168.0" font-size="11" font-weight="400" text-anchor="end" fill="var(--muted)">3-pin plug, slid on</text>
      <text x="162.0" y="183.0" font-size="11" font-weight="400" text-anchor="end" fill="var(--muted)">from the left</text>
      <text x="916.0" y="434.0" font-size="10" font-weight="400" text-anchor="end" fill="var(--muted)">Dashed outlines are unused footprints with no connector fitted. Nothing plugs into them.</text>
    </svg>
  </div>
  <figcaption>The layer adapter board from above. Red outlines are the sockets a cable plugs into.</figcaption>
</figure>

<table class="stack-table">
  <thead><tr><th>Socket</th><th>Printed beside it</th><th>What goes on it</th><th>Cable end</th></tr></thead>
  <tbody>
    <tr><td data-label="Socket"><code>J3</code></td><td data-label="Printed beside it"><code>J3</code></td><td data-label="What goes on it">The ribbon coming in: <code>RIB1</code> on the first layer's board, <code>RIB2</code> from the board above on every other</td><td data-label="Cable end">16-pin IDC, keyed</td></tr>
    <tr><td data-label="Socket"><code>J4</code></td><td data-label="Printed beside it"><code>J4</code></td><td data-label="What goes on it">The ribbon going on: <code>RIB2</code> to <code>J3</code> of the board below. Empty on the last layer's board</td><td data-label="Cable end">16-pin IDC, keyed</td></tr>
    <tr><td data-label="Socket"><code>J5</code></td><td data-label="Printed beside it"><code>GND</code>, <code>V+</code>, <code>PWM</code></td><td data-label="What goes on it">This layer's door servo</td><td data-label="Cable end">3 pins, plug on the servo's own lead</td></tr>
  </tbody>
</table>

**`RIB1`.** One flat 16-pin ribbon, 1.2 to 1.5 m (47 to 59 in), runs from `J17` on the control board down to `J3` on the first layer board in the chute stack. Both ends are keyed, so it only goes in one way up.

**`RIB2`.** One 300 mm (12 in) ribbon runs from `J4` of each board to `J3` of the board below it, so a machine with three layers has two of them. Both ends are keyed. `J4` of the last board stays empty.

<div class="callout callout-warning">
  <span class="callout-icon" aria-hidden="true">⚠</span>
  <p><b><code>J3</code> is the way in and <code>J4</code> the way out, and the board prints nothing but the two names.</b> A board fed on <code>J4</code> gets no signal at all, and every layer below it moves the wrong door.</p>
</div>

**The door servo.** The servo's own lead (300 mm, 12 in) is fixed to the servo and ends in a 3-pin plug. It goes on `J5`, the three pins that lie flat along the board, so the plug slides on from the side away from the ribbon sockets. The board prints `GND`, `V+` and `PWM` beside the pins, and the pin on the square pad is `PWM`. The brown wire goes to `GND`, the red wire to `V+` and the orange wire to `PWM`. The pins have no key, so a plug fits either way round: go by the print and the wire colours. The control board has a `J5` too, the limit switch header in step 3. This one is on the layer board.

{% include step.html n="6" title="Power the USB hub (PWR2)" %}

The hub has its own 2-pin screw terminal for power, on its circuit board. The two wires of the plug's lead (`PWR2`) go in there. Do this with the PSU box not plugged in to the mains.

<ol class="numbered-steps">
  <li>Plug the barrel plug into a free 24 V jack on the PSU box. Push it fully home.</li>
  <li>Find out which of the plug's two wires is the <b>+</b> wire. Inside the plug's barrel there is a centre contact. The outer metal sleeve is the other contact. Touch one multimeter probe to the centre contact and the other to the end of each wire in turn, with the <a href="{{ '/hardware/helpers/multimeter/' | relative_url }}#continuity-for-tracing-a-cable">multimeter on continuity</a>. The wire that beeps is <b>+</b>. Mark it, for example with a piece of tape.</li>
  <li>If the two wires do not already have bare ends, cut off a little of the plastic from the end of each so the bare copper is long enough to go all the way into the terminal.</li>
  <li>On the hub's circuit board, find the 2-pin terminal. The board prints <code>+</code> and <code>-</code> next to it. Loosen both screws a few turns.</li>
  <li>Push the <b>+</b> wire into the opening marked <code>+</code> and the other wire into the opening marked <code>-</code>. Push each one in until no bare copper shows outside the terminal.</li>
  <li>Tighten both screws, then give each wire a gentle pull. If a wire moves, tighten the screw more.</li>
</ol>

The plug's own lead (`PWR2`), about 310 mm (12 in) with the plug, is long enough when the Orange Pi housing, which carries the hub on its roof, is bolted next to the PSU box as in the <a href="{{ '/hardware/electronics/installation/' | relative_url }}#bolting-the-enclosures-to-the-frame">frame drawing</a>.

<div class="callout">
  <span class="callout-icon" aria-hidden="true">›</span>
  <p><b>If you mounted the two housings further apart and the lead does not reach,</b> buy a ready-made lead (`PWR2`) with a 5.5 mm (0.217 in) x 2.1 mm (0.083 in) barrel plug at each end, centre contact +24 V at both ends (it is listed in the parts above as the alternative). Plug one end into the PSU box and the other into the round DC socket on the hub. The terminal stays empty, so skip points 2 to 6 of the list above.</p>
</div>

{% include step.html n="7" title="Plug in the USB (USB2 to USB6): the Pico, the hub, the Orange Pi and the cameras" %}

The Orange Pi talks to the control board over USB, through the powered hub. The three cameras are on the same hub.

<figure class="harness-figure">
  <div class="diagram diagram-wide">
    <svg viewBox="0 0 930 580" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Top view of the Orange Pi 5 with the ports this build uses labelled: the USB-C marked PWR IN, the upper USB 3.0 port, the LAN socket, the microSD slot, the 26-pin header and the 2-pin FAN connector">
      <rect x="200.0" y="60.0" width="540.0" height="334.8" rx="6" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/>
      <rect x="221.6" y="68.1" width="183.6" height="18.9" rx="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="1"/>
      <text x="313.4" y="103.2" font-size="10" text-anchor="middle" fill="var(--muted)">26-pin header</text>
      <rect x="432.2" y="68.1" width="48.6" height="16.2" rx="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="1"/>
      <text x="456.5" y="103.2" font-size="10" text-anchor="middle" fill="var(--muted)">debug UART</text>
      <rect x="194.6" y="108.6" width="59.4" height="59.4" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <rect x="227.0" y="359.7" width="59.4" height="35.1" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <rect x="300.4" y="365.1" width="38.3" height="29.7" rx="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="1"/>
      <rect x="351.2" y="351.6" width="73.4" height="43.2" rx="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="1"/>
      <rect x="453.8" y="362.4" width="47.5" height="32.4" rx="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="1"/>
      <rect x="513.2" y="367.8" width="81.0" height="27.0" rx="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="1"/>
      <rect x="605.0" y="367.8" width="64.8" height="27.0" rx="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="1"/>
      <text x="387.9" y="340.8" font-size="10" text-anchor="middle" fill="var(--muted)">HDMI</text>
      <text x="477.6" y="340.8" font-size="10" text-anchor="middle" fill="var(--muted)">TYPE-C</text>
      <text x="553.7" y="354.3" font-size="10" text-anchor="middle" fill="var(--muted)">LCD</text>
      <text x="637.4" y="354.3" font-size="10" text-anchor="middle" fill="var(--muted)">CAM</text>
      <rect x="675.2" y="108.6" width="70.2" height="49.7" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <rect x="675.2" y="158.3" width="70.2" height="49.7" rx="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="1"/>
      <rect x="675.2" y="227.4" width="70.2" height="91.8" rx="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="1"/>
      <rect x="675.2" y="332.7" width="70.2" height="51.3" rx="2" fill="var(--bg)" stroke="var(--ink)" stroke-width="1"/>
      <rect x="610.4" y="292.2" width="21.6" height="21.6" rx="2" fill="var(--surface)" stroke="var(--primary)" stroke-width="2"/>
      <path d="M256.7 394.8 L256.7 438.0" stroke="var(--muted)" stroke-width="1" fill="none"/>
      <text x="256.7" y="475.8" font-size="12" font-weight="700" text-anchor="middle" fill="var(--ink)">PWR IN</text>
      <text x="256.7" y="490.8" font-size="11" font-weight="400" text-anchor="middle" fill="var(--muted)">USB-C, from the</text>
      <text x="256.7" y="505.8" font-size="11" font-weight="400" text-anchor="middle" fill="var(--muted)">24 V to 5 V buck</text>
      <path d="M477.6 394.8 L477.6 438.0" stroke="var(--muted)" stroke-width="1" fill="none"/>
      <text x="477.6" y="475.8" font-size="10" text-anchor="middle" fill="var(--muted)">not the power port</text>
      <path d="M745.4 132.9 L785.4 132.9" stroke="var(--muted)" stroke-width="1" fill="none"/>
      <text x="791.4" y="114.0" font-size="12" font-weight="700" text-anchor="start" fill="var(--ink)">UP: USB 3.0</text>
      <text x="791.4" y="129.0" font-size="11" font-weight="400" text-anchor="start" fill="var(--muted)">to the USB hub</text>
      <path d="M745.4 183.1 L785.4 183.1" stroke="var(--muted)" stroke-width="1" fill="none"/>
      <text x="791.4" y="200.4" font-size="12" font-weight="700" text-anchor="start" fill="var(--ink)">DOWN: USB 2.0</text>
      <text x="791.4" y="215.4" font-size="11" font-weight="400" text-anchor="start" fill="var(--muted)">spare</text>
      <path d="M745.4 270.6 L785.4 270.6" stroke="var(--muted)" stroke-width="1" fill="none"/>
      <text x="791.4" y="286.8" font-size="12" font-weight="700" text-anchor="start" fill="var(--ink)">LAN</text>
      <text x="791.4" y="301.8" font-size="11" font-weight="400" text-anchor="start" fill="var(--muted)">wired network, optional</text>
      <path d="M745.4 357.0 L785.4 357.0" stroke="var(--muted)" stroke-width="1" fill="none"/>
      <text x="791.4" y="373.2" font-size="12" font-weight="700" text-anchor="start" fill="var(--ink)">USB 2.0</text>
      <text x="791.4" y="388.2" font-size="11" font-weight="400" text-anchor="start" fill="var(--muted)">spare</text>
      <path d="M194.6 138.3 L154.6 138.3" stroke="var(--muted)" stroke-width="1" fill="none"/>
      <text x="148.6" y="119.4" font-size="12" font-weight="700" text-anchor="end" fill="var(--ink)">microSD</text>
      <text x="148.6" y="134.4" font-size="11" font-weight="400" text-anchor="end" fill="var(--muted)">the SorterOS card,</text>
      <text x="148.6" y="149.4" font-size="11" font-weight="400" text-anchor="end" fill="var(--muted)">at software setup</text>
      <path d="M610.4 303.0 L594.4 303.0 L594.4 249.0 L459.2 249.0" stroke="var(--muted)" stroke-width="1" fill="none"/>
      <text x="448.4" y="238.2" font-size="12" font-weight="700" text-anchor="end" fill="var(--ink)">FAN · 5 V, 2-pin</text>
      <text x="448.4" y="253.2" font-size="11" font-weight="400" text-anchor="end" fill="var(--muted)">see the note below</text>
      <text x="313.4" y="122.1" font-size="10" text-anchor="middle" fill="var(--muted)">5 V on pins 2 and 4</text>
    </svg>
  </div>
  <figcaption>The Orange Pi 5 from above, in the same orientation as the photo on the <a href="{{ '/hardware/orange-pi-5/' | relative_url }}">Orange Pi 5</a> page. Only the sockets this build uses are marked.</figcaption>
</figure>

<ol class="numbered-steps">
  <li>Plug the buck converter's USB-C lead into the socket the board prints <code>PWR IN</code>. <b>The Pi has two USB-C sockets that look the same</b> and only the one marked <code>PWR IN</code> is a power input. The other is USB 3.1 and DisplayPort, with no power function. Check that the converter is putting out 5 V before it goes anywhere near the Pi, as under <b>Check the lead</b> on <a href="{{ '/hardware/helpers/pi-24v-lead/' | relative_url }}#check-the-lead">Make the Orange Pi's 24 V lead</a> (<code>PWR3</code>).</li>
  <li>Run a USB cable (<code>USB6</code>) from the Pico's micro USB socket to any port on the hub.</li>
  <li>Run a USB cable (<code>USB5</code>) from the hub to the port marked <code>UP USB3.0</code> on the Pi, the upper of the two stacked sockets. The hub comes with a USB-A to USB-A lead for this.</li>
  <li>Plug the three cameras into the three remaining hub ports. Each one arrives with its own detachable USB lead, separate from the cable of the lamp it sits on: the <b>IMX415 4K</b> module on the <a href="{{ '/hardware/assembly/feeder/camera-lamp/classification-camera-lamp/' | relative_url }}">classification camera lamp</a> on C4 (<code>USB4</code>), and the two <b>OV9732 720p</b> modules on the C2 (<code>USB2</code>) and C3 (<code>USB3</code>) <a href="{{ '/hardware/assembly/feeder/camera-lamp/feeder-camera-lamp/' | relative_url }}">feeder camera lamps</a>.</li>
</ol>

That fills the hub: three cameras and the Pico, no spare port.

<div class="callout">
  <span class="callout-icon" aria-hidden="true">›</span>
  <p><b>They have to be data cables.</b> Many short USB cables carry power only and nothing will appear on the Pi. Use the powered hub as well: a hub running off the Pi's own power has been seen to brown the Pi out and crash it.</p>
</div>

{% include step.html n="8" title="Check it over, then plug it in" %}

Before the machine sees mains:

<ol class="numbered-steps">
  <li>All three DC leads (<code>PWR1</code> to <code>PWR3</code>) are in their jacks, and the PSU box is closed.</li>
  <li>At the hub's power terminal, the wire from the plug's centre contact is under <code>+</code>, and neither wire pulls out.</li>
  <li>Every stepper plug is fully home, and no plug is hanging on one contact.</li>
  <li>The ribbon (<code>RIB1</code>) goes from the board to <code>J3</code> of the first layer board, and down the stack on the layer ribbons (<code>RIB2</code>), <code>J4</code> to <code>J3</code>.</li>
  <li>Each layer's door servo is on <code>J5</code> of its own board, the brown wire at the <code>GND</code> end.</li>
  <li>Nothing is resting on the fan blades.</li>
</ol>

Then plug in the mains lead (`AC1`) and switch the inlet switch on. The red power light on the Orange Pi comes on. The fan in the housing lid does not run yet, because the software switches it.

## The finished result

Every cable between the three boxes in, and the machine switched on for the first time.

<div class="img-placeholder">Image coming: the three enclosures bolted to the hex frame with every cable run between them, the ribbon dropping into the chute stack and the Orange Pi's red LED lit</div>

Next: [software setup]({{ '/hardware/software-setup/' | relative_url }}), which installs SorterOS on the Orange Pi and hands off to the [SorterOS]({{ '/sorter/' | relative_url }}) section, where the control board is flashed and the setup wizard asks you which output each lamp and each stepper is on.
