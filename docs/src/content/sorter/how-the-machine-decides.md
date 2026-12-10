---
layout: default
title: How the machine decides when to move
type: explanation
audience: operator
applies_to: Sorter V2 local software
owner: sorter
slug: sorter-how-the-machine-decides
kicker: SorterOS — Operate
author: drautb
lede: The rules that decide when each channel turns, when a piece falls onto the next channel, and when the chute moves. Use it to understand why the machine sits still or pauses, and which setting changes that.
permalink: /sorter/how-the-machine-decides/
warning: >-
  **AI-generated first draft.** Written from SorterOS's own source, not from
  a running machine. Numbers are the defaults. Nobody has checked it against
  a real run yet.
---

Nothing on the machine runs on a timer. Each channel and the chute follow a small set of rules, and each rule asks two things: **where does the camera see the pieces**, and **can the next stage take one**. If the answer is no, that part waits. Most of the pauses you see are one of these rules waiting.

The stages, in the order a piece passes through them:

<ul class="bulleted-list">
  <li><strong>C-channel 1 (C1):</strong> the hopper channel. No camera.</li>
  <li><strong>C-channel 2 and 3 (C2, C3):</strong> the feeder channels. Each has a camera and zones.</li>
  <li><strong>The classification channel (C4):</strong> photographs the piece and drops it into the chute.</li>
  <li><strong>The chute:</strong> aims at a bin and a door opens for the piece.</li>
</ul>

The one rule behind all of it: **a stage only passes a piece on when the stage after it is ready.** So the line sets its own pace, working back from the chute. For what the zones are, see [Zones]({{ '/sorter/zones/' | relative_url }}).

<figure class="harness-figure">
  <div class="diagram diagram-wide">
    <svg viewBox="0 0 930 470" xmlns="http://www.w3.org/2000/svg" role="group" aria-label="Schematic of the four C-channels and the chute. Pieces travel right to left from C1 through C2 and C3 to C4, then into the chute. C2, C3 and C4 each show their drop, precise and exit zones. Hover or focus any part for the rule that applies there." font-family="inherit">
      <defs><marker id="rm-arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="var(--ink)"/></marker></defs>
      <style>.hz{cursor:help;outline:none}.hz .z{transition:opacity .1s}.hz:hover .z,.hz:focus-visible .z{stroke:var(--ink);stroke-width:2}.hz:hover .hl,.hz:focus-visible .hl{stroke:var(--ink);stroke-width:2.5}.hz:focus-visible .hl{stroke-dasharray:4 3}</style>
      <circle cx="825" cy="290" r="78" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/>
      <circle cx="825" cy="290" r="50" fill="var(--bg)" stroke="var(--line)" stroke-width="1"/>
      <circle cx="590" cy="290" r="78" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/>
      <circle cx="590" cy="290" r="50" fill="var(--bg)" stroke="var(--line)" stroke-width="1"/>
      <circle cx="355" cy="290" r="78" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/>
      <circle cx="355" cy="290" r="50" fill="var(--bg)" stroke="var(--line)" stroke-width="1"/>
      <circle cx="120" cy="290" r="78" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/>
      <circle cx="120" cy="290" r="50" fill="var(--bg)" stroke="var(--line)" stroke-width="1"/>
      <g class="hz" tabindex="0" role="img" aria-label="C2 drop zone" data-tip="Drop zone: pieces land here from C1. A piece here is moved along toward the exit. While it holds a piece, C1 stops."><path class="z" d="M614.1 215.8 A78 78 0 0 1 667.0 302.2 L639.4 297.8 A50 50 0 0 0 605.5 242.4 Z" fill="#0055BF" fill-opacity="0.75" stroke="var(--surface)" stroke-width="1"/></g>
      <g class="hz" tabindex="0" role="img" aria-label="C2 precise zone" data-tip="Precise zone: a narrow band just before the exit. A piece here counts as being at the exit."><path class="z" d="M515.4 312.8 A78 78 0 0 1 513.4 304.9 L540.9 299.5 A50 50 0 0 0 542.2 304.6 Z" fill="#B5179E" fill-opacity="0.75" stroke="var(--surface)" stroke-width="1"/></g>
      <g class="hz" tabindex="0" role="img" aria-label="C2 exit zone" data-tip="Exit zone: a piece here is pushed onto C3 in small pulses, but only when C3&#x27;s drop zone is empty. Otherwise C2 holds still. After a piece falls, it pushes nothing for 1.5 s."><path class="z" d="M513.4 304.9 A78 78 0 0 1 517.2 262.0 L543.3 272.1 A50 50 0 0 0 540.9 299.5 Z" fill="#D01012" fill-opacity="0.75" stroke="var(--surface)" stroke-width="1"/></g>
      <g class="hz" tabindex="0" role="img" aria-label="C3 drop zone" data-tip="Drop zone: pieces land here from C2. A piece here is moved toward the exit. While it holds a piece, C2 will not push another onto C3."><path class="z" d="M379.1 215.8 A78 78 0 0 1 432.0 302.2 L404.4 297.8 A50 50 0 0 0 370.5 242.4 Z" fill="#0055BF" fill-opacity="0.75" stroke="var(--surface)" stroke-width="1"/></g>
      <g class="hz" tabindex="0" role="img" aria-label="C3 precise zone" data-tip="Precise zone: a narrow band just before the exit. A piece here counts as being at the exit."><path class="z" d="M280.4 312.8 A78 78 0 0 1 278.4 304.9 L305.9 299.5 A50 50 0 0 0 307.2 304.6 Z" fill="#B5179E" fill-opacity="0.75" stroke="var(--surface)" stroke-width="1"/></g>
      <g class="hz" tabindex="0" role="img" aria-label="C3 exit zone" data-tip="Exit zone: a piece here is pushed onto C4 in small pulses, but only when C4 is ready. Otherwise C3 holds still. After a piece falls, it pushes nothing for 1.5 s."><path class="z" d="M278.4 304.9 A78 78 0 0 1 282.2 262.0 L308.3 272.1 A50 50 0 0 0 305.9 299.5 Z" fill="#D01012" fill-opacity="0.75" stroke="var(--surface)" stroke-width="1"/></g>
      <g class="hz" tabindex="0" role="img" aria-label="C4 drop zone" data-tip="Drop zone: a piece lands here and is photographed and identified. A piece first seen outside it is never identified and goes to misc. C4 takes a new piece only while it is waiting, stopped, with this zone empty."><path class="z" d="M136.2 213.7 A78 78 0 1 1 82.2 358.2 L95.8 333.7 A50 50 0 1 0 130.4 241.1 Z" fill="#0055BF" fill-opacity="0.75" stroke="var(--surface)" stroke-width="1"/></g>
      <g class="hz" tabindex="0" role="img" aria-label="C4 precise zone" data-tip="Holding area (precise zone): the piece waits here while it is identified and the chute is aimed. No turn brings a waiting piece closer than 25 degrees to the exit."><path class="z" d="M53.9 331.3 A78 78 0 0 1 73.1 227.7 L89.9 250.1 A50 50 0 0 0 77.6 316.5 Z" fill="#B5179E" fill-opacity="0.75" stroke="var(--surface)" stroke-width="1"/></g>
      <g class="hz" tabindex="0" role="img" aria-label="C4 exit zone" data-tip="Exit zone: C4 turns until the piece ahead falls off here into the chute. It turns only once the new piece is photographed, the piece ahead is identified and the chute is aimed."><path class="z" d="M73.1 227.7 A78 78 0 0 1 125.4 212.2 L123.5 240.1 A50 50 0 0 0 89.9 250.1 Z" fill="#D01012" fill-opacity="0.75" stroke="var(--surface)" stroke-width="1"/></g>
      <g class="hz" tabindex="0" role="img" aria-label="C1 hopper channel" data-tip="C1 has no camera and no zones. It turns in small pulses, and stops while a piece is in C2&#x27;s drop zone. If you set Most pieces on C2, it also stops while C2 holds that many."><circle class="z" cx="825" cy="290" r="47" fill="var(--bg)" fill-opacity="0.01" stroke="none"/><text x="825" y="292" font-size="20" font-weight="700" text-anchor="middle" fill="var(--ink)">C1</text><text x="825" y="310" font-size="12" text-anchor="middle" fill="var(--muted)">hopper</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="C2 feeder channel" data-tip="C2 picks one of four cases each time its camera reports: push the piece at the exit, hold still at the exit, move a piece in the drop zone along, or do nothing when empty."><circle class="z" cx="590" cy="290" r="47" fill="var(--bg)" fill-opacity="0.01" stroke="none"/><text x="590" y="292" font-size="20" font-weight="700" text-anchor="middle" fill="var(--ink)">C2</text><text x="590" y="310" font-size="12" text-anchor="middle" fill="var(--muted)">feeder</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="C3 feeder channel" data-tip="C3 follows the same four cases as C2. Its next stage is C4, so it pushes only when C4 says it is ready."><circle class="z" cx="355" cy="290" r="47" fill="var(--bg)" fill-opacity="0.01" stroke="none"/><text x="355" y="292" font-size="20" font-weight="700" text-anchor="middle" fill="var(--ink)">C3</text><text x="355" y="310" font-size="12" text-anchor="middle" fill="var(--muted)">feeder</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="C4 classification channel" data-tip="C4 turns one way and repeats three phases: waiting (photograph and identify), ejecting (turn until the piece ahead falls off the exit) and staging (turn until the drop zone is clear). It holds at most two pieces."><circle class="z" cx="120" cy="290" r="47" fill="var(--bg)" fill-opacity="0.01" stroke="none"/><text x="120" y="292" font-size="20" font-weight="700" text-anchor="middle" fill="var(--ink)">C4</text><text x="120" y="310" font-size="12" text-anchor="middle" fill="var(--muted)">classify</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="C1 to C2" data-tip="C1 pulses pieces into C2 while C2&#x27;s drop zone is empty."><line class="hl" x1="741" y1="290" x2="674" y2="290" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#rm-arr)"/><line x1="741" y1="290" x2="674" y2="290" stroke="transparent" stroke-width="22"/><text x="707.5" y="266" font-size="11" text-anchor="middle" fill="var(--muted)">pulses</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="C2 to C3" data-tip="C2 pushes a piece to C3 only when C3&#x27;s drop zone is empty, and C3 is under its limit if you set Most pieces on C3."><line class="hl" x1="506" y1="290" x2="439" y2="290" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#rm-arr)"/><line x1="506" y1="290" x2="439" y2="290" stroke="transparent" stroke-width="22"/><text x="472.5" y="266" font-size="11" text-anchor="middle" fill="var(--muted)">if C3 drop</text><text x="472.5" y="278" font-size="11" text-anchor="middle" fill="var(--muted)">is empty</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="C3 to C4" data-tip="C3 pushes a piece to C4 only when C4 says it is ready: waiting, stopped, and its drop zone empty."><line class="hl" x1="271" y1="290" x2="204" y2="290" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#rm-arr)"/><line x1="271" y1="290" x2="204" y2="290" stroke="transparent" stroke-width="22"/><text x="237.5" y="266" font-size="11" text-anchor="middle" fill="var(--muted)">if C4</text><text x="237.5" y="278" font-size="11" text-anchor="middle" fill="var(--muted)">is ready</text></g>
      <text x="910" y="410" font-size="12" text-anchor="end" fill="var(--muted)">Pieces travel right to left. On each ring they move clockwise: drop, then precise, then exit.</text>
      <g class="hz" tabindex="0" role="img" aria-label="The chute" data-tip="The chute works one piece at a time and aims while C4 photographs the next. It picks the bin from the sorting profile, turns to it and opens that layer&#x27;s door, then tells C4 it is ready. After the drop it waits 2 s, counts the piece as sorted and goes idle."><rect class="hl" x="40" y="38" width="560" height="92" rx="8" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/><text x="56" y="66" font-size="16" font-weight="700" fill="var(--ink)">Chute</text><rect x="56" y="84" width="56" height="28" rx="14" fill="var(--bg)" stroke="var(--line)" stroke-width="1"/><text x="84.0" y="103" font-size="12" text-anchor="middle" fill="var(--ink)">Idle</text><text x="122" y="103" font-size="12" text-anchor="middle" fill="var(--muted)">›</text><rect x="132" y="84" width="104" height="28" rx="14" fill="var(--bg)" stroke="var(--line)" stroke-width="1"/><text x="184.0" y="103" font-size="12" text-anchor="middle" fill="var(--ink)">Positioning</text><text x="246" y="103" font-size="12" text-anchor="middle" fill="var(--muted)">›</text><rect x="256" y="84" width="70" height="28" rx="14" fill="var(--bg)" stroke="var(--line)" stroke-width="1"/><text x="291.0" y="103" font-size="12" text-anchor="middle" fill="var(--ink)">Ready</text><text x="336" y="103" font-size="12" text-anchor="middle" fill="var(--muted)">›</text><rect x="346" y="84" width="84" height="28" rx="14" fill="var(--bg)" stroke="var(--line)" stroke-width="1"/><text x="388.0" y="103" font-size="12" text-anchor="middle" fill="var(--ink)">Sending</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="C4 to the chute" data-tip="C4 ejects a piece into the chute only when the chute is aimed for it. The two do their work at the same time: the chute aims while C4 photographs."><path class="hl" d="M97.2 213.4 L97.2 136" stroke="var(--ink)" stroke-width="1.5" fill="none" marker-end="url(#rm-arr)"/><path d="M97.2 213.4 L97.2 136" stroke="transparent" stroke-width="22" fill="none"/><text x="109.2" y="172.7" font-size="11" fill="var(--muted)">if chute aimed</text></g>
      <text x="640" y="50" font-size="12" font-weight="700" fill="var(--ink)">Zones (starting widths)</text>
      <rect x="640" y="58" width="22" height="14" rx="2" fill="#0055BF" fill-opacity="0.75"/>
      <text x="672" y="70" font-size="12" fill="var(--ink)">Drop</text>
      <rect x="640" y="82" width="22" height="14" rx="2" fill="#B5179E" fill-opacity="0.75"/>
      <text x="672" y="94" font-size="12" fill="var(--ink)">Precise</text>
      <rect x="640" y="106" width="22" height="14" rx="2" fill="#D01012" fill-opacity="0.75"/>
      <text x="672" y="118" font-size="12" fill="var(--ink)">Exit</text>
      <text x="640" y="146" font-size="11" fill="var(--muted)">C1 has no camera, so no zones.</text>
    </svg>
  </div>
  <figcaption>The stages and their zones, with the widths a machine starts with. Hover or tab to any part for the rule that applies there. Not to scale.</figcaption>
</figure>

## C1: pulse unless C2 is busy

C1 turns in small pulses. It stops while a piece is in C2's drop zone, and starts again once that zone is empty. If you set **Most pieces on C2**, it also stops while C2 holds that many. The default is no limit.

## C2 and C3: four cases

Each time the camera reports, C2 and C3 each pick one of these:

<ul class="bulleted-list">
  <li><strong>A piece is in the exit zone and the next stage is ready:</strong> a small pulse, to push it off the edge.</li>
  <li><strong>A piece is in the exit zone and the next stage is not ready:</strong> hold still. The piece waits at the edge.</li>
  <li><strong>A piece is in the drop zone:</strong> a larger pulse, to move it along toward the exit. It never pushes a piece past the exit edge. The exit rule above does that.</li>
  <li><strong>The channel is empty:</strong> do nothing.</li>
</ul>

**Greedy mode** is on by default for C2 and C3. A piece seen anywhere on the channel is moved toward the exit right away, instead of waiting until it has settled in the drop zone. The drop zone clears sooner, so the channel before it can feed sooner.

What "the next stage is ready" means:

<ul class="bulleted-list">
  <li><strong>For C2:</strong> C3's drop zone is empty, and C3 is not at its limit if you set <strong>Most pieces on C3</strong>.</li>
  <li><strong>For C3:</strong> C4 says it is ready (see below).</li>
</ul>

Two more rules keep one piece at a time going over an exit:

<ul class="bulleted-list">
  <li><strong>Hold after a fall:</strong> once the piece being pushed off has left, the exit pushes nothing for 1.5 seconds, so the next channel sees it land before another can follow. After 20 pieces the machine uses how long pieces really take to land instead, between 0.5 and 2.5 seconds.</li>
  <li><strong>Next piece too close:</strong> if the piece in the opening has another close behind it, the channel shakes it loose (a little back, then forward again) rather than pushing both off together.</li>
</ul>

A piece that sits where its own channel cannot move it is handled separately. See [When the machine stops by itself](#when-the-machine-stops-by-itself).

The settings are on [Feeder simple pulse]({{ '/sorter/feeder-simple-pulse/' | relative_url }}).

## C4: wait, eject, stage

C4 turns one way only. It holds up to two pieces: the one ahead (the **head**, being identified and aimed for, or about to leave) and the new one in the drop zone. It repeats three phases:

<ol class="numbered-steps">
  <li><strong>Waiting.</strong> The platter is still. It photographs the piece in the drop zone, sends the pictures to be identified, and hands the head to the chute so the chute can aim while this happens. This is the only phase where C4 accepts a new piece: it tells C3 it is ready only while it is waiting, stopped, and the drop zone is empty.</li>
  <li><strong>Ejecting.</strong> Once the new piece has been photographed and the head is identified and the chute is aimed, the platter turns until the head falls off the exit. The same turn also moves the new piece out of the drop zone. The head counts as ejected when the camera has lost it for about a third of a second.</li>
  <li><strong>Staging.</strong> The platter keeps turning until the drop zone is clear, then goes back to waiting.</li>
</ol>

Rules inside that cycle:

<ul class="bulleted-list">
  <li><strong>No head yet:</strong> the first piece is only staged, with nothing ejected.</li>
  <li><strong>Nothing follows the head:</strong> after 12 seconds with no next piece, the head is ejected alone.</li>
  <li><strong>A waiting piece never reaches the exit early.</strong> No turn brings a piece closer than 25 degrees to the exit, so it cannot fall into the bin the chute is aimed at for another piece.</li>
  <li><strong>Two pieces landing together</strong> (a double feed), or a piece the camera never saw land in the drop zone, are not identified. They go to the misc bin.</li>
  <li><strong>A piece that does not fall</strong> (a tyre can grip the platter) is nudged off a few times.</li>
  <li><strong>Timeouts:</strong> ejecting and staging each give up after 15 seconds and carry on.</li>
</ul>

The settings are on [Tuning]({{ '/sorter/tuning/' | relative_url }}).

## The chute: four states

The chute works one piece at a time, and moves while C4 is photographing the next one:

<ol class="numbered-steps">
  <li><strong>Idle.</strong> It waits for C4 to hand it the head.</li>
  <li><strong>Positioning.</strong> It picks the bin from the sorting profile: unknown or unidentified pieces go to misc, a piece too big for any bin goes straight to the bottom bin with every door open. It opens the door for that bin's layer and turns to the bin. Every so often it also checks its position against the home switch, which adds a short pause.</li>
  <li><strong>Ready.</strong> It tells C4 the chute is aimed, and waits for the piece to fall. C4 will not eject the head before this.</li>
  <li><strong>Sending.</strong> After the drop it waits 2 seconds for the chute to settle, counts the piece as sorted, then goes back to idle and opens the gate for the next piece.</li>
</ol>

The feeder keeps running while the chute moves. Nothing the feeder does can put a piece into the chute. Only C4's eject does.

## One piece, start to finish

<ol class="numbered-steps">
  <li>C1 pulses pieces into C2 while C2's drop zone is empty.</li>
  <li>C2 moves a piece to its exit, and pushes it onto C3 when C3's drop zone is empty.</li>
  <li>C3 does the same toward C4, once C4 is waiting with its drop zone empty.</li>
  <li>The piece lands in C4's drop zone. C4 photographs it and identifies it.</li>
  <li>The platter turns the piece to the holding area. The piece ahead, if there is one, has the chute aimed for it and falls off the exit.</li>
  <li>The chute is aimed for this piece in turn, C4 ejects it, and the chute counts it as sorted.</li>
</ol>

## Why is it waiting?

<ul class="bulleted-list">
  <li><strong>C2 or C3 has a piece at its exit and does not move:</strong> the next stage is not ready. For C2, C3's drop zone has a piece. For C3, C4 is turning or has a piece in its drop zone. Or the hold after a fall is still running.</li>
  <li><strong>C4 has a piece in its drop zone and does not turn:</strong> it is still photographing the piece, or the head is not identified yet, or the chute is not aimed for the head yet.</li>
  <li><strong>The chute moves while everything else is still:</strong> normal. It aims while C4 photographs.</li>
  <li><strong>Pieces arrive slowly:</strong> a wide drop zone makes the channel before it wait more often. See <a href="{{ '/sorter/zones/' | relative_url }}">Zones</a>.</li>
  <li><strong>Everything has stopped and the dashboard shows a card:</strong> an incident. See below.</li>
</ul>

## When the machine stops by itself

<ul class="bulleted-list">
  <li><strong>Piece held:</strong> a piece that its channel turned 45 degrees under without it moving is resting on something else. Where pieces land, the machine opens a <em>piece held</em> incident and holds. A piece stuck at C2's exit hangs onto C3, so the machine turns C3 a little, up to three times, then gives up on that piece and carries on.</li>
  <li><strong>C4 stall watchdog:</strong> if C4 makes no progress for 30 seconds with a piece on it, the machine first turns it up to two full turns, looking for it to empty. If that does not clear it, it opens an incident and waits for you.</li>
  <li><strong>Motor stall, chute out of position, door servos not answering:</strong> the machine holds until you clear them on the dashboard.</li>
</ul>

What each incident does, and whether the machine tries to fix it itself, is under [Incident handling]({{ '/sorter/incident-handling/' | relative_url }}).
