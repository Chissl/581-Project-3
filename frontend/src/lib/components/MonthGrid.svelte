<!--
  MonthGrid.svelte
  Description: Five-week calendar (35 days from a Monday) drawn as separate day
               tiles. Each day lists up to three plans as compact rows (colored dot,
               title, time) with "+N more"; tap a day number to add an event there.
               On phones it becomes a list of only the days with plans.
  Inputs: start (Monday iso), today (iso), items [{ key, date, type, kind, title,
          meta, short, done, sort }], onselect(item), onadd(iso)
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { Check } from '@lucide/svelte';
	import { addDays, longDate } from '#lib/format.js';

	let { start, today, items = [], onselect, onadd } = $props();

	const MAX = 3;
	const weekdays = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];

	let expanded = $state(new Set());

	let days = $derived(
		Array.from({ length: 35 }, (_, i) => {
			const iso = addDays(start, i);
			const d = new Date(`${iso}T12:00`);
			// label the month on the 1st and on the very first tile so you're never lost
			const showMonth = i === 0 || d.getDate() === 1;
			return {
				iso,
				day: d.getDate(),
				month: showMonth ? d.toLocaleDateString('en-US', { month: 'short' }) : '',
				past: iso < today
			};
		})
	);

	// events first in time order, then chores
	let byDay = $derived.by(() => {
		const map = new Map();
		for (const item of items) {
			if (!map.has(item.date)) map.set(item.date, []);
			map.get(item.date).push(item);
		}
		for (const list of map.values()) {
			list.sort((a, b) =>
				a.type === b.type ? (a.sort ?? a.title).localeCompare(b.sort ?? b.title) : a.type === 'event' ? -1 : 1
			);
		}
		return map;
	});

	let agenda = $derived(days.filter((d) => byDay.get(d.iso)?.length));

	function expand(iso) {
		expanded = new Set([...expanded, iso]);
	}
</script>

{#snippet row(item, showOwner = false)}
	<button class="row {item.type} {item.kind ?? ''}" class:done={item.done} onclick={() => onselect?.(item)}>
		{#if item.type === 'chore' && item.done}
			<Check size={11} strokeWidth={3} class="tick" aria-label="Done" />
		{:else}
			<span class="dot" aria-hidden="true"></span>
		{/if}
		<span class="t">{item.title}</span>
		{#if item.short}<span class="m num">{item.short}</span>
		{:else if showOwner && item.meta}<span class="m">{item.meta}</span>{/if}
	</button>
{/snippet}

<div class="weekdays" aria-hidden="true">
	{#each weekdays as w}<span>{w}</span>{/each}
</div>

<div class="grid" role="group" aria-label="Next five weeks">
	{#each days as d (d.iso)}
		{@const list = byDay.get(d.iso) ?? []}
		{@const open = expanded.has(d.iso)}
		<div class="cell" class:today={d.iso === today} class:past={d.past}>
			<div class="cell-head">
				{#if d.month}<span class="month">{d.month}</span>{/if}
				<button class="num-btn" onclick={() => onadd?.(d.iso)} aria-label="Add event on {longDate(d.iso)}">
					<span class="dnum num">{d.day}</span>
				</button>
			</div>
			<div class="rows">
				{#each open ? list : list.slice(0, MAX) as item (item.key)}
					{@render row(item)}
				{/each}
				{#if !open && list.length > MAX}
					<button class="more" onclick={() => expand(d.iso)}>{list.length - MAX} more</button>
				{/if}
			</div>
		</div>
	{/each}
</div>

<!-- phones: only the days that have something on them -->
<div class="agenda">
	{#if !agenda.length}
		<p class="nothing">Nothing planned in these five weeks.</p>
	{/if}
	{#each agenda as d (d.iso)}
		<section class="a-day" class:today={d.iso === today}>
			<h3 class="a-date">{d.iso === today ? 'Today' : longDate(d.iso)}</h3>
			<div class="a-items">
				{#each byDay.get(d.iso) as item (item.key)}
					{@render row(item, true)}
				{/each}
			</div>
		</section>
	{/each}
</div>

<style>
	.weekdays {
		display: grid;
		grid-template-columns: repeat(7, minmax(0, 1fr));
		gap: 6px;
		margin-bottom: var(--sp-2);
		font-size: var(--text-xs);
		font-weight: 600;
		color: var(--ink-faint);
	}
	.weekdays span {
		padding: 0 var(--sp-3);
	}

	/* separate day tiles with a small gutter between them */
	.grid {
		display: grid;
		grid-template-columns: repeat(7, minmax(0, 1fr));
		gap: 6px;
	}
	.cell {
		min-height: 124px;
		min-width: 0;
		display: flex;
		flex-direction: column;
		gap: 6px;
		padding: var(--sp-2);
		border-radius: 12px;
		background: linear-gradient(180deg, var(--surface-hi), var(--surface));
		box-shadow: var(--edge-hi), 0 0 0 1px var(--line);
	}
	.cell.past {
		background: var(--canvas);
		box-shadow: 0 0 0 1px var(--line);
	}
	.cell.past .dnum {
		color: var(--ink-faint);
	}
	.cell.today {
		background: linear-gradient(180deg, rgb(221 242 71 / 0.08), var(--surface) 70%);
		box-shadow: 0 0 0 1px rgb(221 242 71 / 0.55), 0 8px 24px -12px rgb(221 242 71 / 0.35);
	}

	.cell-head {
		display: flex;
		align-items: center;
		justify-content: flex-end;
		gap: 6px;
		min-height: 26px;
	}
	.month {
		margin-right: auto;
		padding-left: 4px;
		font-size: 11px;
		font-weight: 600;
		color: var(--lavender-ink);
	}
	.num-btn {
		display: grid;
		place-items: center;
		min-width: 26px;
		height: 26px;
		padding: 0 6px;
		border: none;
		border-radius: var(--r-pill);
		background: none;
		cursor: pointer;
	}
	.num-btn:hover {
		background: var(--surface-sunk);
	}
	.dnum {
		font-family: var(--font-display);
		font-weight: 600;
		font-size: var(--text-sm);
	}
	.cell.today .num-btn {
		background: var(--lime);
		color: var(--on-accent);
	}
	.cell.today .month {
		color: var(--lime);
	}

	/* compact plan rows: dot, title, time */
	.rows {
		display: grid;
		gap: 2px;
		min-width: 0;
	}
	.row {
		display: flex;
		align-items: center;
		gap: 6px;
		width: 100%;
		min-width: 0;
		padding: 3px 6px;
		border: none;
		border-radius: 6px;
		background: none;
		color: var(--ink);
		font-size: 12px;
		font-weight: 500;
		line-height: 1.4;
		text-align: left;
		cursor: pointer;
	}
	.row:hover {
		background: var(--surface-sunk);
	}
	.dot {
		flex: none;
		width: 6px;
		height: 6px;
		border-radius: 50%;
		background: var(--c);
	}
	.row :global(.tick) {
		flex: none;
		color: var(--sky);
	}
	.t {
		flex: 1;
		min-width: 0;
		overflow: hidden;
		text-overflow: ellipsis;
		white-space: nowrap;
	}
	.m {
		flex: none;
		font-size: 11px;
		color: var(--ink-faint);
	}
	.chore {
		--c: var(--sky);
	}
	.chore.done .t {
		color: var(--ink-faint);
		text-decoration: line-through;
	}
	.event {
		--c: var(--lavender);
	}
	.event.quiet {
		--c: var(--peach);
	}
	.event.other {
		--c: var(--ink-muted);
	}
	/* parties get a filled row so they stand out on the month */
	.event.party {
		background: rgb(180 160 255 / 0.18);
		color: var(--lavender-ink);
	}
	.event.party:hover {
		background: rgb(180 160 255 / 0.28);
	}
	.event.party .m {
		color: var(--lavender-ink);
	}
	.more {
		padding: 2px 6px;
		border: none;
		background: none;
		color: var(--ink-muted);
		font-size: 11px;
		font-weight: 600;
		text-align: left;
		cursor: pointer;
	}
	.more:hover {
		color: var(--ink);
	}

	.agenda {
		display: none;
	}

	@media (max-width: 760px) {
		.weekdays,
		.grid {
			display: none;
		}
		.agenda {
			display: grid;
			gap: var(--sp-4);
		}
		.a-date {
			font-family: var(--font-body);
			font-size: var(--text-sm);
			font-weight: 600;
			letter-spacing: 0;
			color: var(--ink-muted);
			margin-bottom: var(--sp-2);
		}
		.a-day.today .a-date {
			color: var(--lime);
		}
		.a-items {
			display: grid;
			gap: 4px;
			padding: var(--sp-2);
			border-radius: 12px;
			background: var(--surface);
			box-shadow: var(--edge-hi), 0 0 0 1px var(--line);
		}
		.a-items .row {
			padding: var(--sp-2) var(--sp-3);
			font-size: var(--text-sm);
		}
		.nothing {
			padding: var(--sp-5);
			border: 1.5px dashed var(--line);
			border-radius: var(--r-md);
			color: var(--ink-muted);
		}
	}
</style>
