<!--
  SpendChart.svelte
  Description: Bar chart of total house spending per week. One series, so no legend;
               the card title names it. Hover or focus a week to see its exact total.
               A hidden table carries the same numbers for screen readers.
  Inputs: weeks [{ start: 'YYYY-MM-DD', label: 'Nov 23', cents }], currentStart (iso)
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-12-03
-->
<script>
	import { money, addDays, shortDate } from '#lib/format.js';

	let { weeks = [], currentStart } = $props();
	let active = $state(null);

	// round the top of the scale up to a tidy dollar step so gridlines land on clean numbers
	function niceMax(cents) {
		const dollars = Math.max(cents / 100, 1);
		const pow = 10 ** Math.floor(Math.log10(dollars));
		const step = [1, 2, 2.5, 5, 10].map((m) => m * pow).find((s) => s >= dollars) ?? 10 * pow;
		return step * 100;
	}
	let max = $derived(niceMax(Math.max(...weeks.map((w) => w.cents), 0)));
	// $1250 -> "$1.25k", $800 -> "$800"
	const compact = (cents) => (cents >= 100000 ? `$${+(cents / 100000).toFixed(2)}k` : `$${Math.round(cents / 100)}`);
	const range = (w) => `${shortDate(w.start)} to ${shortDate(addDays(w.start, 6))}`;
</script>

<div class="chart">
	<div class="plot" aria-hidden="true">
		{#each [1, 0.5, 0] as f}
			<div class="grid" class:base={f === 0} style:bottom="{f * 100}%">
				<span class="tick num">{compact(max * f)}</span>
			</div>
		{/each}

		<div class="bars">
			{#each weeks as w, i (w.start)}
				<!-- hover-only detail; the hidden table below gives the same numbers to screen readers -->
				<!-- svelte-ignore a11y_no_static_element_interactions -->
				<div
					class="col"
					class:current={w.start === currentStart}
					class:dim={active !== null && active !== i}
					onpointerenter={() => (active = i)}
					onpointerleave={() => (active = null)}
				>
					<div class="bar" style:height="{max ? (w.cents / max) * 100 : 0}%"></div>
					{#if active === i}
						<div class="tip" style:bottom="min(calc({max ? (w.cents / max) * 100 : 0}% + 10px), calc(100% - 52px))">
							<span class="tip-range">{range(w)}</span>
							<strong class="num">{money(w.cents)}</strong>
						</div>
					{/if}
				</div>
			{/each}
		</div>
	</div>

	<div class="xlabels" aria-hidden="true">
		{#each weeks as w (w.start)}
			<span class:current={w.start === currentStart}>{w.start === currentStart ? 'This week' : w.label}</span>
		{/each}
	</div>

	<table class="sr-only">
		<caption>House spending per week</caption>
		<thead><tr><th>Week</th><th>Spent</th></tr></thead>
		<tbody>
			{#each weeks as w (w.start)}
				<tr><td>{range(w)}</td><td>{money(w.cents)}</td></tr>
			{/each}
		</tbody>
	</table>
</div>

<style>
	.chart {
		display: grid;
		gap: var(--sp-2);
	}
	.plot {
		position: relative;
		height: 168px;
		margin-left: 44px; /* room for the tick labels */
	}
	/* recessive gridlines: hairline, low contrast */
	.grid {
		position: absolute;
		left: 0;
		right: 0;
		height: 0;
		border-top: 1px dashed var(--line);
	}
	.grid.base {
		border-top-style: solid;
	}
	.tick {
		position: absolute;
		right: calc(100% + 10px);
		top: -8px;
		font-size: 11px;
		color: var(--ink-faint);
		white-space: nowrap;
	}
	.bars {
		position: absolute;
		inset: 0;
		display: grid;
		grid-auto-flow: column;
		grid-auto-columns: 1fr;
		gap: var(--sp-3);
	}
	/* the whole column is the hover target, not just the bar */
	.col {
		position: relative;
		display: flex;
		align-items: flex-end;
		justify-content: center;
		cursor: default;
	}
	.bar {
		width: min(100%, 44px);
		min-height: 2px;
		border-radius: 4px 4px 0 0;
		background: rgb(221 242 71 / 0.55);
		transition: opacity 160ms var(--ease);
	}
	.current .bar {
		background: var(--lime);
	}
	.dim .bar {
		opacity: 0.35;
	}
	.tip {
		position: absolute;
		left: 50%;
		transform: translateX(-50%);
		z-index: 2;
		display: grid;
		justify-items: center;
		gap: 1px;
		padding: 6px 10px;
		border-radius: var(--r-sm);
		background: var(--surface-sunk);
		box-shadow: var(--shadow-overlay);
		white-space: nowrap;
		pointer-events: none;
	}
	.tip-range {
		font-size: 11px;
		color: var(--ink-muted);
	}
	.tip strong {
		font-family: var(--font-display);
		font-size: var(--text-md);
	}
	.xlabels {
		display: grid;
		grid-auto-flow: column;
		grid-auto-columns: 1fr;
		gap: var(--sp-3);
		margin-left: 44px;
		font-size: 11px;
		white-space: nowrap;
		color: var(--ink-faint);
		text-align: center;
	}
	.xlabels .current {
		color: var(--ink);
		font-weight: 600;
	}
	@media (max-width: 480px) {
		.bars,
		.xlabels {
			gap: var(--sp-1);
		}
		.xlabels {
			font-size: 10px;
		}
	}
</style>
