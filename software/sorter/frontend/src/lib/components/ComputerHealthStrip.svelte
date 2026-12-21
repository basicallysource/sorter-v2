<!--
	The dashboard's one line about the computer the machine runs on: CPU,
	the hottest sensor and memory, each coloured when it runs high, with a
	link to Settings -> Monitoring for the rest.
-->
<script lang="ts">
	import Activity from '@lucide/svelte/icons/activity';
	import Button from '$lib/components/ui/Button.svelte';

	let { baseUrl }: { baseUrl: string } = $props();

	type Reading = { label: string; value: string; tone: 'success' | 'warning' | 'danger' | null };

	let readings = $state<Reading[] | null>(null);

	function tone(v: number | null | undefined, good: number, warn: number): Reading['tone'] {
		if (v == null) return null;
		return v <= good ? 'success' : v <= warn ? 'warning' : 'danger';
	}
	function pct(v: number | null | undefined): string {
		return v == null ? '–' : `${Math.round(v)} %`;
	}

	async function load() {
		try {
			const res = await fetch(`${baseUrl}/api/system/health`);
			if (!res.ok) throw new Error(`HTTP ${res.status}`);
			const latest = (await res.json()).latest;
			const temps: { celsius: number }[] = latest.temperatures ?? [];
			const hottest = temps.length ? Math.max(...temps.map((t) => t.celsius)) : null;
			readings = [
				{ label: 'CPU', value: pct(latest.cpu?.percent), tone: tone(latest.cpu?.percent, 70, 90) },
				...(hottest != null
					? [{ label: 'Hottest', value: `${Math.round(hottest)} °C`, tone: tone(hottest, 65, 80) }]
					: []),
				{
					label: 'Memory',
					value: pct(latest.memory?.used_percent),
					tone: tone(latest.memory?.used_percent, 75, 90)
				}
			];
		} catch {
			readings = null; // an older backend has no readings: the link alone still helps
		}
	}

	$effect(() => {
		void baseUrl;
		void load();
		const id = setInterval(() => void load(), 5000);
		return () => clearInterval(id);
	});

	const INK = {
		success: 'text-success-ink',
		warning: 'text-warning-ink',
		danger: 'text-danger-ink'
	};
</script>

<section
	class="flex shrink-0 flex-wrap items-center justify-between gap-x-4 gap-y-2 rounded-panel bg-surface px-(--pad-panel) py-3"
>
	<div class="flex min-w-0 flex-wrap items-baseline gap-x-4 gap-y-1 text-sm">
		<span class="font-semibold text-ink">Computer</span>
		{#if readings}
			{#each readings as r (r.label)}
				<span class="text-ink-muted">
					{r.label}
					<span class="num font-medium {r.tone ? INK[r.tone] : 'text-ink'}">{r.value}</span>
				</span>
			{/each}
		{/if}
	</div>
	<Button href="/settings/monitoring" variant="ghost" size="sm" icon={Activity}>Monitoring</Button>
</section>
