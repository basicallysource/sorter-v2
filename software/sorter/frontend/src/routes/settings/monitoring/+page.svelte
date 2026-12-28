<script lang="ts">
	import { getBackendHttpBase, machineHttpBaseUrlFromWsUrl } from '$lib/backend';
	import { getMachineContext } from '$lib/machines/context';
	import Alert from '$lib/components/ui/Alert.svelte';
	import PageHeader from '$lib/components/ui/PageHeader.svelte';
	import Panel from '$lib/components/ui/Panel.svelte';
	import Stat from '$lib/components/ui/Stat.svelte';
	import CollapsibleSection from '$lib/components/CollapsibleSection.svelte';
	import ProgressBar from '$lib/components/ui/ProgressBar.svelte';
	import Button from '$lib/components/ui/Button.svelte';
	import SegmentedControl from '$lib/components/ui/SegmentedControl.svelte';
	import Gauge from '@lucide/svelte/icons/gauge';
	import Thermometer from '@lucide/svelte/icons/thermometer';
	import HistoryChart, { type ChartSeries } from '$lib/components/monitoring/HistoryChart.svelte';

	// The health of the computer the machine runs on (the Orange Pi), a
	// section for each part of the chip: the whole, the little cores, the big
	// cores, the NPU and the rest. Each shows its units' load and temperature
	// now, as tiles, and over the last 10 minutes, as charts. The backend
	// samples every 2 s and keeps the 10 minutes, so the charts are full the
	// moment the page opens.
	const ctx = getMachineContext();

	function backendBase(): string {
		return machineHttpBaseUrlFromWsUrl(ctx.machine?.url) ?? getBackendHttpBase();
	}

	type Tone = 'success' | 'warning' | 'danger';
	type Brief = {
		at: number;
		cpu_percent: number | null;
		memory_percent: number | null;
		max_celsius: number | null;
		per_core_percent?: (number | null)[];
		celsius?: Record<string, number>;
		npu_percent?: number[] | null;
	};
	type Core = {
		name: string;
		model: string | null;
		kind: 'big' | 'little' | null;
		mhz: number;
		max_mhz: number | null;
		hardware_max_mhz: number | null;
	};
	type Temp = { name: string; celsius: number };
	type Health = {
		interval_s: number;
		latest: {
			cpu: {
				percent: number | null;
				per_core_percent: (number | null)[];
				load: number[] | null;
				cores: Core[];
			};
			memory: {
				total_bytes: number | null;
				available_bytes: number | null;
				used_percent?: number;
				swap_total_bytes?: number;
				swap_used_bytes?: number;
			};
			temperatures: Temp[];
			npu_percent: number[] | null;
			// Which camera channel's model each NPU core runs, by core number.
			npu_channels?: Record<string, string>;
			disk: {
				path: string;
				total_bytes: number;
				free_bytes: number;
				used_percent: number | null;
			} | null;
			process: { cpu_percent: number | null; pid: number; rss_bytes?: number; threads?: number };
			uptime_s: number | null;
		};
		history: Brief[];
	};
	// One part of the chip: its units' load, its sensors' temperatures.
	type Unit = {
		name: string;
		core?: number;
		pct: number | null;
		sub?: string;
		subWarn?: boolean;
		values: (number | null)[];
	};
	// `label` is what the page calls it; `name` is the kernel's (bigcore0).
	type Sensor = {
		name: string;
		label: string;
		celsius: number;
		sub?: string;
		values: (number | null)[];
	};
	type Section = {
		key: string;
		title: string;
		description: string;
		units: Unit[];
		sensors: Sensor[];
	};

	let health = $state<Health | null>(null);
	let error = $state<string | null>(null);

	async function load() {
		try {
			const res = await fetch(`${backendBase()}/api/system/health`);
			if (!res.ok) throw new Error(`HTTP ${res.status}`);
			health = (await res.json()) as Health;
			error = null;
		} catch (e) {
			error = e instanceof Error ? e.message : 'Could not read the computer';
		}
	}

	// What the machine keeps on its card. The backend works it out once a
	// minute at most, so the page asks as often.
	type Storage = {
		disk: {
			path: string;
			total_bytes: number;
			free_bytes: number;
			used_percent: number | null;
		} | null;
		database: { path: string; file_bytes: number; wal_bytes: number; free_bytes: number | null };
		stores: {
			key: string;
			label: string;
			count: number | null;
			bytes: number | null;
			cap_bytes: number | null;
		}[];
	};
	let storage = $state<Storage | null>(null);
	async function loadStorage() {
		try {
			const res = await fetch(`${backendBase()}/api/system/storage`);
			if (res.ok) storage = (await res.json()) as Storage;
		} catch {
			// an older backend has no storage reading: the section stays out
		}
	}
	$effect(() => {
		void loadStorage();
		const id = setInterval(() => void loadStorage(), 60000);
		return () => clearInterval(id);
	});

	// What is running and what each takes, like top. The backend reads it on
	// request, so the page asks less often than for the health samples.
	type Proc = {
		pid: number;
		name: string;
		command: string;
		user: string | null;
		state: string;
		threads: number;
		core: number | null;
		rss_bytes: number;
		cpu_percent: number | null;
	};
	type Thread = {
		tid: number;
		name: string;
		state: string;
		core: number | null;
		cpu_percent: number | null;
	};
	type Processes = {
		window_s: number;
		memory_total_bytes: number | null;
		processes: Proc[];
		backend: { pid: number; threads: Thread[] };
	};
	let processes = $state<Processes | null>(null);
	async function loadProcesses() {
		try {
			const res = await fetch(`${backendBase()}/api/system/processes`);
			if (res.ok) processes = (await res.json()) as Processes;
		} catch {
			// an older backend has no process list: the section stays out
		}
	}
	$effect(() => {
		void loadProcesses();
		const id = setInterval(() => void loadProcesses(), 5000);
		return () => clearInterval(id);
	});

	const PROCESS_ROWS = 15;
	const THREAD_ROWS = 10;
	let processSort = $state<'cpu' | 'memory'>('cpu');
	let showAllProcesses = $state(false);
	const sortedProcesses = $derived.by(() => {
		const list = [...(processes?.processes ?? [])];
		list.sort((a, b) =>
			processSort === 'cpu'
				? (b.cpu_percent ?? -1) - (a.cpu_percent ?? -1) || b.rss_bytes - a.rss_bytes
				: b.rss_bytes - a.rss_bytes
		);
		return showAllProcesses ? list : list.slice(0, PROCESS_ROWS);
	});
	let showAllThreads = $state(false);
	const threadCount = $derived(processes?.backend.threads.length ?? 0);
	const busyThreads = $derived.by(() => {
		const list = [...(processes?.backend.threads ?? [])].sort(
			(a, b) => (b.cpu_percent ?? -1) - (a.cpu_percent ?? -1)
		);
		return showAllThreads ? list : list.slice(0, THREAD_ROWS);
	});
	// A process keeping one core busy reads 100 %; tinted the way a core is.
	function procTone(pct: number | null): string {
		const t = tone(pct, LOAD.good, LOAD.warn);
		return t && t !== 'success' ? TONE_INK[t] : '';
	}
	const STATES: Record<string, string> = {
		R: 'Running',
		S: 'Sleeping',
		D: 'Waiting on disk',
		Z: 'Zombie',
		T: 'Stopped',
		I: 'Idle'
	};

	$effect(() => {
		void load();
		const id = setInterval(() => void load(), 2500);
		return () => clearInterval(id);
	});

	const latest = $derived(health?.latest ?? null);
	const history = $derived(health?.history ?? []);
	const times = $derived(history.map((h) => h.at));

	const hottest = $derived.by(() => {
		const temps = latest?.temperatures ?? [];
		return temps.length ? temps.reduce((a, b) => (b.celsius > a.celsius ? b : a)) : null;
	});
	// A core held below the speed its hardware can reach: usually heat, or a
	// power-saving setting.
	const capped = (c: Core | null | undefined) =>
		c != null && c.max_mhz != null && c.hardware_max_mhz != null && c.max_mhz < c.hardware_max_mhz;
	const cappedCores = $derived((latest?.cpu.cores ?? []).filter(capped));

	// Which part of the chip a sensor sits on, by the name the kernel gives it.
	function sensorPart(name: string): 'little' | 'big' | 'npu' | 'cpu' | 'other' {
		if (/little/i.test(name)) return 'little';
		if (/big/i.test(name)) return 'big';
		if (/npu/i.test(name)) return 'npu';
		if (/cpu|core/i.test(name)) return 'cpu';
		return 'other';
	}
	const range = (ix: number[]) =>
		ix.length === 0 ? '' : ix.length === 1 ? `core ${ix[0]}` : `cores ${ix[0]}–${ix.at(-1)}`;

	function coreUnit(i: number): Unit {
		const core = latest?.cpu.cores[i];
		return {
			name: `Core ${i}`,
			core: i,
			pct: latest?.cpu.per_core_percent[i] ?? null,
			sub: core
				? capped(core)
					? `${core.mhz} MHz · capped at ${core.max_mhz}`
					: `${core.mhz} MHz`
				: undefined,
			subWarn: capped(core),
			values: history.map((h) => h.per_core_percent?.[i] ?? null)
		};
	}
	// What the page calls a sensor: the cores it sits on, in the same words
	// as the load tiles ("Cores 4–5", beside "Core 4"), or the part it
	// measures. The kernel's own name stays underneath.
	const PART_NAMES: Record<string, string> = {
		soc: 'Chip',
		center: 'Chip center',
		gpu: 'GPU',
		npu: 'NPU',
		ddr: 'RAM'
	};
	function sensor(t: Temp, cores?: string): Sensor {
		const label = cores
			? cores.charAt(0).toUpperCase() + cores.slice(1)
			: (PART_NAMES[t.name.toLowerCase()] ?? t.name);
		return {
			name: t.name,
			label,
			celsius: t.celsius,
			sub: label === t.name ? undefined : `${t.name} sensor`,
			values: history.map((h) => h.celsius?.[t.name] ?? null)
		};
	}

	const sections = $derived.by((): Section[] => {
		if (!latest) return [];
		const temps = latest.temperatures;
		const count = latest.cpu.per_core_percent.length;
		const all = Array.from({ length: count }, (_, i) => i);
		const kindOf = (i: number) => latest.cpu.cores[i]?.kind ?? null;
		const out: Section[] = [];
		const bigLittle =
			all.some((i) => kindOf(i) === 'big') && all.some((i) => kindOf(i) === 'little');

		if (bigLittle) {
			for (const kind of ['little', 'big'] as const) {
				const ix = all.filter((i) => kindOf(i) === kind);
				const model = latest.cpu.cores[ix[0]]?.model;
				// The kernel gives a cluster one sensor or several; several split
				// its cores between them in order (on the RK3588, bigcore0 is
				// cores 4–5 and bigcore1 cores 6–7).
				const own = temps.filter((t) => sensorPart(t.name) === kind);
				const share = Math.ceil(ix.length / Math.max(1, own.length));
				out.push({
					key: kind,
					title: `${kind === 'big' ? 'Big' : 'Little'} cores${model ? ` · ${model}` : ''}`,
					description:
						kind === 'big'
							? `Fast cores (${range(ix)}). Linux favours them for busy work: vision, the control loop.`
							: `Slower, frugal cores (${range(ix)}). Linux gives them the lighter work.`,
					units: ix.map(coreUnit),
					sensors: own.map((t, n) =>
						sensor(t, own.length > 1 ? range(ix.slice(n * share, (n + 1) * share)) : range(ix))
					)
				});
			}
		} else if (count > 0) {
			out.push({
				key: 'cpu',
				title: 'CPU cores',
				description: 'Linux moves the sorter’s work between the cores as it sees fit.',
				units: all.map(coreUnit),
				sensors: temps.filter((t) => sensorPart(t.name) === 'cpu').map((t) => sensor(t))
			});
		}

		const npuSensors = temps.filter((t) => sensorPart(t.name) === 'npu');
		if (latest.npu_percent || npuSensors.length) {
			out.push({
				key: 'npu',
				title: 'NPU',
				description:
					'The neural unit that runs the detection models. Each camera channel’s model has a core of its own, the same on every machine.',
				units: (latest.npu_percent ?? []).map((pct, i) => ({
					name: latest.npu_channels?.[String(i)]
						? `NPU ${i} · ${latest.npu_channels[String(i)]}`
						: `NPU ${i}`,
					pct,
					values: history.map((h) => h.npu_percent?.[i] ?? null)
				})),
				sensors: npuSensors.map((t) => sensor(t))
			});
		}

		return out;
	});

	// Overall: every part at a glance. Each section's load (the average of its
	// units), then every temperature sensor the board has, the chip-wide ones
	// (soc, gpu, ddr) only here.
	const overviewTiles = $derived.by(() => {
		const tiles: {
			name: string;
			value: string;
			t: Tone | undefined;
			word: string;
			sub?: string;
		}[] = [];
		for (const section of sections) {
			const loads = section.units.map((u) => u.pct).filter((v): v is number => v != null);
			if (!loads.length) continue;
			const avg = loads.reduce((a, b) => a + b, 0) / loads.length;
			const t = tone(avg, LOAD.good, LOAD.warn);
			tiles.push({
				name: section.key === 'npu' ? 'NPU' : section.title.split(' · ')[0],
				value: `${fmtPct(avg)} %`,
				t,
				word: t ? LOAD_WORD[t] : '',
				sub: `Average of ${loads.length}`
			});
		}
		return tiles;
	});
	type Tile = {
		kind: 'load' | 'temp';
		name: string;
		value: string;
		t: Tone | undefined;
		word: string;
		sub?: string;
		subWarn?: boolean;
	};
	function loadTile(u: Unit): Tile {
		const t = tone(u.pct, LOAD.good, LOAD.warn);
		const value = u.pct == null ? '–' : `${fmtPct(u.pct)} %`;
		return {
			kind: 'load',
			name: u.name,
			value,
			t,
			word: t ? LOAD_WORD[t] : '',
			sub: u.sub,
			subWarn: u.subWarn
		};
	}
	function tempTile(x: Sensor): Tile {
		const t = tone(x.celsius, HOT.good, HOT.warn);
		const value = `${x.celsius.toFixed(0)} °C`;
		return { kind: 'temp', name: x.label, value, t, word: t ? TEMP_WORD[t] : '', sub: x.sub };
	}

	// Every sensor, named as its section names it, the chip-wide ones by part.
	const overviewSensors = $derived.by(() => {
		const named = new Map(sections.flatMap((s) => s.sensors).map((x) => [x.name, x]));
		return (latest?.temperatures ?? []).map((t) => named.get(t.name) ?? sensor(t));
	});

	// Four lines at most to a chart (docs/color.md#the-series-colors).
	function chunks<T>(items: T[]): T[][] {
		const out: T[][] = [];
		for (let i = 0; i < items.length; i += 4) out.push(items.slice(i, i + 4));
		return out;
	}
	// Each core's line color in its chart, so the process and thread tables
	// can mark a core the same way. Colors repeat between charts (Core 0 and
	// Core 4 share one), so the tables keep the core's number beside it.
	const SERIES = ['var(--series-1)', 'var(--series-2)', 'var(--series-3)', 'var(--series-4)'];
	const coreColors = $derived.by(() => {
		const out = new Map<number, string>();
		for (const section of sections)
			for (const group of chunks(section.units))
				group.forEach((u, j) => {
					if (u.core != null) out.set(u.core, group.length > 1 ? SERIES[j] : 'var(--primary)');
				});
		return out;
	});

	const overall = (key: 'cpu_percent' | 'memory_percent' | 'max_celsius'): ChartSeries[] => [
		{ name: key, values: history.map((h) => h[key]) }
	];

	function fmtPct(v: number | null | undefined): string {
		return v == null ? '–' : v < 10 ? v.toFixed(1) : String(Math.round(v));
	}
	function fmtBytes(v: number | null | undefined): string {
		if (v == null) return '–';
		const gb = v / 1024 ** 3;
		return gb >= 1 ? `${gb.toFixed(1)} GB` : `${Math.round(v / 1024 ** 2)} MB`;
	}
	function fmtDuration(s: number | null | undefined): string {
		if (s == null) return '–';
		const d = Math.floor(s / 86400);
		const h = Math.floor((s % 86400) / 3600);
		const m = Math.floor((s % 3600) / 60);
		return d > 0 ? `${d}d ${h}h` : h > 0 ? `${h}h ${m}m` : `${m}m`;
	}
	// Lower is better: at or under `good` is fine, at or under `warn` a warning.
	function tone(v: number | null | undefined, good: number, warn: number): Tone | undefined {
		if (v == null) return undefined;
		return v <= good ? 'success' : v <= warn ? 'warning' : 'danger';
	}
	const LOAD = { good: 70, warn: 90 };
	const HOT = { good: 65, warn: 80 };
	const LOAD_WORD: Record<Tone, string> = { success: 'OK', warning: 'Busy', danger: 'Full' };
	const TEMP_WORD: Record<Tone, string> = { success: 'Cool', warning: 'Warm', danger: 'Hot' };
	const TONE_INK: Record<Tone, string> = {
		success: 'text-success-ink',
		warning: 'text-warning-ink',
		danger: 'text-danger-ink'
	};
	const TONE_SOFT: Record<Tone, string> = {
		success: 'bg-success-soft',
		warning: 'bg-warning-soft',
		danger: 'bg-danger-soft'
	};
</script>

<svelte:head><title>Sorter - Monitoring</title></svelte:head>

<div class="flex flex-col gap-(--gap-panels)">
	<PageHeader
		title="Monitoring"
		description="How the computer this machine runs on is holding up, part by part: load and heat now, and over the last 10 minutes."
	/>
	{#if error}<Alert tone="danger">Could not read the computer: {error}</Alert>{/if}

	{#if latest}
		{#if cappedCores.length > 0}
			<Alert tone="warning">
				{cappedCores.length} of {latest.cpu.cores.length} cores are held below their top speed (Core {cappedCores[0].name.replace(
					/^cpu/,
					''
				)}
				at most {cappedCores[0].max_mhz} of {cappedCores[0].hardware_max_mhz} MHz). That is usually heat,
				or a power-saving setting.
			</Alert>
		{/if}

		<CollapsibleSection title="Overall" storageKey="monitoring.overall">
			<div class="grid grid-cols-2 gap-px border-t border-line bg-line md:grid-cols-4">
				<div class="bg-surface">
					<Stat
						label="CPU"
						value={fmtPct(latest.cpu.percent)}
						unit="%"
						hint={latest.cpu.load
							? `Load ${latest.cpu.load.map((l) => l.toFixed(2)).join(' · ')}`
							: undefined}
						tone={tone(latest.cpu.percent, LOAD.good, LOAD.warn)}
					/>
				</div>
				<div class="bg-surface">
					<Stat
						label="Memory"
						value={fmtPct(latest.memory.used_percent)}
						unit="%"
						hint="{fmtBytes(latest.memory.available_bytes)} free of {fmtBytes(
							latest.memory.total_bytes
						)}"
						tone={tone(latest.memory.used_percent, 75, 90)}
					/>
				</div>
				<div class="bg-surface">
					<Stat
						label="Hottest"
						value={hottest ? hottest.celsius.toFixed(0) : '–'}
						unit={hottest ? '°C' : undefined}
						hint={hottest
							? (overviewSensors.find((x) => x.name === hottest.name)?.label ?? hottest.name)
							: 'No temperature sensors'}
						tone={tone(hottest?.celsius, HOT.good, HOT.warn)}
					/>
				</div>
				<div class="bg-surface">
					<Stat
						label="Disk"
						value={fmtPct(latest.disk?.used_percent)}
						unit="%"
						hint={latest.disk ? `${fmtBytes(latest.disk.free_bytes)} free` : undefined}
						tone={tone(latest.disk?.used_percent, 80, 90)}
					/>
				</div>
			</div>
			<div class="flex flex-col gap-3 border-t border-line p-(--pad-panel)">
				{#if overviewTiles.length > 0}
					{@render tileRow(
						'load',
						overviewTiles.map((tl) => ({ ...tl, kind: 'load' as const }))
					)}
				{/if}
				{#if overviewSensors.length > 0}
					{@render tileRow('temp', overviewSensors.map(tempTile))}
				{/if}
			</div>
			<div class="grid grid-cols-1 gap-3 p-(--pad-panel) pt-0 lg:grid-cols-3">
				<HistoryChart
					title="CPU, all cores"
					{times}
					series={overall('cpu_percent')}
					unit="%"
					min={0}
					max={100}
				/>
				<HistoryChart
					title="Memory used"
					{times}
					series={overall('memory_percent')}
					unit="%"
					min={0}
					max={100}
				/>
				<HistoryChart
					title="Hottest sensor"
					{times}
					series={overall('max_celsius')}
					unit="°C"
					digits={1}
				/>
			</div>
		</CollapsibleSection>

		{#each sections as section (section.key)}
			<CollapsibleSection title={section.title} storageKey="monitoring.{section.key}">
				<p class="px-(--pad-panel) pb-3 text-sm text-ink-muted">{section.description}</p>
				<div class="flex flex-col gap-3 px-(--pad-panel)">
					{#if section.units.length > 0}
						{@render tileRow('load', section.units.map(loadTile))}
					{/if}
					{#if section.sensors.length > 0}
						{@render tileRow('temp', section.sensors.map(tempTile))}
					{/if}
				</div>
				<div class="grid grid-cols-1 gap-3 p-(--pad-panel) lg:grid-cols-2">
					{#each chunks(section.units) as group, n (n)}
						<HistoryChart
							title={n === 0 ? 'Load' : 'Load, continued'}
							{times}
							series={group.map((u) => ({ name: u.name, values: u.values }))}
							unit="%"
							min={0}
							max={100}
						/>
					{/each}
					{#each chunks(section.sensors) as group, n (n)}
						<HistoryChart
							title={n === 0 ? 'Temperature' : 'Temperature, continued'}
							{times}
							series={group.map((s) => ({ name: s.label, values: s.values }))}
							unit="°C"
							digits={1}
						/>
					{/each}
				</div>
			</CollapsibleSection>
		{/each}

		<p class="-mt-2 text-xs text-ink-muted">
			Load is OK up to {LOAD.good} %, busy up to {LOAD.warn} %. Temperature is cool up to {HOT.good} °C,
			warm up to
			{HOT.warn} °C; the board slows itself down near 85 °C.
		</p>

		{#if storage}
			{@const card = storage.disk}
			{@const dbBytes = storage.database.file_bytes + storage.database.wal_bytes}
			<CollapsibleSection title="Storage" storageKey="monitoring.storage">
				<p class="px-(--pad-panel) pb-3 text-sm text-ink-muted">
					What the machine keeps on its card. Each store drops its oldest files when it reaches its
					cap, so a full store is normal; what matters is the card's free space.
				</p>
				<div
					class="grid grid-cols-2 gap-2 px-(--pad-panel) pb-(--pad-panel) sm:grid-cols-4 xl:grid-cols-6"
				>
					{#if card}
						{@const t = tone(card.used_percent, 80, 90)}
						{@render tile(
							'Card',
							`${fmtPct(card.used_percent)} % used`,
							t,
							t ? { success: 'OK', warning: 'Filling', danger: 'Full' }[t] : '',
							`${fmtBytes(card.free_bytes)} free of ${fmtBytes(card.total_bytes)}`
						)}
					{/if}
					{@render tile(
						'Database',
						fmtBytes(dbBytes),
						undefined,
						'',
						storage.database.free_bytes
							? `${fmtBytes(storage.database.free_bytes)} unused, being handed back`
							: 'SQLite, local_state.sqlite'
					)}
					{#each storage.stores as store (store.key)}
						<div class="min-w-0 rounded-control bg-well px-3 py-2.5">
							<div class="truncate text-sm text-ink-muted">{store.label}</div>
							<div class="num mt-1 text-xl leading-none font-medium text-ink">
								{fmtBytes(store.bytes)}
							</div>
							{#if store.cap_bytes}
								<div class="mt-2">
									<ProgressBar
										value={store.bytes ?? 0}
										max={store.cap_bytes}
										label="{store.label} against its cap"
									/>
								</div>
								<div class="mt-1 text-xs text-ink-muted">
									of {fmtBytes(store.cap_bytes)}{store.count != null
										? ` · ${store.count.toLocaleString()} files`
										: ''}
								</div>
							{:else if store.count != null}
								<div class="mt-1 text-xs text-ink-muted">
									{store.count.toLocaleString()} kept, no cap
								</div>
							{/if}
						</div>
					{/each}
				</div>
			</CollapsibleSection>
		{/if}

		{#if processes}
			<CollapsibleSection title="Processes" storageKey="monitoring.processes">
				{#snippet actions()}
					<span class="text-sm text-ink-muted">{processes?.processes.length} running</span>
					<SegmentedControl
						bind:value={processSort}
						options={[
							{ value: 'cpu', label: 'By CPU' },
							{ value: 'memory', label: 'By memory' }
						]}
						label="Sort processes"
						size="sm"
					/>
				{/snippet}
				<p class="px-(--pad-panel) pb-3 text-sm text-ink-muted">
					What is running and what each takes, over the last {processes.window_s.toFixed(0)} s. CPU is
					a share of one core: a process that keeps one core busy reads 100 %, one busy on several cores
					reads more. Core is the one it ran on last; a busy process moving from core to core is normal.
				</p>
				<div class="overflow-x-auto border-t border-line">
					<table class="data-table">
						<thead>
							<tr>
								<th>Process</th>
								<th class="num">PID</th>
								<th>User</th>
								<th class="num">CPU</th>
								<th>Core</th>
								<th class="num">Memory</th>
								<th class="num">Threads</th>
								<th>State</th>
							</tr>
						</thead>
						<tbody>
							{#each sortedProcesses as p (p.pid)}
								<tr>
									<td class="max-w-64 truncate" title={p.name}>
										{p.command}{#if p.pid === processes.backend.pid}
											<span class="ml-1.5 text-ink-muted">· Sorter backend</span>{/if}
									</td>
									<td class="num">{p.pid}</td>
									<td>{p.user ?? '–'}</td>
									<td class="num {procTone(p.cpu_percent)}">
										{p.cpu_percent == null ? '–' : `${fmtPct(p.cpu_percent)} %`}
									</td>
									<td>{@render coreCell(p.core)}</td>
									<td class="num">
										{#if p.rss_bytes > 0}{fmtBytes(
												p.rss_bytes
											)}{#if processes.memory_total_bytes}{' '}<span class="text-ink-muted"
													>· {fmtPct((100 * p.rss_bytes) / processes.memory_total_bytes)} %</span
												>{/if}{:else}–{/if}
									</td>
									<td class="num">{p.threads}</td>
									<td>{STATES[p.state] ?? p.state}</td>
								</tr>
							{/each}
						</tbody>
					</table>
				</div>
				{#if processes.processes.length > PROCESS_ROWS}
					<div class="border-t border-line px-2 py-1.5">
						<Button
							size="sm"
							variant="ghost"
							onclick={() => (showAllProcesses = !showAllProcesses)}
						>
							{showAllProcesses
								? `Show the top ${PROCESS_ROWS}`
								: `Show all ${processes.processes.length}`}
						</Button>
					</div>
				{/if}
			</CollapsibleSection>

			{#if busyThreads.length > 0}
				<CollapsibleSection title="Sorter backend threads" storageKey="monitoring.threads">
					<p class="px-(--pad-panel) pb-3 text-sm text-ink-muted">
						The backend's {showAllThreads ? threadCount : Math.min(THREAD_ROWS, threadCount)}
						{showAllThreads ? 'threads, busiest first' : 'busiest threads'}, by the names the
						backend gives them, so a busy one points at the part of the Sorter doing the work.
					</p>
					<div class="overflow-x-auto border-t border-line">
						<table class="data-table">
							<thead>
								<tr>
									<th>Thread</th>
									<th class="num">CPU</th>
									<th>Core</th>
									<th>State</th>
								</tr>
							</thead>
							<tbody>
								{#each busyThreads as t (t.tid)}
									<tr>
										<td class="max-w-80 truncate">{t.name}</td>
										<td class="num {procTone(t.cpu_percent)}">
											{t.cpu_percent == null ? '–' : `${fmtPct(t.cpu_percent)} %`}
										</td>
										<td>{@render coreCell(t.core)}</td>
										<td>{STATES[t.state] ?? t.state}</td>
									</tr>
								{/each}
							</tbody>
						</table>
					</div>
					{#if threadCount > THREAD_ROWS}
						<div class="border-t border-line px-2 py-1.5">
							<Button size="sm" variant="ghost" onclick={() => (showAllThreads = !showAllThreads)}>
								{showAllThreads ? `Show the top ${THREAD_ROWS}` : `Show all ${threadCount}`}
							</Button>
						</div>
					{/if}
				</CollapsibleSection>
			{/if}
		{/if}

		<CollapsibleSection title="System" storageKey="monitoring.system">
			<div class="divide-y divide-line border-t border-line text-sm">
				{#if latest.memory.swap_total_bytes}
					{@render row(
						'Swap used',
						`${fmtBytes(latest.memory.swap_used_bytes)} of ${fmtBytes(latest.memory.swap_total_bytes)}`
					)}
				{/if}
				{@render row('Sorter backend CPU', `${fmtPct(latest.process.cpu_percent)} % of a core`)}
				{@render row('Sorter backend memory', fmtBytes(latest.process.rss_bytes))}
				{#if latest.process.threads != null}
					{@render row('Sorter backend threads', String(latest.process.threads))}
				{/if}
				{@render row('Up for', fmtDuration(latest.uptime_s))}
			</div>
		</CollapsibleSection>
	{:else if !error}
		<p class="text-sm text-ink-muted">Reading the computer…</p>
	{/if}
</div>

<!-- A core, marked with its line's color in the core charts. -->
{#snippet coreCell(core: number | null)}
	{#if core == null}
		–
	{:else}
		<span class="inline-flex items-center gap-1.5 whitespace-nowrap">
			{#if coreColors.has(core)}
				<span
					class="inline-block size-2 shrink-0 rounded-full"
					style="background: {coreColors.get(core)}"
					aria-hidden="true"
				></span>
			{/if}
			Core {core}
		</span>
	{/if}
{/snippet}

<!-- A row of tiles of one kind, under its name and icon: load or temperature. -->
{#snippet tileRow(kind: 'load' | 'temp', tiles: Tile[])}
	{@const Icon = kind === 'load' ? Gauge : Thermometer}
	<div>
		<div class="mb-1.5 flex items-center gap-1.5 text-xs font-medium text-ink-muted">
			<Icon size={14} />
			{kind === 'load' ? 'Load' : 'Temperature'}
		</div>
		<div class="grid grid-cols-2 gap-2 sm:grid-cols-4 xl:grid-cols-6">
			{#each tiles as tl (tl.name)}
				{@render tile(tl.name, tl.value, tl.t, tl.word, tl.sub, tl.subWarn, Icon)}
			{/each}
		</div>
	</div>
{/snippet}

<!-- A unit's reading now, tinted by how it is doing, with the word for it. -->
{#snippet tile(
	name: string,
	value: string,
	t: Tone | undefined,
	word: string,
	sub?: string,
	subWarn?: boolean,
	Icon?: typeof Gauge
)}
	<div class="min-w-0 rounded-control px-3 py-2.5 {t ? TONE_SOFT[t] : 'bg-well'}">
		<div class="flex items-center justify-between gap-2">
			<span class="flex min-w-0 items-center gap-1.5 text-sm text-ink-muted">
				{#if Icon}<Icon size={14} class="shrink-0" />{/if}
				<span class="truncate">{name}</span>
			</span>
			{#if t}<span class="shrink-0 text-xs font-medium {TONE_INK[t]}">{word}</span>{/if}
		</div>
		<div class="num mt-1 text-xl leading-none font-medium text-ink">{value}</div>
		{#if sub}<div class="mt-1 text-xs {subWarn ? 'text-warning-ink' : 'text-ink-muted'}">
				{sub}
			</div>{/if}
	</div>
{/snippet}

{#snippet row(label: string, value: string, t?: Tone)}
	<div class="flex items-baseline justify-between gap-4 px-(--pad-panel) py-(--pad-row)">
		<span class="text-ink-muted">{label}</span>
		<span class="num font-medium {t ? TONE_INK[t] : 'text-ink'}">{value}</span>
	</div>
{/snippet}
