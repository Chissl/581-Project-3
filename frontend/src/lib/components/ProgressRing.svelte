<!--
  ProgressRing.svelte
  Description: Small ring showing how much of something is done (e.g. this week's
               chores). The fraction is also written out for screen readers.
  Inputs: done, total, size (px), label (accessible description)
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-12-03
-->
<script>
	let { done = 0, total = 0, size = 64, label = '' } = $props();

	const stroke = 6;
	let r = $derived((size - stroke) / 2);
	let circ = $derived(2 * Math.PI * r);
	let pct = $derived(total ? done / total : 0);
</script>

<svg width={size} height={size} viewBox="0 0 {size} {size}" role="img" aria-label={label || `${done} of ${total} done`}>
	<circle class="track" cx={size / 2} cy={size / 2} {r} stroke-width={stroke} />
	<!-- start at 12 o'clock; round caps only when there's a visible arc -->
	<circle
		class="value"
		cx={size / 2}
		cy={size / 2}
		{r}
		stroke-width={stroke}
		stroke-dasharray={circ}
		stroke-dashoffset={circ * (1 - pct)}
		stroke-linecap={pct > 0 ? 'round' : 'butt'}
		transform="rotate(-90 {size / 2} {size / 2})"
	/>
	<text x="50%" y="50%" dominant-baseline="central" text-anchor="middle" class="pct num">
		{Math.round(pct * 100)}%
	</text>
</svg>

<style>
	circle {
		fill: none;
	}
	.track {
		stroke: var(--surface-sunk);
	}
	.value {
		stroke: var(--sky);
	}
	.pct {
		fill: var(--ink);
		font-family: var(--font-display);
		font-size: 14px;
		font-weight: 600;
	}
</style>
