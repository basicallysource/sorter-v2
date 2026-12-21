---
layout: default
title: Build the hex frame
type: how-to
section: hardware
slug: assembly-hex-frame
kicker: Bin frame — Build the hex frame
lede: The hexagonal aluminum-and-bracket ring shared by every layer. Build one per planned layer, plus one for the top interface.
permalink: /hardware/assembly/distribution/bin-frame/hex-frame/
og_image: https://assets.basically.website/sorter-docs/assembly-hex-frame-finished-top-down-w1600-a62a42d595ca.jpg
author: barthel
contributors: [brickcyclealice, zed0]
parts_needed:
  - part: ext-2020-ag
    qty: 6
  - part: ext-bracket-left
    qty: 6
  - part: ext-bracket-cover
    qty: 6
  - part: ext-2020-bh
    qty: 6
  - part: frame-crossbeam
    qty: 6
  - part: frame-90deg-bracket
    qty: 12
  - part: scr-m5-16-shcs
    qty: 12
tools_needed: ["Hex key, 3 mm for a button head or 4 mm for a socket head", "Mallet or hammer with a cloth to protect the brackets"]
last_verified: 2026-09-24
---

This guide builds one hexagonal frame: the outer ring of A extrusion and External bracket — side, with the six B spokes and Frame crossbeams held inside it by the Frame 90° brackets. No fasteners are used from step 2 onward.

An N-layer machine needs **N + 1 of these**: one per planned layer, plus one for the [top interface]({{ '/hardware/assembly/distribution/top-interface/' | relative_url }}). The [bottom interface]({{ '/hardware/assembly/distribution/bin-frame/bottom-interface/' | relative_url }}) does not get a frame of its own — it hangs underneath the bottom layer's frame, off the same six spokes.

Pieces A and B are 2020 aluminum extrusion, cut to length. Each frame uses 6 A (320mm) and 6 B (158mm); the [framing cut list](https://parts-calculator.basically.website/framing) has the exact dimensions.

This frame's fastener total is fixed: 12 M5x16 screws, one per extrusion end and so two per bracket, all driven in step 1. Steps 2 through 8 use none, and the frame needs no T-nuts of its own. The options in step 1 add hardware on top of that total, and each says how much. The bin retainers that later bolt to this ring do use T-nuts, but with the roll-in T-nuts this machine specifies those go into the slot on the [Bin retainers]({{ '/hardware/assembly/distribution/bin-frame/bin-retainers/' | relative_url }}) page, at the step that uses them.

{% include fastener-legend.html %}

{% include step.html n="1" title="Assemble the outer ring" %}

<div class="img-row">
  <figure>
    <img src="https://assets.basically.website/sorter-docs/assembly-regular-layers-frame-corner-joint-w1600-a47ad55fb797.png" alt="Two A aluminum extrusions meeting at an External bracket — side, forming one corner of the hexagon">
    <figcaption><cite>Photo: zed0.</cite></figcaption>
  </figure>
  <figure>
    <img src="https://assets.basically.website/sorter-docs/assembly-regular-layers-frame-corner-joint-angled-w1600-6265c41bbf5f.png" alt="Angled view of the same corner joint, showing the fasteners along the extrusion">
    <figcaption><cite>Photo: zed0.</cite></figcaption>
  </figure>
</div>

Slide piece A (Hex outer horizontal, 320mm) of aluminum extrusion into an External bracket — side. Where the extrusion goes in, the bracket has two holes next to each other, and you use one of them.

**Standard:** use an {% include fastener.html size="M5" variant="socket-button" length="16" %} screw to tap directly through the outer of the two adjacent holes on the External bracket — side (the smaller of the pair), bracing it against the extrusion.

**Option:** if you would rather not tap and brace, place T-nuts in the extrusion and use the inner holes (the larger of the pair) to fasten into them instead. That is 12 more {% include fastener.html size="M5" variant="t-nut" text="M5 T-nuts" %} per frame, on top of the parts list above.

<div class="callout">
  <p>Taking the T-nut option? Use {% include fastener.html size="M5" variant="socket-button" length="12" %} screws for it, not the 16 mm ones. That is 12 {% include fastener.html size="M5" variant="socket-button" length="12" %} screws per frame in place of the 12 M5 × 16, and like the T-nuts they are not in the parts list above.</p>
</div>

The bracket carries other holes that neither method uses. Leave those empty, except the inward-facing one described in the next option.

**Option:** for firmer corners, use the hole on the inward-facing side of each arm, further along the extrusion than the pair. A screw there goes into a T-nut in the slot the hole points at and clamps the bracket to the extrusion. It works with either method above. It does not hold the spoke assembly in the ring; the option in step 8 does that.

Put the T-nut in before the extrusion goes into its bracket: 52 mm from each end of the extrusion, in the slot the hole will point at. From step 5 the Frame 90° brackets cover that slot and a T-nut can no longer be added. With the nuts in, drive an {% include fastener.html size="M5" variant="socket-button" length="16" %} screw through each of the 12 holes whenever suits you, in step 1 while the ring is open or later. Per frame that is 12 {% include fastener.html size="M5" variant="socket-button" length="16" %} screws and 12 {% include fastener.html size="M5" variant="t-nut" text="M5 T-nuts" %}, on top of the parts list above and of the other options in this step.

If you are using slide-in T-nuts rather than the roll-in ones this machine specifies, insert 4 into the outermost section of the extrusion before connecting the next External bracket — side, as this is the last time the ends of the extrusion are accessible. Those 4 are for the [bin retainers]({{ '/hardware/assembly/distribution/bin-frame/bin-retainers/' | relative_url }}), and [Fitting T-nuts]({{ '/hardware/helpers/t-nuts/' | relative_url }}) lists every other place the same applies. With roll-in T-nuts there is nothing to do here.

Repeat these steps to make two semi-circles: each is three sections of A extrusion (320mm) joined by three External bracket — side pieces. Slot the two half-hexagons together into a full hexagon and secure the join with 2 more {% include fastener.html size="M5" variant="socket-button" length="16" %} screws. Build it this way rather than working your way around the hexagon.

<figure class="single-figure">
  <img class="doc-figure" src="https://assets.basically.website/sorter-docs/assembly-regular-layers-two-half-hexagons-full-5e7c0f80f57f.png" alt="Two three-section half-hexagons laid out before being joined into a full hexagon">
  <figcaption><cite>Photo: zed0.</cite></figcaption>
</figure>

Set the ring aside; it goes on last, in step 5.

{% include step.html n="2" title="Slide a spoke and crossbeam together" %}

<figure class="single-figure">
  <img class="doc-figure" src="https://assets.basically.website/sorter-parts/hex-frame-spoke-crossbeam-slide-full-dbf46c1f9948.jpg" alt="A grey B spoke and a teal Frame crossbeam slid together over a length of aluminum extrusion, the crossbeam upside down">
  <figcaption><cite>Photo: BrickCycleAlice.</cite></figcaption>
</figure>

This part of the build has no hardware at all — every joint from here is a slide-in fit. It's a little fiddly, and a second pair of hands helps, but it's doable solo. Until the whole hexagon of spokes is closed the parts can feel loose and want to fall out with a small bump; once it's all together it's stable.

Slide a B spoke (158mm) and a Frame crossbeam together. For easy assembly, start with the crossbeam **upside down**.

{% include step.html n="3" title="Continue around the hexagon" %}

<div class="img-row">
  <figure>
    <img class="doc-figure" src="https://assets.basically.website/sorter-parts/hex-frame-ring-nearly-closed-full-e0399f3e9cf2.jpg" alt="Five spoke-and-crossbeam joints forming most of a hexagon, one B spoke and its extrusion still sitting loose at the open side">
    <figcaption><cite>Photo: BrickCycleAlice.</cite></figcaption>
  </figure>
</div>

Repeat step 2 around the hexagon until you have used **6 Frame crossbeams and 5 B spokes (158mm)**. Deliberately hold the 6th spoke back — it closes the loop later, in step 7.

{% include step.html n="4" title="Fit 10 of the 12 Frame 90° brackets" %}

<div class="img-row">
  <figure>
    <img class="doc-figure" src="https://assets.basically.website/sorter-parts/hex-frame-brackets-ten-on-full-377acf718d17.jpg" alt="The near-complete spoke ring with a Frame 90 degree bracket pair at five of the six spoke junctions, two spare brackets and the loose spoke sitting at the open sixth junction"><figcaption><cite>Photo: BrickCycleAlice.</cite></figcaption>
  </figure>
  <figure>
    <img class="doc-figure" src="https://assets.basically.website/sorter-parts/hex-frame-bracket-seating-closeup-full-ebd9a6cd0532.jpg" alt="Close-up of a Frame 90 degree bracket's short leg seated on the spoke extrusion and its long leg reaching out toward where the outer ring will sit">
    <figcaption><cite>Photo: BrickCycleAlice.</cite></figcaption>
  </figure>
</div>

At each of the 5 closed spoke junctions, slide a pair of Frame 90° brackets on: the **short leg onto the spoke**, the **long leg facing outward**. Use 10 brackets for now — hold the last 2 back for the 6th junction, closed in step 7.

{% include step.html n="5" title="Fit the outer ring" %}

<div class="img-row">
  <figure>
    <img class="doc-figure" src="https://assets.basically.website/sorter-parts/hex-frame-outer-ring-dropped-on-full-acf8eb045b56.jpg" alt="The outer aluminum hexagon ring from step 1 dropped over the spoke assembly, mostly seated with one corner still proud">
    <figcaption><cite>Photo: BrickCycleAlice.</cite></figcaption>
  </figure>
  <figure>
    <img class="doc-figure" src="https://assets.basically.website/sorter-parts/hex-frame-bracket-leg-in-extrusion-closeup-full-7f60da969225.jpg" alt="Close-up of a Frame 90 degree bracket's long leg slotted into the T-slot channel of the A extrusion">
    <figcaption><cite>Photo: BrickCycleAlice.</cite></figcaption>
  </figure>
</div>

Grab the outer hexagon ring you set aside in step 1 and place it over the top of the spoke assembly. Wiggle it and apply outward pressure until all 10 long legs of the Frame 90° brackets are slotted into the T-slot channel of the A extrusion (320mm) — this is a slide fit, not a screw.

{% include step.html n="6" title="Flip the frame" %}

<figure class="single-figure">
  <img class="doc-figure" src="https://assets.basically.website/sorter-parts/hex-frame-flipped-full-c10c5444b41b.jpg" alt="The assembled frame flipped over, held together with outward pressure on the brackets">
  <figcaption><cite>Photo: BrickCycleAlice.</cite></figcaption>
</figure>

While holding the brackets in the ring, flip the whole assembly over — outward pressure on the brackets helps keep everything seated as you do. This is not just a change of viewing angle: the spoke assembly flips relative to the outer ring. Once flipped, the frame is the right way up for the finished build. (It's flipped again later, when it's actually attached to the machine — not relevant at this stage.)

{% include step.html n="7" title="Close the ring" %}

<figure class="single-figure">
  <img class="doc-figure" src="https://assets.basically.website/sorter-parts/hex-frame-closing-final-joint-full-0ca2fb7b60c0.jpg" alt="Close-up of the final spoke joint closing, with the last two Frame 90 degree brackets going onto the corner">
  <figcaption><cite>Photo: BrickCycleAlice.</cite></figcaption>
</figure>

Slide the final B spoke (158mm) in from the top to close the ring, then fit the last 2 Frame 90° brackets at that junction.

{% include step.html n="8" title="Check and snug every joint" %}

Double-check that every Frame 90° bracket is still fully seated in its slot. A light hammer tap on each bracket, from the inside of the ring toward the outside, helps snug all the connections — use a mallet, or put a cloth between a hammer and the bracket, so you aren't striking the plastic directly. Work your way around the frame a couple of times with even pressure at every joint, rather than one hard push on a single bracket.

<div class="callout">
  <p>The brackets hold by friction, so the frame can stay looser than a screwed joint. If it still shakes apart when you lift or move it, the Frame 90° brackets have holes you can fasten through. The build doesn't need them, so only use them if the frame won't stay together. They are separate from the inward-hole screws in step 1, which firm the outer ring and do not hold these brackets.</p>
</div>

{% include step.html n="9" title="Fit the External bracket — covers" %}

<div class="callout callout-warning">
  <span class="callout-icon" aria-hidden="true">⚠</span>
  <p><strong>Building the bottom layer's frame?</strong> That one takes no External bracket — covers, so skip this step. <a href="{{ '/hardware/assembly/distribution/bin-frame/bottom-layer/' | relative_url }}">Bottom layer</a> fits it with External bracket — foot covers instead, one printed part in place of the cover and the External bracket — bottom vertical together. Every other frame takes all six, the top interface's included.</p>
</div>

Push an External bracket — cover onto each of the six External bracket — sides. It takes no fasteners of its own, it is held by the fit; the side and the cover together form the collar that a layer's vertical extrusion later stands in.

This is the easy moment to do it. Once a vertical extrusion is standing in a collar, the cover is difficult to slide on past it.

<figure class="single-figure">
  <img class="doc-figure" src="https://assets.basically.website/sorter-docs/assembly-hex-frame-cover-fitted-on-collar-w1600-3fea0fa812e7.jpg" alt="A hex frame corner with the cover pushed onto the External bracket side, the two closing into a round collar whose square socket is empty, no vertical extrusion standing in it">
  <figcaption>The collar closed, cover pushed on. The square socket stays empty at this stage; a vertical extrusion stands in it later, on whichever page turns this frame into a layer. <cite>Photo: BrickCycleAlice.</cite></figcaption>
</figure>

## The finished result

<figure class="single-figure">
  <img class="doc-figure" src="https://assets.basically.website/sorter-docs/assembly-hex-frame-finished-top-down-w1600-a62a42d595ca.jpg" alt="A finished hex frame from above: six B spokes and their printed crossbeams forming the inner ring inside the aluminum outer hexagon, with a printed corner bracket at each of the six vertices">
  <figcaption>A finished hex frame, from above. <cite>Photo: BrickCycleAlice.</cite></figcaption>
</figure>

The [Bin frame]({{ '/hardware/assembly/distribution/bin-frame/' | relative_url }}) page contains the instructions for the entire stack, and is where you should return once you're done here.
