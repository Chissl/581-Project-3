<!--
  MonthGrid.svelte
  Description: Five-week calendar grid (35 days from a Monday). Each day shows up
               to three items with "+N more"; tap a day number to add an event on
               that day. On phones it becomes a list of only the days with plans.
  Inputs: start (Monday iso), today (iso), items [{ key, date, type, kind, title,
          meta, done, sort }], onselect(item), onadd(iso)
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { Check, Moon, UserRound, PartyPopper, Sparkles } from '@lucide/svelte';
	import { addDays, longDate } from '#lib/format.js';

	let { start, today, items = [], onselect, onadd } = $props();

	const MAX = 3;
	const icon = { quiet: Moon, guest: UserRound, party: PartyPopper, other: Sparkles };
	const weekdays = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];

	let expanded = $state(new Set());

	let days = $derived(
		Array.from({ length: 35 }, (_, i) => {
			const iso = addDays(start, i);
			const d = new Date(`${iso}T12:00`);
			// label the month on the 1st and on the very first cell so you're never lost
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

{#snippet chip(item, showOwner = false)}
	{@const Icon = icon[item.kind] ?? Sparkles}
	<button class="chip {item.type} {item.kind ?? ''}" class:done={item.done} onclick={() => onselect?.(item)}>
		{#if item.type === 'chore'}
			{#if item.done}<Check size={12} strokeWidth={3} aria-label="Done" />{/if}
		{:else}
			<Icon size={12} aria-hidden="true" />
		{/if}
		<span class="chip-title">{item.title}</span>
		{#if item.short}<span class="chip-meta num">{item.short}</span>
		{:else if showOwner && item.meta}<span class="chip-meta">{item.meta}</span>{/if}
	</button>
{/snippet}

<div class="grid" role="group" aria-label="Next five weeks">
	{#each weekdays as w}
		<div class="head" aria-hidden="true">{w}</div>
	{/each}
	{#each days as d (d.iso)}
		{@const list = byDay.get(d.iso) ?? []}
		{@const open = expanded.has(d.iso)}
		<div class="cell" class:today={d.iso === today} class:past={d.past}>
			<button class="num-btn" onclick={() => onadd?.(d.iso)} aria-label="Add event on {longDate(d.iso)}">
				{#if d.month}<span class="month">{d.month}</span>{/if}
				<span class="dnum">{d.day}</span>
			</button>
			<div class="chips">
				{#each open ? list : list.slice(0, MAX) as item (item.key)}
					{@render chip(item)}
				{/each}
				{#if !open && list.length > MAX}
					<button class="more" onclick={() => expand(d.iso)}>+{list.length - MAX} more</button>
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
			<h3 class="a-date">
				{d.iso === today ? 'Today' : longDate(d.iso)}
			</h3>
			<div class="a-items">
				{#each byDay.get(d.iso) as item (item.key)}
					{@render chip(item, true)}
				{/each}
			</div>
		</section>
	{/each}
</div>

<style>
	.grid {
		display: grid;
		grid-template-columns: repeat(7, minmax(0, 1fr));
		border-radius: var(--r-md);
		overflow: hidden;
		background: var(--line);
		box-shadow: var(--shadow-raised);
		gap: 1px; /* the gap shows the background, drawing hairline cell borders */
	}
	.head {
		padding: var(--sp-2) var(--sp-3);
		background: var(--surface-sunk);
		font-size: var(--text-xs);
		font-weight: 600;
		color: var(--ink-muted);
	}
	.cell {
		min-height: 118px;
		min-width: 0;
		display: flex;
		flex-direction: column;
		gap: 4px;
		padding: 6px;
		background: var(--surface);
	}
	.cell.past {
		background: var(--canvas);
	}
	.cell.past .dnum {
		color: var(--ink-faint);
	}
	.num-btn {
		align-self: flex-start;
		display: inline-flex;
		align-items: baseline;
		gap: 4px;
		padding: 2px 6px;
		border: none;
		border-radius: var(--r-sm);
		background: none;
		cursor: pointer;
	}
	.num-btn:hover {
		background: var(--surface-sunk);
	}
	.dnum {
		font-family: var(--font-display);
		font-weight: 600;
		font-size: var(--text-md);
	}
	.month {
		font-size: var(--text-xs);
		font-weight: 600;
		color: var(--lavender-ink);
	}
	.cell.today .num-btn {
		background: var(--lime);
		color: var(--on-accent);
	}
	.cell.today .month {
		color: var(--on-accent);
	}
	.cell.today {
		box-shadow: inset 0 0 0 1px var(--lime);
	}

	.chips {
		display: grid;
		gap: 3px;
		min-width: 0;
	}
	.chip {
		display: flex;
		align-items: center;
		gap: 4px;
		width: 100%;
		min-width: 0;
		padding: 3px 6px;
		border: none;
		border-left: 2px solid var(--edge);
		border-radius: 4px;
		font-size: 12px;
		font-weight: 600;
		line-height: 1.35;
		text-align: left;
		cursor: pointer;
	}
	.chip:hover {
		filter: brightness(1.2);
	}
	.chip :global(svg) {
		flex: none;
	}
	.chip-title {
		flex: 1;
		min-width: 0;
		overflow: hidden;
		text-overflow: ellipsis;
		white-space: nowrap;
	}
	.chip-meta {
		flex: none;
		font-weight: 500;
		opacity: 0.8;
	}
	.chore {
		--edge: var(--sky);
		background: var(--sky-tint);
		color: var(--sky-ink);
	}
	.chore.done {
		opacity: 0.5;
	}
	.chore.done .chip-title {
		text-decoration: line-through;
	}
	.event {
		--edge: var(--lavender);
		background: var(--lavender-tint);
		color: var(--lavender-ink);
	}
	.event.party {
		background: var(--lavender);
		color: var(--on-accent);
	}
	.event.quiet {
		--edge: var(--peach);
		background: var(--peach-tint);
		color: var(--peach-ink);
	}
	.event.other {
		--edge: var(--line-strong);
		background: var(--surface-sunk);
		color: var(--ink);
	}
	.more {
		padding: 2px 6px;
		border: none;
		background: none;
		color: var(--ink-muted);
		font-size: 12px;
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
			gap: 6px;
		}
		.a-items .chip {
			padding: var(--sp-3);
			font-size: var(--text-sm);
			border-left-width: 3px;
			border-radius: var(--r-sm);
		}
		.nothing {
			padding: var(--sp-5);
			border: 1.5px dashed var(--line);
			border-radius: var(--r-md);
			color: var(--ink-muted);
		}
	}
</style>
