<!--
	A line chart of the last few minutes, on a well, with a y axis, a time
	axis and a hover readout. One series is drawn in the primary with no
	legend; two to four take the series colors in order, each named with its
	latest value in the legend (docs/color.md#the-series-colors). The caller
	keeps the order the same from one load to the next, so a series keeps its
	color.
-->
<script lang="ts">
	export type ChartSeries = { name: string; values: (number | null)[] };

	let {
		title,
		times,
		series,
		unit,
		min,
		max,
		digits = 0,
		height = 140
	}: {
		title: string;
		// Unix seconds, one per point, oldest first.
		times: number[];
		series: ChartSeries[];
		unit: string;
		// A fixed range (0 to 100 for a percentage); otherwise it fits the data.
		min?: number;
		max?: number;
		digits?: number;
		height?: number;
	} = $props();

	const COLORS = ['var(--series-1)', 'var(--series-2)', 'var(--series-3)', 'var(--series-4)'];
	const PAD = { left: 34, right: 8, top: 8, bottom: 20 };

	let width = $state(0);
	let hover = $state<number | null>(null);

	const shown = $derived(series.slice(0, 4));
	const color = (i: number) => (shown.length === 1 ? 'var(--primary)' : COLORS[i]);

	// Round steps (1, 2 or 5 times a power of ten) giving about four lines.
	function niceStep(span: number): number {
		const raw = span / 4;
		const pow = 10 ** Math.floor(Math.log10(raw || 1));
		const f = raw / pow;
		return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10) * pow;
	}
	const range = $derived.by(() => {
		const all = shown.flatMap((s) => s.values).filter((v): v is number => v != null);
		let lo = min ?? (all.length ? Math.min(...all) : 0);
		let hi = max ?? (all.length ? Math.max(...all) : 1);
		if (hi - lo < 1e-9) {
			lo -= 1;
			hi += 1;
		}
		const step = niceStep(hi - lo);
		if (min == null) lo = Math.floor(lo / step) * step;
		if (max == null) hi = Math.ceil(hi / step) * step;
		const ticks: number[] = [];
		for (let v = Math.ceil(lo / step) * step; v <= hi + step * 1e-6; v += step) ticks.push(v);
		return { lo, hi, ticks };
	});

	const plotW = $derived(Math.max(1, width - PAD.left - PAD.right));
	const plotH = $derived(height - PAD.top - PAD.bottom);
	const t0 = $derived(times[0] ?? 0);
	const t1 = $derived(times.at(-1) ?? 1);
	const x = (t: number) => PAD.left + (t1 > t0 ? ((t - t0) / (t1 - t0)) * plotW : plotW);
	const y = (v: number) => PAD.top + (1 - (v - range.lo) / (range.hi - range.lo)) * plotH;

	// A line per series, broken where a value is missing.
	function path(values: (number | null)[]): string {
		let d = '';
		let pen = false;
		values.forEach((v, i) => {
			if (v == null || times[i] == null) {
				pen = false;
				return;
			}
			d += `${pen ? 'L' : 'M'}${x(times[i]).toFixed(1)},${y(v).toFixed(1)}`;
			pen = true;
		});
		return d;
	}

	// The time axis in whole minutes before now.
	const minuteTicks = $derived.by(() => {
		const spanMin = (t1 - t0) / 60;
		const every = spanMin > 20 ? 10 : spanMin > 8 ? 2 : 1;
		const out: { t: number; label: string }[] = [];
		for (let m = 0; m <= spanMin + 1e-6; m += every) {
			out.push({ t: t1 - m * 60, label: m === 0 ? 'now' : `−${m} min` });
		}
		return out;
	});

	const fmt = (v: number | null | undefined) => (v == null ? '–' : v.toFixed(digits));

	function onMove(event: PointerEvent) {
		if (times.length === 0) return;
		const rect = (event.currentTarget as SVGElement).getBoundingClientRect();
		const t = t0 + ((event.clientX - rect.left - PAD.left) / plotW) * (t1 - t0);
		let best = 0;
		for (let i = 1; i < times.length; i++) {
			if (Math.abs(times[i] - t) < Math.abs(times[best] - t)) best = i;
		}
		hover = best;
	}
	const hoverAgo = $derived.by(() => {
		if (hover == null) return '';
		const s = Math.round(t1 - times[hover]);
		return s < 5 ? 'now' : s < 60 ? `${s} s ago` : `${Math.floor(s / 60)} min ${s % 60} s ago`;
	});
</script>

<div class="rounded-control bg-well p-3">
	<div class="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1 text-sm">
		<span class="text-ink-muted">{title}</span>
		{#if shown.length === 1}
			<span class="num text-ink">{fmt(shown[0].values.at(-1))} {unit}</span>
		{:else}
			<span class="flex flex-wrap gap-x-3 gap-y-1">
				{#each shown as s, i (s.name)}
					<span class="inline-flex items-center gap-1.5 text-ink-muted">
						<span class="inline-block h-0.5 w-3 rounded-full" style:background-color={color(i)}
						></span>
						{s.name} <span class="num text-ink">{fmt(s.values.at(-1))}</span>
					</span>
				{/each}
			</span>
		{/if}
	</div>
	<div class="relative mt-2" bind:clientWidth={width}>
		{#if width > 0}
			<svg
				{width}
				{height}
				class="block touch-none"
				role="img"
				aria-label={title}
				onpointermove={onMove}
				onpointerleave={() => (hover = null)}
			>
				{#each range.ticks as v (v)}
					<line x1={PAD.left} x2={width - PAD.right} y1={y(v)} y2={y(v)} stroke="var(--line)" />
					<text
						x={PAD.left - 6}
						y={y(v)}
						dy="0.32em"
						text-anchor="end"
						class="num fill-ink-muted text-xs"
						>{v.toFixed(Math.max(0, -Math.floor(Math.log10(niceStep(range.hi - range.lo)))))}</text
					>
				{/each}
				{#each minuteTicks as tick (tick.t)}
					<text
						x={x(tick.t)}
						y={height - 4}
						text-anchor={tick.label === 'now' ? 'end' : 'middle'}
						class="fill-ink-muted text-xs">{tick.label}</text
					>
				{/each}
				{#each shown as s, i (s.name)}
					<path
						d={path(s.values)}
						fill="none"
						stroke={color(i)}
						stroke-width="1.5"
						stroke-linejoin="round"
						vector-effect="non-scaling-stroke"
					/>
				{/each}
				{#if hover != null}
					<line
						x1={x(times[hover])}
						x2={x(times[hover])}
						y1={PAD.top}
						y2={PAD.top + plotH}
						stroke="var(--line-strong)"
					/>
					{#each shown as s, i (s.name)}
						{@const v = s.values[hover]}
						{#if v != null}
							<circle
								cx={x(times[hover])}
								cy={y(v)}
								r="4"
								fill={color(i)}
								stroke="var(--well)"
								stroke-width="2"
							/>
						{/if}
					{/each}
				{/if}
			</svg>
			{#if hover != null}
				{@const left = x(times[hover])}
				<div
					class="pointer-events-none absolute top-1 z-10 rounded-control border border-line bg-raised px-2.5 py-1.5 text-xs text-ink"
					style:left="{left > width / 2 ? left - 8 : left + 8}px"
					style:transform={left > width / 2 ? 'translateX(-100%)' : undefined}
				>
					<div class="text-ink-muted">{hoverAgo}</div>
					{#each shown as s, i (s.name)}
						<div class="flex items-center gap-1.5 whitespace-nowrap">
							<span class="inline-block h-0.5 w-3 rounded-full" style:background-color={color(i)}
							></span>
							<span class="text-ink-muted">{s.name}</span>
							<span class="num ml-auto pl-2 text-ink">{fmt(s.values[hover])} {unit}</span>
						</div>
					{/each}
				</div>
			{/if}
		{:else}
			<div style:height="{height}px"></div>
		{/if}
	</div>
</div>
