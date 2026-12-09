---
layout: default
title: Connecting the control board, v1.3
type: reference
section: hardware
slug: electronics-connecting-board-v1-3
kicker: Electronics, Connecting the components (archive)
lede: Archive page for builders with a basically board v1.3: its labels, sockets and plugs, and what changed on v1.4 and v1.4.1.
permalink: /hardware/electronics/connecting-board-v1-3/
author: dognobs
---

For the board you are building on, use the matching table. v1.4 and v1.4.1 are on [Connecting the components]({{ '/hardware/electronics/connecting/' | relative_url }}#labels-and-plugs-at-a-glance-board-v14). Each cable carries its label at both ends, except `CHU1`, which is fixed to its motor and needs one at the board end only. The label sheets and folding steps are on [Labelling the cables]({{ '/hardware/helpers/cable-labels/' | relative_url }}).

## Board v1.3: labels and plugs

<table class="stack-table stack-table-long">
  <thead><tr><th>Label</th><th>Cable</th><th>Board socket</th><th>Plug you can use</th></tr></thead>
  <tbody>
    <tr><td data-label="Label"><code>PWR1</code></td><td data-label="Cable">24 V power</td><td data-label="Board socket"><code>J1</code></td><td data-label="Plug you can use">JST-VH 2-pin. Pin 1 is +24 V (red), pin 2 is ground.</td></tr>
    <tr><td data-label="Label"><code>STP1</code></td><td data-label="Cable">Stepper, C1</td><td data-label="Board socket"><code>J27</code> (<code>Stepper_A3</code>)</td><td data-label="Plug you can use">JST-PH 4-pin, or a 4-pin Dupont housing on <code>J28</code> beside it.</td></tr>
    <tr><td data-label="Label"><code>STP2</code></td><td data-label="Cable">Stepper, C2</td><td data-label="Board socket"><code>J39</code> (<code>Stepper_A6</code>)</td><td data-label="Plug you can use">JST-PH 4-pin, or a 4-pin Dupont housing on <code>J40</code>.</td></tr>
    <tr><td data-label="Label"><code>STP3</code></td><td data-label="Cable">Stepper, C3</td><td data-label="Board socket"><code>J31</code> (<code>Stepper_A4</code>)</td><td data-label="Plug you can use">JST-PH 4-pin, or a 4-pin Dupont housing on <code>J32</code>.</td></tr>
    <tr><td data-label="Label"><code>STP4</code></td><td data-label="Cable">Stepper, C4</td><td data-label="Board socket"><code>J35</code> (<code>Stepper_A5</code>)</td><td data-label="Plug you can use">JST-PH 4-pin, or a 4-pin Dupont housing on <code>J36</code>.</td></tr>
    <tr><td data-label="Label"><code>CHU1</code></td><td data-label="Cable">Chute stepper (label at the board end only)</td><td data-label="Board socket"><code>J23</code> (<code>Stepper_A2</code>)</td><td data-label="Plug you can use">JST-PH 4-pin, or a 4-pin Dupont housing on <code>J24</code>.</td></tr>
    <tr><td data-label="Label"><code>LIM1</code></td><td data-label="Cable">Chute limit switch</td><td data-label="Board socket"><code>J5</code>, printed <code>HALL_SW_0</code></td><td data-label="Plug you can use">3-pin Dupont housing with two positions filled: ground and signal. The empty position goes over the pin printed <code>3.3V</code>.</td></tr>
    <tr><td data-label="Label"><code>LED2a</code> to <code>LED4a</code></td><td data-label="Cable">Camera lamps</td><td data-label="Board socket">Three of <code>J8</code>, <code>J9</code>, <code>J10</code>, <code>J11</code></td><td data-label="Plug you can use">2-pin Dupont, 2.54 mm (0.1 in). Red to <code>+V</code> on the square pad.</td></tr>
    <tr><td data-label="Label"><code>RIB1</code></td><td data-label="Cable">Ribbon to the first layer board</td><td data-label="Board socket"><code>J17</code></td><td data-label="Plug you can use">16-pin IDC, keyed.</td></tr>
  </tbody>
</table>

On every stepper socket, pin 1 is the one on the square pad. A JST-PH housing is keyed and only fits one way; a Dupont housing has no key, so go by the pad.

## Board v1.3: the four LED and fan ports

<table class="stack-table">
  <thead><tr><th>Port</th><th>Printed on the board</th><th>What goes on it</th></tr></thead>
  <tbody>
    <tr><td data-label="Port"><code>J8</code></td><td data-label="Printed on the board"><code>LED_0_1</code></td><td data-label="What goes on it">A camera lamp</td></tr>
    <tr><td data-label="Port"><code>J9</code></td><td data-label="Printed on the board"><code>LED_0_2</code></td><td data-label="What goes on it">A camera lamp</td></tr>
    <tr><td data-label="Port"><code>J10</code></td><td data-label="Printed on the board"><code>LED_1_1</code></td><td data-label="What goes on it">A camera lamp</td></tr>
    <tr><td data-label="Port"><code>J11</code></td><td data-label="Printed on the board"><code>LED_1_2</code></td><td data-label="What goes on it">The housing fan</td></tr>
  </tbody>
</table>

The board prints `+V` beside the pin on the square pad and `GND` beside the round one. `J8` and `J9` turn on and off together, and so do `J10` and `J11`, so one lamp always comes on with the fan.

## What changed on v1.4 and v1.4.1

<table class="stack-table stack-table-long">
  <thead><tr><th></th><th>v1.3</th><th>v1.4 and v1.4.1</th></tr></thead>
  <tbody>
    <tr><td data-label="">LED and fan ports</td><td data-label="v1.3">Four: <code>J8</code> to <code>J11</code>. <code>J8</code> and <code>J9</code> switch together, and so do <code>J10</code> and <code>J11</code>.</td><td data-label="v1.4 and v1.4.1">Three: <code>J8</code> to <code>J10</code>. v1.4.1 also has a JST-XA socket beside each, wired to the same output.</td></tr>
    <tr><td data-label="">LED port resistor</td><td data-label="v1.3">180 &#937; in each port, with a solder jumper beside it. Bridge the jumper before a lamp goes on.</td><td data-label="v1.4 and v1.4.1">None, and no jumper.</td></tr>
    <tr><td data-label="">Limit switch</td><td data-label="v1.3"><code>J5</code>, 3-pin Dupont with two positions filled.</td><td data-label="v1.4 and v1.4.1"><code>J5</code>, 2-pin latching socket printed <code>LIMIT SWITCH</code>. The 3-pin housing does not fit.</td></tr>
    <tr><td data-label="">Stepper driver addresses</td><td data-label="v1.3">Set on jumpers per socket, in <a href="{{ '/hardware/electronics/installation/control-board-prep/' | relative_url }}">preparing the control board</a>.</td><td data-label="v1.4 and v1.4.1">No jumpers.</td></tr>
    <tr><td data-label="">Stepper, 24 V and ribbon sockets</td><td data-label="v1.3">As in the table above.</td><td data-label="v1.4 and v1.4.1">Same sockets and same plugs.</td></tr>
  </tbody>
</table>

Step by step, with the pictures, is on [Connecting the components]({{ '/hardware/electronics/connecting/' | relative_url }}).
