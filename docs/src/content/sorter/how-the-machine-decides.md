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
    <svg viewBox="0 0 930 545" xmlns="http://www.w3.org/2000/svg" role="group" aria-label="Plan view of the four C-channels on the top plate, as arranged on a real machine, and a side view of their heights. C1 is at the top and the channels follow each other clockwise, down to C4 near the bottom, which stands over the chute opening. Pieces pass from C1 to C2 to C3 to C4 and then into the chute. C2, C3 and C4 each show hypothetical drop, precise and exit zones. Hover or focus any part for the rule that applies there." font-family="inherit">
      <defs><marker id="rm-arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="var(--ink)"/></marker></defs>
      <style>.hz{cursor:help;outline:none}.hz .z{transition:opacity .1s}.hz:hover .z,.hz:focus-visible .z{stroke:var(--ink);stroke-width:2}.hz:hover .hl,.hz:focus-visible .hl{stroke:var(--ink);stroke-width:2.5}.hz:focus-visible .hl{stroke-dasharray:4 3}</style>
      <g class="hz" tabindex="0" role="img" aria-label="The chute opening" data-tip="The chute opening, in the middle of the top plate and below it. C4 sits over its edge, so a piece that falls off C4 drops into the chute."><circle class="z" cx="250" cy="305" r="90" fill="var(--bg)" stroke="var(--ink)" stroke-width="1.5" stroke-dasharray="6 4"/><text x="250.0" y="275.0" font-size="14" font-weight="700" text-anchor="middle" fill="var(--ink)">Chute</text><text x="250.0" y="291.0" font-size="11" text-anchor="middle" fill="var(--muted)">below the plate</text></g>
      <circle cx="257.2" cy="87.2" r="72" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/>
      <circle cx="257.2" cy="87.2" r="44" fill="var(--bg)" stroke="var(--line)" stroke-width="1"/>
      <circle cx="441.7" cy="201.5" r="72" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/>
      <circle cx="441.7" cy="201.5" r="44" fill="var(--bg)" stroke="var(--line)" stroke-width="1"/>
      <circle cx="435.4" cy="418.4" r="72" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/>
      <circle cx="435.4" cy="418.4" r="44" fill="var(--bg)" stroke="var(--line)" stroke-width="1"/>
      <circle cx="219.4" cy="436.4" r="72" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/>
      <circle cx="219.4" cy="436.4" r="44" fill="var(--bg)" stroke="var(--line)" stroke-width="1"/>
<g class="hz" tabindex="0" role="img" aria-label="C2 drop zone" data-tip="Drop zone: pieces land here from C1. A piece here is moved along toward the exit. While it holds a piece, C1 stops."><path class="z" d="M370.1 209.2 A72 72 0 0 1 417.0 133.9 L426.6 160.2 A44 44 0 0 0 397.9 206.2 Z" fill="#0055BF" fill-opacity="0.75" stroke="var(--surface)" stroke-width="1"/></g>
<g class="hz" tabindex="0" role="img" aria-label="C2 precise zone" data-tip="Precise zone: a narrow band just before the exit. A piece here counts as being at the exit."><path class="z" d="M479.2 263.0 A72 72 0 0 1 455.9 272.1 L450.4 244.6 A44 44 0 0 0 464.6 239.1 Z" fill="#B5179E" fill-opacity="0.75" stroke="var(--surface)" stroke-width="1"/></g>
<g class="hz" tabindex="0" role="img" aria-label="C2 exit zone" data-tip="Exit zone: a piece here is pushed onto C3 in small pulses, but only when C3&#x27;s drop zone is empty. Otherwise C2 holds still. After a piece falls, it pushes nothing for 1.5 s."><path class="z" d="M455.9 272.1 A72 72 0 0 1 422.3 270.8 L429.9 243.9 A44 44 0 0 0 450.4 244.6 Z" fill="#D01012" fill-opacity="0.75" stroke="var(--surface)" stroke-width="1"/></g>
<g class="hz" tabindex="0" role="img" aria-label="C3 drop zone" data-tip="Drop zone: pieces land here from C2. A piece here is moved along toward the exit. While it holds a piece, C2 will not push another onto C3."><path class="z" d="M392.7 360.4 A72 72 0 0 1 481.3 362.9 L463.4 384.5 A44 44 0 0 0 409.3 383.0 Z" fill="#0055BF" fill-opacity="0.75" stroke="var(--surface)" stroke-width="1"/></g>
<g class="hz" tabindex="0" role="img" aria-label="C3 precise zone" data-tip="Precise zone: a narrow band just before the exit. A piece here counts as being at the exit."><path class="z" d="M378.4 462.4 A72 72 0 0 1 366.8 440.3 L393.5 431.8 A44 44 0 0 0 400.6 445.3 Z" fill="#B5179E" fill-opacity="0.75" stroke="var(--surface)" stroke-width="1"/></g>
<g class="hz" tabindex="0" role="img" aria-label="C3 exit zone" data-tip="Exit zone: a piece here is pushed onto C4 in small pulses, but only when C4 is ready. Otherwise C3 holds still. After a piece falls, it pushes nothing for 1.5 s."><path class="z" d="M366.8 440.3 A72 72 0 0 1 364.3 406.8 L392.0 411.3 A44 44 0 0 0 393.5 431.8 Z" fill="#D01012" fill-opacity="0.75" stroke="var(--surface)" stroke-width="1"/></g>
<g class="hz" tabindex="0" role="img" aria-label="C4 drop zone" data-tip="Drop zone: a piece lands here and is photographed and identified. A piece first seen outside it is never identified and goes to misc. C4 takes a new piece only while it is waiting, stopped, with this zone empty."><path class="z" d="M270.6 385.8 A72 72 0 0 1 278.2 478.0 L255.3 461.8 A44 44 0 0 0 250.7 405.5 Z" fill="#0055BF" fill-opacity="0.75" stroke="var(--surface)" stroke-width="1"/></g>
<g class="hz" tabindex="0" role="img" aria-label="C4 precise zone" data-tip="Holding area (precise zone): the piece waits here while it is identified and the chute is aimed. No turn brings a waiting piece closer than 25 degrees to the exit."><path class="z" d="M191.3 370.1 A72 72 0 0 1 219.4 364.4 L219.4 392.4 A44 44 0 0 0 202.2 395.9 Z" fill="#B5179E" fill-opacity="0.75" stroke="var(--surface)" stroke-width="1"/></g>
<g class="hz" tabindex="0" role="img" aria-label="C4 exit zone" data-tip="Exit zone: C4 turns until the piece ahead falls off here into the chute. It turns only once the new piece is photographed, the piece ahead is identified and the chute is aimed."><path class="z" d="M219.4 364.4 A72 72 0 0 1 252.1 372.2 L239.4 397.2 A44 44 0 0 0 219.4 392.4 Z" fill="#D01012" fill-opacity="0.75" stroke="var(--surface)" stroke-width="1"/></g>
      <g class="hz" tabindex="0" role="img" aria-label="C1 hopper channel" data-tip="C1 has no camera and no zones. It turns in small pulses, and stops while a piece is in C2&#x27;s drop zone. If you set Most pieces on C2, it also stops while C2 holds that many."><circle class="z" cx="257.2" cy="87.2" r="41" fill="var(--bg)" fill-opacity="0.01" stroke="none"/><text x="257.2" y="89.2" font-size="20" font-weight="700" text-anchor="middle" fill="var(--ink)">C1</text><text x="257.2" y="105.2" font-size="12" text-anchor="middle" fill="var(--muted)">hopper</text><text x="257.2" y="118.2" font-size="10" text-anchor="middle" fill="var(--muted)">highest</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="C2 feeder channel" data-tip="C2 picks one of four cases each time its camera reports: push the piece at the exit, hold still at the exit, move a piece in the drop zone along, or do nothing when empty."><circle class="z" cx="441.7" cy="201.5" r="41" fill="var(--bg)" fill-opacity="0.01" stroke="none"/><text x="441.7" y="203.5" font-size="20" font-weight="700" text-anchor="middle" fill="var(--ink)">C2</text><text x="441.7" y="219.5" font-size="12" text-anchor="middle" fill="var(--muted)">feeder</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="C3 feeder channel" data-tip="C3 follows the same four cases as C2. Its next stage is C4, so it pushes only when C4 says it is ready."><circle class="z" cx="435.4" cy="418.4" r="41" fill="var(--bg)" fill-opacity="0.01" stroke="none"/><text x="435.4" y="420.4" font-size="20" font-weight="700" text-anchor="middle" fill="var(--ink)">C3</text><text x="435.4" y="436.4" font-size="12" text-anchor="middle" fill="var(--muted)">feeder</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="C4 classification channel" data-tip="C4 turns one way and repeats three phases: waiting (photograph and identify), ejecting (turn until the piece ahead falls off the exit) and staging (turn until the drop zone is clear). It holds at most two pieces."><circle class="z" cx="219.4" cy="436.4" r="41" fill="var(--bg)" fill-opacity="0.01" stroke="none"/><text x="219.4" y="438.4" font-size="20" font-weight="700" text-anchor="middle" fill="var(--ink)">C4</text><text x="219.4" y="454.4" font-size="12" text-anchor="middle" fill="var(--muted)">classify</text><text x="219.4" y="467.4" font-size="10" text-anchor="middle" fill="var(--muted)">lowest</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="C1 to C2" data-tip="C1 pulses pieces into C2 while C2&#x27;s drop zone is empty."><line class="hl" x1="321.7" y1="127.4" x2="375.5" y2="160.3" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#rm-arr)"/><line x1="321.7" y1="127.4" x2="375.5" y2="160.3" stroke="transparent" stroke-width="22"/><text x="362.3" y="125.7" font-size="11" text-anchor="middle" fill="var(--muted)">pulses</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="C2 to C3" data-tip="C2 pushes a piece to C3 only when C3&#x27;s drop zone is empty, and C3 is under its limit if you set Most pieces on C3."><line class="hl" x1="439.6" y1="277.5" x2="437.6" y2="340.4" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#rm-arr)"/><line x1="439.6" y1="277.5" x2="437.6" y2="340.4" stroke="transparent" stroke-width="22"/><text x="464.6" y="307.7" font-size="11" text-anchor="middle" fill="var(--muted)">if C3 drop</text><text x="464.6" y="319.7" font-size="11" text-anchor="middle" fill="var(--muted)">is empty</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="C3 to C4" data-tip="C3 pushes a piece to C4 only when C4 says it is ready: waiting, stopped, and its drop zone empty."><line class="hl" x1="359.7" y1="424.6" x2="297.1" y2="430.0" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#rm-arr)"/><line x1="359.7" y1="424.6" x2="297.1" y2="430.0" stroke="transparent" stroke-width="22"/><text x="330.5" y="451.2" font-size="11" text-anchor="middle" fill="var(--muted)">if C4</text><text x="330.5" y="463.2" font-size="11" text-anchor="middle" fill="var(--muted)">is ready</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="C4 to the chute" data-tip="C4 ejects a piece into the chute only when the chute is aimed for it. The two do their work at the same time: the chute aims while C4 photographs."><line class="hl" x1="232.4" y1="379.9" x2="236.4" y2="333.9" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#rm-arr)"/><line x1="232.4" y1="379.9" x2="236.4" y2="333.9" stroke="transparent" stroke-width="22"/><text x="248.4" y="355.9" font-size="11" text-anchor="start" fill="var(--muted)">if chute aimed</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="The chute" data-tip="The chute works one piece at a time and aims while C4 photographs the next. It picks the bin from the sorting profile, turns to it and opens that layer&#x27;s door, then tells C4 it is ready. After the drop it waits 2 s, counts the piece as sorted and goes idle."><rect class="hl" x="600" y="30" width="310" height="86" rx="8" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/><text x="614.0" y="56.0" font-size="14" font-weight="700" text-anchor="start" fill="var(--ink)">The chute, one piece at a time</text><rect x="614" y="70" width="44" height="28" rx="14" fill="var(--bg)" stroke="var(--line)" stroke-width="1"/><text x="636.0" y="89.0" font-size="12" text-anchor="middle" fill="var(--ink)">Idle</text><text x="664.0" y="89.0" font-size="12" text-anchor="middle" fill="var(--muted)">›</text><rect x="670" y="70" width="84" height="28" rx="14" fill="var(--bg)" stroke="var(--line)" stroke-width="1"/><text x="712.0" y="89.0" font-size="12" text-anchor="middle" fill="var(--ink)">Positioning</text><text x="760.0" y="89.0" font-size="12" text-anchor="middle" fill="var(--muted)">›</text><rect x="766" y="70" width="54" height="28" rx="14" fill="var(--bg)" stroke="var(--line)" stroke-width="1"/><text x="793.0" y="89.0" font-size="12" text-anchor="middle" fill="var(--ink)">Ready</text><text x="826.0" y="89.0" font-size="12" text-anchor="middle" fill="var(--muted)">›</text><rect x="832" y="70" width="66" height="28" rx="14" fill="var(--bg)" stroke="var(--line)" stroke-width="1"/><text x="865.0" y="89.0" font-size="12" text-anchor="middle" fill="var(--ink)">Sending</text></g>
<text x="600.0" y="156.0" font-size="12" font-weight="700" text-anchor="start" fill="var(--ink)">Zones (hypothetical)</text>
      <rect x="600" y="164" width="22" height="14" rx="2" fill="#0055BF" fill-opacity="0.75"/>
      <text x="632.0" y="176.0" font-size="12" text-anchor="start" fill="var(--ink)">Drop</text>
      <rect x="600" y="188" width="22" height="14" rx="2" fill="#B5179E" fill-opacity="0.75"/>
      <text x="632.0" y="200.0" font-size="12" text-anchor="start" fill="var(--ink)">Precise</text>
      <rect x="600" y="212" width="22" height="14" rx="2" fill="#D01012" fill-opacity="0.75"/>
      <text x="632.0" y="224.0" font-size="12" text-anchor="start" fill="var(--ink)">Exit</text>
      <text x="740.0" y="176.0" font-size="11" text-anchor="start" fill="var(--muted)">C1 has no camera,</text>
      <text x="740.0" y="190.0" font-size="11" text-anchor="start" fill="var(--muted)">so no zones.</text>
      <text x="740.0" y="214.0" font-size="11" text-anchor="start" fill="var(--muted)">Inside each ring, pieces</text>
      <text x="740.0" y="228.0" font-size="11" text-anchor="start" fill="var(--muted)">move clockwise: drop,</text>
      <text x="740.0" y="242.0" font-size="11" text-anchor="start" fill="var(--muted)">then precise, then exit.</text>
      <text x="600.0" y="292.0" font-size="12" font-weight="700" text-anchor="start" fill="var(--ink)">Side view: each channel is lower</text>
      <g class="hz" tabindex="0" role="img" aria-label="C1 height" data-tip="C1 stands highest, on its own legs. A piece leaving it falls onto C2."><line x1="612" y1="340" x2="612" y2="440" stroke="var(--line)" stroke-width="3"/><line x1="658" y1="340" x2="658" y2="440" stroke="var(--line)" stroke-width="3"/><rect class="z" x="604" y="330" width="62" height="10" rx="2" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/><text x="635.0" y="324.0" font-size="12" font-weight="700" text-anchor="middle" fill="var(--ink)">C1</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="C2 height" data-tip="C2 stands lower than C1. A piece leaving it falls onto C3."><line x1="690" y1="372" x2="690" y2="440" stroke="var(--line)" stroke-width="3"/><line x1="736" y1="372" x2="736" y2="440" stroke="var(--line)" stroke-width="3"/><rect class="z" x="682" y="362" width="62" height="10" rx="2" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/><text x="713.0" y="356.0" font-size="12" font-weight="700" text-anchor="middle" fill="var(--ink)">C2</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="C3 height" data-tip="C3 stands lower than C2. A piece leaving it falls onto C4."><line x1="768" y1="404" x2="768" y2="440" stroke="var(--line)" stroke-width="3"/><line x1="814" y1="404" x2="814" y2="440" stroke="var(--line)" stroke-width="3"/><rect class="z" x="760" y="394" width="62" height="10" rx="2" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/><text x="791.0" y="388.0" font-size="12" font-weight="700" text-anchor="middle" fill="var(--ink)">C3</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="C4 height" data-tip="C4 is the lowest, flat on the top plate. A piece leaving it drops through the plate opening into the chute."><rect class="z" x="838" y="426" width="62" height="10" rx="2" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/><text x="869.0" y="420.0" font-size="12" font-weight="700" text-anchor="middle" fill="var(--ink)">C4</text></g>
      <line x1="598" y1="440" x2="910" y2="440" stroke="var(--ink)" stroke-width="3"/>
      <text x="600.0" y="454.0" font-size="11" text-anchor="start" fill="var(--muted)">top plate</text>
      <path d="M834 448 H904 L888 484 H850 Z" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/>
      <text x="869.0" y="468.0" font-size="11" text-anchor="middle" fill="var(--ink)">chute</text>
      <text x="600.0" y="508.0" font-size="11" text-anchor="start" fill="var(--muted)">Heights are not to scale.</text>
    </svg>
  </div>
  <figcaption>Plan view of the four channels on the top plate, as a machine is arranged, with hypothetical zones. C1 is at the top and the channels follow each other clockwise, down to C4 near the bottom, which stands inside the ring of the others, over the chute. Hover or tab to any part for the rule that applies there. Not to scale.</figcaption>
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

<figure class="harness-figure">
  <div class="diagram diagram-wide">
    <svg viewBox="0 0 930 440" xmlns="http://www.w3.org/2000/svg" role="group" aria-label="Flow chart of the four moves C2 and C3 choose from each time the camera reports. A piece in the exit zone is pushed off if the next stage is ready, and held otherwise. Otherwise a piece in the drop zone is moved along. Otherwise, in greedy mode, a piece anywhere on the channel is moved along. Otherwise nothing happens." font-family="inherit">
      <defs><marker id="fb-a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="var(--ink)"/></marker></defs>
      <style>.hz{cursor:help;outline:none}.hz:hover .hl,.hz:focus-visible .hl{stroke-width:2.5}.hz:focus-visible .hl{stroke-dasharray:4 3}</style>
      <g class="hz" tabindex="0" role="img" aria-label="Camera reports" data-tip="Each time the camera sends a new picture, C2 and C3 each make one choice from these four."><rect class="hl" x="20" y="150" width="130" height="46" rx="8" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/><text x="85.0" y="169.5" font-size="13" font-weight="700" text-anchor="middle" fill="var(--ink)">Camera</text><text x="85.0" y="184.5" font-size="13" text-anchor="middle" fill="var(--ink)">reports</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="Piece in exit zone?" data-tip="The exit zone, and the precise zone just before it, count as the exit."><polygon class="hl" points="270,133.0 345.0,173 270,213.0 195.0,173" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/><text x="270" y="170.0" font-size="12" text-anchor="middle" fill="var(--ink)">Piece in</text><text x="270" y="184.0" font-size="12" text-anchor="middle" fill="var(--ink)">exit zone?</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="Next stage ready?" data-tip="For C2: C3&#x27;s drop zone is empty (and C3 is under its piece limit, if set). For C3: C4 is waiting, stopped and has an empty drop zone. The exit must also not be inside its hold after a fall."><polygon class="hl" points="480,32.0 560.0,72 480,112.0 400.0,72" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/><text x="480" y="69.0" font-size="12" text-anchor="middle" fill="var(--ink)">Next stage</text><text x="480" y="83.0" font-size="12" text-anchor="middle" fill="var(--ink)">ready?</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="Push it off (small pulse)" data-tip="A small pulse toward the exit, repeated until the piece falls. If the next piece is close behind, the channel shakes the piece loose instead of pushing both."><rect class="hl" x="700" y="22" width="210" height="42" rx="8" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/><text x="805.0" y="39.5" font-size="13" font-weight="700" text-anchor="middle" fill="var(--ink)">Push it off</text><text x="805.0" y="54.5" font-size="13" text-anchor="middle" fill="var(--ink)">(small pulse)</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="Hold still" data-tip="The piece waits at the edge. It is never pushed off into a busy next channel."><rect class="hl" x="700" y="126" width="210" height="42" rx="8" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/><text x="805.0" y="151.0" font-size="13" font-weight="700" text-anchor="middle" fill="var(--ink)">Hold still</text></g>
      <g><polygon class="hl" points="480,210.0 560.0,250 480,290.0 400.0,250" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/><text x="480" y="247.0" font-size="12" text-anchor="middle" fill="var(--ink)">Piece in</text><text x="480" y="261.0" font-size="12" text-anchor="middle" fill="var(--ink)">drop zone?</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="Move it along (larger pulse)" data-tip="A larger pulse toward the exit. It never pushes a piece past the exit&#x27;s near edge. The exit rule above does that."><rect class="hl" x="700" y="228" width="210" height="42" rx="8" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/><text x="805.0" y="245.5" font-size="13" font-weight="700" text-anchor="middle" fill="var(--ink)">Move it along</text><text x="805.0" y="260.5" font-size="13" text-anchor="middle" fill="var(--ink)">(larger pulse)</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="Greedy, and a piece anywhere on the channel?" data-tip="Greedy mode is on by default for C2 and C3. A piece seen anywhere on the channel is moved toward the exit at once."><polygon class="hl" points="480,310.0 580.0,352 480,394.0 380.0,352" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/><text x="480" y="349.0" font-size="12" text-anchor="middle" fill="var(--ink)">Greedy, and a piece</text><text x="480" y="363.0" font-size="12" text-anchor="middle" fill="var(--ink)">anywhere on the channel?</text></g>
      <g><rect class="hl" x="700" y="330" width="210" height="42" rx="8" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/><text x="805.0" y="347.5" font-size="13" font-weight="700" text-anchor="middle" fill="var(--ink)">Move it along</text><text x="805.0" y="362.5" font-size="13" text-anchor="middle" fill="var(--ink)">(greedy pulse)</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="Do nothing" data-tip="The channel is empty, or greedy mode is off and no piece is in the drop zone yet."><rect class="hl" x="700" y="388" width="210" height="42" rx="8" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/><text x="805.0" y="413.0" font-size="13" font-weight="700" text-anchor="middle" fill="var(--ink)">Do nothing</text></g>
      <path d="M150 173 H193" fill="none" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#fb-a)"/>
      <path d="M270 133 V72 H400" fill="none" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#fb-a)"/>
      <text x="282.0" y="112.0" font-size="11" text-anchor="start" fill="var(--muted)">yes</text>
      <path d="M560 72 H700 " fill="none" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#fb-a)"/>
      <text x="630.0" y="64.0" font-size="11" text-anchor="middle" fill="var(--muted)">yes</text>
      <path d="M480 112 V147 H700" fill="none" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#fb-a)"/>
      <text x="494.0" y="138.0" font-size="11" text-anchor="start" fill="var(--muted)">no</text>
      <path d="M270 213 V250 H400" fill="none" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#fb-a)"/>
      <text x="282.0" y="232.0" font-size="11" text-anchor="start" fill="var(--muted)">no</text>
      <path d="M560 250 H700" fill="none" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#fb-a)"/>
      <text x="630.0" y="242.0" font-size="11" text-anchor="middle" fill="var(--muted)">yes</text>
      <path d="M480 290 V310" fill="none" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#fb-a)"/>
      <text x="494.0" y="303.0" font-size="11" text-anchor="start" fill="var(--muted)">no</text>
      <path d="M580 352 H700" fill="none" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#fb-a)"/>
      <text x="640.0" y="344.0" font-size="11" text-anchor="middle" fill="var(--muted)">yes</text>
      <path d="M480 394 V409 H700" fill="none" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#fb-a)"/>
      <text x="494.0" y="405.0" font-size="11" text-anchor="start" fill="var(--muted)">no</text>
    </svg>
  </div>
  <figcaption>What C2 and C3 choose each time the camera reports. Hover over a box or a question for the detail. Not a timing diagram.</figcaption>
</figure>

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

<figure class="harness-figure">
  <div class="diagram diagram-wide">
    <svg viewBox="0 0 930 360" xmlns="http://www.w3.org/2000/svg" role="group" aria-label="State diagram of C4&#x27;s three phases. Waiting moves to ejecting when the new piece is photographed and the head piece is identified and aimed for. Ejecting moves to staging when the head&#x27;s track has been gone for a third of a second. Staging moves back to waiting when the drop zone is clear. With no head yet, waiting moves straight to staging." font-family="inherit">
      <defs><marker id="fc-a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="var(--ink)"/></marker></defs>
      <style>.hz{cursor:help;outline:none}.hz:hover .hl,.hz:focus-visible .hl{stroke-width:2.5}.hz:focus-visible .hl{stroke-dasharray:4 3}</style>
      <g class="hz" tabindex="0" role="img" aria-label="Waiting platter still" data-tip="Photograph the piece in the drop zone, send the pictures to be identified, and hand the head to the chute so it can aim. The only phase where C4 tells C3 it is ready, and only while the drop zone is empty."><rect class="hl" x="30" y="150" width="170" height="70" rx="8" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/><text x="115.0" y="181.5" font-size="13" font-weight="700" text-anchor="middle" fill="var(--ink)">Waiting</text><text x="115.0" y="196.5" font-size="13" text-anchor="middle" fill="var(--ink)">platter still</text><text x="115.0" y="236" font-size="11" text-anchor="middle" fill="var(--muted)">Tells C3 &#x27;ready&#x27; while</text><text x="115.0" y="250" font-size="11" text-anchor="middle" fill="var(--muted)">the drop zone is empty</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="Ejecting platter turning" data-tip="One turn drops the head off the exit and moves the new piece out of the drop zone. The head counts as ejected when its track id has been gone for about a third of a second. Gives up after 15 seconds."><rect class="hl" x="380" y="150" width="170" height="70" rx="8" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/><text x="465.0" y="181.5" font-size="13" font-weight="700" text-anchor="middle" fill="var(--ink)">Ejecting</text><text x="465.0" y="196.5" font-size="13" text-anchor="middle" fill="var(--ink)">platter turning</text><text x="465.0" y="236" font-size="11" text-anchor="middle" fill="var(--muted)">Head falls into the chute</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="Staging platter turning" data-tip="Keeps turning until the drop zone is clear. No turn brings a waiting piece within 25 degrees of the exit. Gives up after 15 seconds."><rect class="hl" x="730" y="150" width="170" height="70" rx="8" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/><text x="815.0" y="181.5" font-size="13" font-weight="700" text-anchor="middle" fill="var(--ink)">Staging</text><text x="815.0" y="196.5" font-size="13" text-anchor="middle" fill="var(--ink)">platter turning</text><text x="815.0" y="236" font-size="11" text-anchor="middle" fill="var(--muted)">Until the drop zone is clear</text></g>
      <path d="M200 178 H380" fill="none" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#fc-a)"/>
      <text x="290.0" y="142.0" font-size="11" text-anchor="middle" fill="var(--muted)">new piece photographed,</text><text x="290.0" y="155.0" font-size="11" text-anchor="middle" fill="var(--muted)">head identified,</text><text x="290.0" y="168.0" font-size="11" text-anchor="middle" fill="var(--muted)">chute aimed</text>
      <path d="M550 185 H730" fill="none" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#fc-a)"/>
      <text x="640.0" y="158.0" font-size="11" text-anchor="middle" fill="var(--muted)">head&#x27;s id gone</text><text x="640.0" y="171.0" font-size="11" text-anchor="middle" fill="var(--muted)">for 0.35 s</text>
      <path d="M815.0 264 V290 H115.0 V266" fill="none" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#fc-a)"/>
      <text x="465.0" y="310.0" font-size="11" text-anchor="middle" fill="var(--muted)">drop zone clear: back to waiting</text>
      <path d="M115.0 150 V90 H815.0 V146" fill="none" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#fc-a)"/>
      <text x="465.0" y="80.0" font-size="11" text-anchor="middle" fill="var(--muted)">no head yet: the first piece is only staged</text>
      <path d="M200 208 H380" fill="none" stroke="var(--ink)" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#fc-a)"/>
      <text x="290.0" y="226.0" font-size="11" text-anchor="middle" fill="var(--muted)">or after 12 s with no next piece:</text>
      <text x="290.0" y="239.0" font-size="11" text-anchor="middle" fill="var(--muted)">head ejected alone</text>
    </svg>
  </div>
  <figcaption>C4's cycle. Hover over a phase for what it does. A phase that takes more than 15 seconds gives up and the cycle carries on.</figcaption>
</figure>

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

<figure class="harness-figure">
  <div class="diagram diagram-wide">
    <svg viewBox="0 0 930 300" xmlns="http://www.w3.org/2000/svg" role="group" aria-label="State diagram of the chute: idle, positioning, ready, sending. Idle moves to positioning when C4 hands it the head. Positioning moves to ready when the chute is aimed. Ready moves to sending when the piece drops, or back to idle if the piece is withdrawn. Sending moves to idle after 2 seconds." font-family="inherit">
      <defs><marker id="fd-a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="var(--ink)"/></marker></defs>
      <style>.hz{cursor:help;outline:none}.hz:hover .hl,.hz:focus-visible .hl{stroke-width:2.5}.hz:focus-visible .hl{stroke-dasharray:4 3}</style>
      <g class="hz" tabindex="0" role="img" aria-label="Idle gate open" data-tip="Waits for C4 to hand it the head. With nothing to do it keeps the gate to C4 open."><rect class="hl" x="30" y="110" width="130" height="64" rx="8" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/><text x="95.0" y="138.5" font-size="13" font-weight="700" text-anchor="middle" fill="var(--ink)">Idle</text><text x="95.0" y="153.5" font-size="13" text-anchor="middle" fill="var(--ink)">gate open</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="Positioning choose bin, aim" data-tip="Picks the bin from the sorting profile, opens that layer&#x27;s door and turns the chute to the bin. Every so often it also checks its position against the home switch."><rect class="hl" x="265" y="110" width="130" height="64" rx="8" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/><text x="330.0" y="138.5" font-size="13" font-weight="700" text-anchor="middle" fill="var(--ink)">Positioning</text><text x="330.0" y="153.5" font-size="13" text-anchor="middle" fill="var(--ink)">choose bin, aim</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="Ready aimed" data-tip="Tells C4 the chute is aimed, and waits for the piece to fall. C4 will not eject the head before this."><rect class="hl" x="500" y="110" width="130" height="64" rx="8" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/><text x="565.0" y="138.5" font-size="13" font-weight="700" text-anchor="middle" fill="var(--ink)">Ready</text><text x="565.0" y="153.5" font-size="13" text-anchor="middle" fill="var(--ink)">aimed</text></g>
      <g class="hz" tabindex="0" role="img" aria-label="Sending settling" data-tip="After the drop it waits 2 seconds for the chute to settle, counts the piece as sorted, and reopens the gate."><rect class="hl" x="735" y="110" width="130" height="64" rx="8" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/><text x="800.0" y="138.5" font-size="13" font-weight="700" text-anchor="middle" fill="var(--ink)">Sending</text><text x="800.0" y="153.5" font-size="13" text-anchor="middle" fill="var(--ink)">settling</text></g>
      <path d="M160 142 H265" fill="none" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#fd-a)"/>
      <text x="212.5" y="116.0" font-size="11" text-anchor="middle" fill="var(--muted)">C4 hands it</text><text x="212.5" y="130.0" font-size="11" text-anchor="middle" fill="var(--muted)">the head</text>
      <path d="M395 142 H500" fill="none" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#fd-a)"/>
      <text x="447.5" y="116.0" font-size="11" text-anchor="middle" fill="var(--muted)">chute turned,</text><text x="447.5" y="130.0" font-size="11" text-anchor="middle" fill="var(--muted)">door open</text>
      <path d="M630 142 H735" fill="none" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#fd-a)"/>
      <text x="682.5" y="116.0" font-size="11" text-anchor="middle" fill="var(--muted)">the piece</text><text x="682.5" y="130.0" font-size="11" text-anchor="middle" fill="var(--muted)">drops</text>
      <path d="M800.0 174 V234 H95.0 V178" fill="none" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#fd-a)"/>
      <text x="447.5" y="254.0" font-size="11" text-anchor="middle" fill="var(--muted)">after 2 s: piece counted as sorted, gate reopened</text>
      <path d="M565.0 110 V60 H125.0 V106" fill="none" stroke="var(--ink)" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#fd-a)"/>
      <text x="300.0" y="52.0" font-size="11" text-anchor="middle" fill="var(--muted)">piece lost or withdrawn before it drops: back to idle</text>
    </svg>
  </div>
  <figcaption>The chute's four states. Hover over a state for what it does. The chute aims while C4 photographs the next piece.</figcaption>
</figure>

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

## How pieces are followed

**No single id follows a piece from C1 to the chute.** The machine uses three different kinds of identity, and each answers a different question.

<ul class="bulleted-list">
  <li><strong>Track id: which box is this, on this channel.</strong> C2, C3 and C4 each have a camera and their own tracker. It gives every piece box an id and keeps it from frame to frame, through brief detector misses. The same piece has a different track id on each channel, so a track id means nothing outside its channel. C1 has no camera, so nothing is tracked there. The tracker is chosen on <a href="{{ '/sorter/tuning/' | relative_url }}#object-tracker">Tuning</a>. The default, <strong>Ordered + Color</strong>, relies on pieces never passing each other on a one-way ring: it lines the boxes in each frame up with the pieces it is following, in travel order, and uses colour and size only to break ties.</li>
  <li><strong>Piece id: which piece is this, overall.</strong> The record that follows a piece to its bin. It is made on C4, when a piece lands in the drop zone and is photographed. It carries the pictures, the identification, the bin and any problems, and it is what the chute is handed. This is the id in the address of the <a href="{{ '/sorter/tracked-piece/' | relative_url }}">piece page</a>. A box that is tracked but never photographed, such as a one-frame blip, has a track id and no piece id.</li>
  <li><strong>Picture links: which earlier pictures show this piece.</strong> C2 and C3 keep pictures of the pieces they carry, with the time, the channel, the zone and the distance to the exit. After a piece is identified on C4, the machine looks for earlier pictures that probably show it. This is a guess made from timing and position. The best candidates are the C3 pictures taken near its exit, a few seconds before the piece reached C4. C2 pictures score low. The optional <a href="{{ '/sorter/tuning/' | relative_url }}#piece-link-experimental">piece-link model</a> can re-rank them. They appear on the piece page under <strong>Other channels</strong>. Pictures it is confident about can be added to the identification request, only when the model is on.</li>
</ul>

The feeder never needs to know which piece is which. C2 and C3 decide from zones alone: is there a piece in the drop zone, in the exit zone, anywhere. They use track ids only to follow a piece they are acting on: to tell when the piece they pushed off has gone, and to notice a piece that does not move with its channel.

### How a hand-off is detected

<ul class="bulleted-list">
  <li><strong>C2 or C3 to the next channel.</strong> The channel remembers the track id of the piece it is pushing off the exit. When that id has been gone for 0.15 seconds, the piece has fallen, and the exit holds as described above. A piece with no id counts as fallen when the exit zone is empty. The next channel is not told which piece is coming. A new box in its drop zone is the arrival. The machine also times how long each fall takes to land (it matches a landing within 4 seconds of a fall), and uses that for the hold once 20 landings are known.</li>
  <li><strong>C3 to C4.</strong> The same, plus one more step: a new track in C4's drop zone, photographed while the platter is still, is what creates the piece record. Nothing is carried over from C3's track.</li>
  <li><strong>C4 to the chute.</strong> The chute is handed the piece record, not an image. It holds it as the piece it is aimed for. C4 counts the piece as ejected when its track id has been gone for about a third of a second. At that point the record moves to the chute's drop slot, and the chute counts it as sorted after it settles.</li>
</ul>

<figure class="harness-figure">
  <div class="diagram diagram-wide">
    <svg viewBox="0 0 930 330" xmlns="http://www.w3.org/2000/svg" role="group" aria-label="Timeline of a hand-off from C3 to C4. C3&#x27;s track for the piece ends, C4 starts a new track for it, and the piece record is created when C4 photographs it. The ids on the two channels are different." font-family="inherit">
      <defs><marker id="fe-a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="var(--ink)"/></marker></defs>
      <style>.hz{cursor:help;outline:none}.hz:hover .hl,.hz:focus-visible .hl{stroke-width:2.5}.hz:focus-visible .hl{stroke-dasharray:4 3}</style>
      <text x="20.0" y="78.0" font-size="14" font-weight="700" text-anchor="start" fill="var(--ink)">C3</text>
      <text x="20.0" y="100.0" font-size="11" text-anchor="start" fill="var(--muted)">track #31</text>
      <text x="20.0" y="168.0" font-size="14" font-weight="700" text-anchor="start" fill="var(--ink)">C4</text>
      <text x="20.0" y="190.0" font-size="11" text-anchor="start" fill="var(--muted)">track #7</text>
      <text x="20.0" y="258.0" font-size="14" font-weight="700" text-anchor="start" fill="var(--ink)">Piece</text>
      <text x="20.0" y="280.0" font-size="11" text-anchor="start" fill="var(--muted)">record</text>
      <line x1="150" y1="88" x2="910" y2="88" stroke="var(--line)" stroke-width="1"/>
      <line x1="150" y1="178" x2="910" y2="178" stroke="var(--line)" stroke-width="1"/>
      <line x1="150" y1="268" x2="910" y2="268" stroke="var(--line)" stroke-width="1"/>
      <rect x="150" y="76" width="250" height="24" rx="4" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/>
      <text x="275.0" y="93.0" font-size="12" text-anchor="middle" fill="var(--ink)">tracked on C3 (#31)</text>
      <rect x="400" y="76" width="70" height="24" rx="4" fill="none" stroke="var(--ink)" stroke-width="1.5" stroke-dasharray="4 3"/>
      <text x="435.0" y="93.0" font-size="11" text-anchor="middle" fill="var(--muted)">gone 0.15 s</text>
      <rect x="400" y="108" width="360" height="14" rx="3" fill="#D01012" fill-opacity="0.2" stroke="#D01012" stroke-width="1"/>
      <text x="580.0" y="119.0" font-size="11" text-anchor="middle" fill="var(--ink)">exit holds about 1.5 s after the fall</text>
      <rect x="490" y="166" width="420" height="24" rx="4" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/>
      <text x="700.0" y="183.0" font-size="12" text-anchor="middle" fill="var(--ink)">tracked on C4 (#7)</text>
      <rect x="590" y="256" width="320" height="24" rx="4" fill="var(--surface)" stroke="var(--ink)" stroke-width="1.5"/>
      <text x="750.0" y="273.0" font-size="12" text-anchor="middle" fill="var(--ink)">piece record (made when photographed)</text>
      <line x1="150" y1="46" x2="150" y2="76" stroke="var(--ink)" stroke-width="1.5" stroke-dasharray="3 3"/>
      <text x="150.0" y="38.0" font-size="11" text-anchor="middle" fill="var(--ink)">C3 pushes the</text><text x="150.0" y="52.0" font-size="11" text-anchor="middle" fill="var(--ink)">lead piece</text>
      <line x1="470" y1="68" x2="470" y2="76" stroke="var(--ink)" stroke-width="1.5"/>
      <text x="470.0" y="62.0" font-size="11" text-anchor="middle" fill="var(--ink)">counted as fallen</text>
      <line x1="490" y1="100" x2="490" y2="166" stroke="var(--ink)" stroke-width="1.5" stroke-dasharray="3 3"/>
      <line x1="590" y1="190" x2="590" y2="256" stroke="var(--ink)" stroke-width="1.5" stroke-dasharray="3 3"/>
      <text x="482.0" y="140.0" font-size="11" text-anchor="end" fill="var(--ink)">new box in C4&#x27;s</text><text x="482.0" y="154.0" font-size="11" text-anchor="end" fill="var(--ink)">drop zone: arrival</text>
      <text x="598.0" y="217.0" font-size="11" text-anchor="start" fill="var(--ink)">platter still, photo burst taken,</text><text x="598.0" y="231.0" font-size="11" text-anchor="start" fill="var(--ink)">piece record created</text>
      <text x="910.0" y="40.0" font-size="11" text-anchor="end" fill="var(--muted)">time, not to scale</text>
    </svg>
  </div>
  <figcaption>A hand-off from C3 to C4. Nothing carries the id across: C4 starts its own track when the piece lands, and the piece record is made there. The next push waits until the hold ends.</figcaption>
</figure>

### How lost pieces are treated, channel by channel

<ul class="bulleted-list">
  <li><strong>C1.</strong> Nothing can be lost, because nothing is seen. A piece only counts once C2's camera sees it.</li>
  <li><strong>C2 and C3.</strong> A lost track costs little here, because no piece record exists yet. A brief miss is bridged by the tracker (by default it keeps a track for 1.5 seconds without a box) and by the drop zone staying occupied for half a second. A piece in an unseen arc is remembered by order, not by id: pieces keep their order on a rotor, so the next box to appear at the end of the arc is the oldest piece expected there. A piece that never appears is given up. The last pictures of a track are stored when it ends, because they tie the piece to its arrival on the next channel.</li>
  <li><strong>C4.</strong> A loss matters here, because the piece record and its photos hang on the track id. If a track is not seen for 0.7 seconds, the machine waits for a new track to appear at the same place, and gives the record to it: its photos, identification and place in the queue. Two ids closer than 8 degrees are treated as one piece. If nothing picks the piece up within 2 seconds it is <em>Lost by the camera</em>, as described under <a href="#when-something-goes-wrong">When something goes wrong</a>.</li>
  <li><strong>The chute.</strong> It only knows the record it was handed. If C4 loses that piece before it is ejected, the record is withdrawn and the chute goes back to idle.</li>
</ul>

### The numbers on the dashboard

With **Annotations** on, the camera views on the [dashboard]({{ '/sorter/dashboard/' | relative_url }}) draw the boxes the machine found. The numbers on them are track ids.

<figure class="harness-figure">
  <div class="diagram diagram-wide">
    <svg viewBox="0 0 930 330" xmlns="http://www.w3.org/2000/svg" role="group" aria-label="A mock-up of a classification channel camera view on the dashboard, with a green piece box labelled with a track id, a purple merged box labelled merged with a track id, and a grey box with no label." font-family="inherit">
      <defs><marker id="fa-a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="var(--ink)"/></marker></defs>
      <style>.hz{cursor:help;outline:none}.hz:hover .hl,.hz:focus-visible .hl{stroke-width:2.5}.hz:focus-visible .hl{stroke-dasharray:4 3}</style>
      <rect x="20" y="20" width="520" height="290" rx="8" fill="#26282b" stroke="var(--ink)" stroke-width="1.5"/>
      <circle cx="280" cy="165" r="120" fill="none" stroke="#00ffff" stroke-width="1.5"/>
      <circle cx="280" cy="165" r="62" fill="none" stroke="#00ffff" stroke-width="1.5"/>
      <rect x="120" y="130" width="34" height="24" fill="none" stroke="#00ff00" stroke-width="1.5"/>
      <rect x="120" y="112" width="35" height="16" fill="#000"/>
      <text x="124" y="125" font-size="11" fill="#00ff00">#12</text>
      <rect x="386" y="120" width="26" height="22" fill="none" stroke="#00ff00" stroke-width="1.5"/>
      <rect x="414" y="134" width="24" height="20" fill="none" stroke="#00ff00" stroke-width="1.5"/>
      <rect x="383" y="117" width="58" height="40" fill="none" stroke="#8000ff" stroke-width="2.5"/>
      <rect x="383" y="158" width="86" height="16" fill="#000"/>
      <text x="387" y="170" font-size="11" fill="#8000ff">merged #7</text>
      <rect x="262" y="265" width="30" height="24" fill="none" stroke="#a0a0a0" stroke-width="1"/>
      <rect x="570" y="40" width="30" height="22" fill="none" stroke="#00ff00" stroke-width="2.5"/>
      <text x="612.0" y="56.0" font-size="14" font-weight="700" text-anchor="start" fill="var(--ink)">Piece box</text>
      <text x="570.0" y="82.0" font-size="12" text-anchor="start" fill="var(--muted)">Green. The number is the track id this</text><text x="570.0" y="97.0" font-size="12" text-anchor="start" fill="var(--muted)">channel&#x27;s tracker gave the piece.</text>
      <rect x="570" y="130" width="30" height="22" fill="none" stroke="#8000ff" stroke-width="2.5"/>
      <text x="612.0" y="146.0" font-size="14" font-weight="700" text-anchor="start" fill="var(--ink)">Merged box</text>
      <text x="570.0" y="172.0" font-size="12" text-anchor="start" fill="var(--muted)">Purple, on C4 only. Nearby boxes joined into</text><text x="570.0" y="187.0" font-size="12" text-anchor="start" fill="var(--muted)">one. This is what C4 acts on, and the number is</text><text x="570.0" y="202.0" font-size="12" text-anchor="start" fill="var(--muted)">its track id.</text>
      <rect x="570" y="220" width="30" height="22" fill="none" stroke="#a0a0a0" stroke-width="2.5"/>
      <text x="612.0" y="236.0" font-size="14" font-weight="700" text-anchor="start" fill="var(--ink)">Past the exit</text>
      <text x="570.0" y="262.0" font-size="12" text-anchor="start" fill="var(--muted)">Grey, no number. A piece in the band just past</text><text x="570.0" y="277.0" font-size="12" text-anchor="start" fill="var(--muted)">a feeder channel&#x27;s exit.</text>
    </svg>
  </div>
  <figcaption>What the labels on a camera view mean. The numbers are track ids for that channel only, not the piece id on the piece page.</figcaption>
</figure>

<ul class="bulleted-list">
  <li><strong>A track id belongs to one channel.</strong> The same piece has a different number on C3 and on C4, and neither is the piece id on the <a href="{{ '/sorter/tracked-piece/' | relative_url }}">piece page</a>.</li>
  <li><strong>A number can change.</strong> If the tracker loses a piece and finds it again, it may be under a new id. On C4 the machine hands the piece record over to the new id when it can.</li>
</ul>


## Why is it waiting?

<ul class="bulleted-list">
  <li><strong>C2 or C3 has a piece at its exit and does not move:</strong> the next stage is not ready. For C2, C3's drop zone has a piece. For C3, C4 is turning or has a piece in its drop zone. Or the hold after a fall is still running.</li>
  <li><strong>C4 has a piece in its drop zone and does not turn:</strong> it is still photographing the piece, or the head is not identified yet, or the chute is not aimed for the head yet.</li>
  <li><strong>The chute moves while everything else is still:</strong> normal. It aims while C4 photographs.</li>
  <li><strong>Pieces arrive slowly:</strong> a wide drop zone makes the channel before it wait more often. See <a href="{{ '/sorter/zones/' | relative_url }}">Zones</a>.</li>
  <li><strong>Everything has stopped and the dashboard shows a card:</strong> an incident. See below.</li>
</ul>

## When something goes wrong

The machine never guesses a bin for a piece it is unsure of. It sends the piece to the misc bin and writes a note on the piece's page, under [Problems]({{ '/sorter/tracked-piece/' | relative_url }}#problems). The names in italics below are the ones you will see there.

### Identification fails

<ul class="bulleted-list">
  <li><strong>No answer in time.</strong> The pictures are sent, and if nothing comes back within the <strong>Classify timeout</strong> (30 seconds by default), the piece goes to misc as <em>Identification failed</em>. C4 does not hand a piece to the chute before it has an answer or a timeout, so a slow answer holds the cycle: the platter does not turn, and once the next piece has landed, C3 waits behind it.</li>
  <li><strong>The request fails.</strong> A network error gives <em>Identification failed</em> and misc.</li>
  <li><strong>Nothing matches.</strong> There was no usable picture of the piece, or the request worked and found no part. The piece goes to misc as unknown or not found. There is no problem note, because nothing broke.</li>
  <li><strong>The color model does not answer.</strong> The piece is still sorted, using Brickognize's color. The note is <em>Color model didn't answer</em>.</li>
</ul>

The timeout is on [Tuning]({{ '/sorter/tuning/' | relative_url }}).

### A piece goes out of view

<ul class="bulleted-list">
  <li><strong>Part of C2's or C3's ring is outside the camera's picture.</strong> A piece vanishes where the unseen arc begins and reappears where it ends. The machine remembers it, keeps turning the channel, and never turns it so far that the piece could pass the staging zone unseen. It gives up on the piece if it has not reappeared a little past the end of the arc. This only works once you have set the <strong>Out of view</strong> angles, which are off by default. See <a href="{{ '/sorter/feeder-simple-pulse/' | relative_url }}#out-of-view">Feeder simple pulse</a>.</li>
  <li><strong>The detector misses a piece for a frame or two.</strong> A drop zone that has seen a piece counts as occupied for half a second after the last sighting (<strong>Detection persistence</strong>), so the channel before it does not feed into a zone that is not really empty.</li>
  <li><strong>C4 loses a piece.</strong> If the camera has not seen a piece for 0.7 seconds, the machine drops it. If a new id turns up at the same place within 2 seconds, the piece is handed over to it and carries on. If not, the piece is <em>Lost by the camera</em>: no bin counts it. If it was the piece the chute was aimed for, the chute is released so it does not wait for a drop that will not happen.</li>
  <li><strong>C4 first sees a piece away from the drop zone.</strong> It was never photographed. After 4 seconds as the head of the queue it goes to misc as <em>Never photographed</em>, so it cannot block the channel.</li>
</ul>

### Several pieces at once

C4 can only identify one piece at a time. Any of these makes every piece involved a double feed, which is not identified and goes to misc:

<ul class="bulleted-list">
  <li>Two boxes of similar size within 25 degrees of each other in the drop zone while the platter is still.</li>
  <li>The piece's box grows by more than half after it has settled, because a second piece landed against it.</li>
  <li>While it is photographed, the detector keeps drawing the same separate boxes inside the piece's box.</li>
  <li>A second piece lands while the platter is turning the first one off the drop zone. The note is <em>Second piece came in late</em>.</li>
  <li>After it leaves the drop zone, a piece shows two separate boxes, or another piece appears beside it, and stays.</li>
</ul>

An assembly whose parts lie side by side can look like two pieces, and goes to misc too. No bin is right for it either.

If the machine loses a double-feed piece before it has been sent anywhere, the piece may still be riding the platter. For the next two ejects every door stays open, so it cannot fall into a sorted bin. The pieces that go to misc meanwhile get <em>Held for misc</em>.

Earlier in the line, two pieces that fall together from C2 or C3 are not an incident. The channel tries to prevent it: the hold after a fall, the shake at the exit, and the **Most pieces** limits on C2 and C3 (all on [Feeder simple pulse]({{ '/sorter/feeder-simple-pulse/' | relative_url }})). The pair then arrives on C4 and is caught there.

### A piece does not leave

<ul class="bulleted-list">
  <li><strong>It does not fall off C4's exit.</strong> If a piece counted as ejected is still at the exit a second later, the channel turns 15 degrees to push it off, up to three times (<em>Pushed off the exit</em>). If the turn meant to drop it takes more than 15 seconds, the piece is counted as dropped anyway (<em>Didn't fall</em>).</li>
  <li><strong>It rides round and comes back</strong> (a tyre can grip the platter). If the same part in the same color is identified again soon after one was dropped, the second record is not counted, and the <em>piece circling</em> incident shakes it off.</li>
  <li><strong>C4 stops making progress with a piece on it.</strong> After 30 seconds the channel turns up to two full turns with every door open. The pieces on it go to the bucket (<em>Swept off</em>). If it is still not clear, the <em>stuck</em> incident opens and waits for you.</li>
  <li><strong>A piece is stuck where pieces land on C2 or C3.</strong> It holds back the channel above, and the <em>piece held</em> incident opens.</li>
  <li><strong>Moving the pieces takes too long.</strong> Staging gives up after 15 seconds and the cycle goes on from waiting.</li>
  <li><strong>No next piece comes</strong> (the feeder is empty or stalled). After 12 seconds the head is ejected alone, to its own bin.</li>
</ul>

### The chute and the bins

<ul class="bulleted-list">
  <li><strong>No bin for the piece.</strong> By default the piece goes to the bucket. If you set the incident to Manual, the machine holds until you assign a bin or send it to the bucket.</li>
  <li><strong>The piece is too big for any bin, or for its bin's layer.</strong> Every door opens and it falls straight down to the bottom bin.</li>
  <li><strong>A door does not answer.</strong> The chute tries the other layers. If none answers, the <em>bin doors not answering</em> incident opens and the machine pauses.</li>
  <li><strong>The chute loses its position.</strong> A motor stall stops the machine with <em>chute needs homing</em>. Every so often the chute also finds its home switch to check for drift, and corrects it.</li>
  <li><strong>The piece the chute is aimed for is lost before it drops.</strong> The chute goes back to idle and aims again for the next piece.</li>
</ul>

## When the machine stops by itself

The cases above, such as a stuck piece on C4 or a piece held on C2 or C3, open an incident and hold the machine until they are cleared or handled. Two more hold it on their own: a motor stall (check the named motor turns freely, then press **Done**) and a chute that has lost its position (press **Home chute**).

What each incident does, and whether the machine tries to fix it itself, is under [Incident handling]({{ '/sorter/incident-handling/' | relative_url }}).
