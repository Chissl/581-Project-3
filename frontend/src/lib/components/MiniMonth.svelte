<!--
  MiniMonth.svelte
  Description: Small month calendar for the calendar sidebar. Shows which days have
               plans (a dot) and today,
               and jumps the main grid to any day you tap.
  Inputs: today (iso), start (first day shown in the main grid), span (days shown),
          marks (Set of iso dates with something on them), onpick(iso)
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-12-03
-->
<script>
	import { untrack } from 'svelte';
	import { ChevronLeft, ChevronRight } from '@lucide/svelte';
	import { addDays, weekStart, longDate } from '#lib/format.js';

	let { today, start, span = 35, marks = new Set(), onpick } = $props();

	// which month the mini calendar is showing, as "YYYY-MM-01"
	let month = $state(untrack(() => today.slice(0, 8) + '01'));

	function shiftMonth(n) {
		const d = new Date(`${month}T12:00`);
		d.setMonth(d.getMonth() + n);
		month = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-01`;
	}

	let title = $derived(
		new Date(`${month}T12:00`).toLocaleDateString('en-US', { month: 'long', year: 'numeric' })
	);
	// six full weeks starting on the Monday before the 1st
	let cells = $derived(
		Array.from({ length: 42 }, (_, i) => {
			const iso = addDays(weekStart(month), i);
			return { iso, day: Number(iso.slice(8)), inMonth: iso.slice(0, 7) === month.slice(0, 7) };
		})
	);
</script>

<div class="mini">
	<div class="head">
		<h2 class="title">{title}</h2>
		<div class="nav">
			<button onclick={() => shiftMonth(-1)} aria-label="Previous month"><ChevronLeft size={16} /></button>
			<button onclick={() => shiftMonth(1)} aria-label="Next month"><ChevronRight size={16} /></button>
		</div>
	</div>

	<div class="grid">
		{#each ['M', 'T', 'W', 'T', 'F', 'S', 'S'] as w, i (i)}
			<span class="wd" aria-hidden="true">{w}</span>
		{/each}
		{#each cells as c (c.iso)}
			<button
				class="day"
				class:out={!c.inMonth}
				class:today={c.iso === today}
				onclick={() => onpick?.(c.iso)}
				aria-label="Show {longDate(c.iso)}"
			>
				<span class="n num">{c.day}</span>
				{#if marks.has(c.iso)}<span class="dot" aria-hidden="true"></span>{/if}
			</button>
		{/each}
	</div>
</div>

<style>
	.head {
		display: flex;
		align-items: center;
		justify-content: space-between;
		margin-bottom: var(--sp-3);
	}
	.title {
		font-size: var(--text-md);
		font-weight: 600;
	}
	.nav {
		display: flex;
		gap: 4px;
	}
	.nav button {
		display: grid;
		place-items: center;
		width: 28px;
		height: 28px;
		border: none;
		border-radius: var(--r-sm);
		background: none;
		color: var(--ink-muted);
		cursor: pointer;
	}
	.nav button:hover {
		background: var(--surface-sunk);
		color: var(--ink);
	}
	.grid {
		display: grid;
		grid-template-columns: repeat(7, 1fr);
		row-gap: 2px;
	}
	.wd {
		padding-bottom: var(--sp-1);
		font-size: 11px;
		color: var(--ink-faint);
		text-align: center;
	}
	.day {
		position: relative;
		display: grid;
		place-items: center;
		height: 34px;
		border: none;
		background: none;
		color: var(--ink);
		font-size: var(--text-sm);
		cursor: pointer;
	}
	.n {
		display: grid;
		place-items: center;
		width: 28px;
		height: 28px;
		border-radius: 50%;
	}
	.day:hover .n {
		background: var(--surface-sunk);
	}
	.day.out {
		color: var(--ink-faint);
	}
	.day.today .n {
		background: var(--lime);
		color: var(--on-accent);
		font-weight: 700;
	}
	.dot {
		position: absolute;
		bottom: 2px;
		width: 4px;
		height: 4px;
		border-radius: 50%;
		background: var(--lavender);
	}
</style>
