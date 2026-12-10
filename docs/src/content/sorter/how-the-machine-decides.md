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
