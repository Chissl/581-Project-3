<!--
  WeekStrip.svelte
  Description: Seven day columns with chore and event tiles. Used on the dashboard
               and the calendar. Turns into a day-by-day agenda on phones.
  Inputs: days [{ iso, dow, day }], today (iso), items [{ key, date, type: 'chore'|'event',
          title, kind, meta, person: { id, name } | null, done }], onselect(item), emptyText
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { Moon, UserRound, PartyPopper, Sparkles, Check } from '@lucide/svelte';
	import Avatar from './Avatar.svelte';

	let { days, today, items = [], onselect, emptyText = 'Nothing planned' } = $props();

	const eventIcon = { quiet: Moon, guest: UserRound, party: PartyPopper, other: Sparkles };

	// chores first, then events in time order
	const itemsOn = (iso) =>
		items
			.filter((i) => i.date === iso)
			.sort((a, b) => (a.type === b.type ? (a.sort ?? '').localeCompare(b.sort ?? '') : a.type === 'chore' ? -1 : 1));
</script>

<ol class="days">
	{#each days as d (d.iso)}
		{@const list = itemsOn(d.iso)}
		<li class="day" class:today={d.iso === today} class:empty={!list.length}>
			<div class="day-tile">
				<span class="dow">{d.dow}</span>
				<span class="dnum num">{d.day}</span>
			</div>
			<div class="items">
				{#each list as item (item.key)}
					{#if item.type === 'chore'}
						<button class="tile chore" class:done={item.done} onclick={() => onselect?.(item)}>
							<span class="tile-title">
								{#if item.done}<Check size={14} strokeWidth={3} aria-label="Done" />{/if}
								{item.title}
							</span>
							{#if item.person}
								<span class="tile-meta">
									<Avatar name={item.person.name} id={item.person.id} size={20} />
									{item.meta}
								</span>
							{/if}
						</button>
					{:else}
						{@const Icon = eventIcon[item.kind] ?? Sparkles}
						<button class="tile event {item.kind}" onclick={() => onselect?.(item)}>
							<span class="tile-title"><Icon size={14} aria-hidden="true" />{item.title}</span>
							<span class="tile-meta num">{item.meta}</span>
						</button>
					{/if}
				{:else}
					<p class="nothing">{emptyText}</p>
				{/each}
			</div>
		</li>
	{/each}
</ol>

<style>
	.days {
		list-style: none;
		margin: 0;
		padding: 0;
		display: grid;
		grid-template-columns: repeat(7, minmax(0, 1fr));
		gap: var(--sp-2);
	}
	.day {
		display: grid;
		grid-template-rows: auto 1fr;
		gap: var(--sp-2);
		min-height: 240px;
	}
	.day-tile {
		display: flex;
		align-items: baseline;
		gap: 6px;
		padding: var(--sp-3) var(--sp-4);
		border-radius: var(--r-md);
		background: var(--surface-sunk);
	}
	.dow {
		font-size: var(--text-sm);
		color: var(--ink-muted);
	}
	.dnum {
		font-family: var(--font-display);
		font-size: var(--text-2xl);
		font-weight: 600;
		letter-spacing: -0.03em;
		line-height: 1;
	}
	.today .day-tile {
		background: var(--lime);
		color: var(--on-accent);
	}
	.today .dow {
		color: var(--on-accent);
	}
	.items {
		display: flex;
		flex-direction: column;
		gap: var(--sp-2);
		padding: var(--sp-2);
		border-radius: var(--r-md);
		background: var(--surface);
		box-shadow: var(--shadow-raised);
	}
	.today .items {
		box-shadow: 0 0 0 1px var(--lime);
	}

	/* tinted fill + a solid edge in the same hue */
	.tile {
		display: grid;
		gap: 6px;
		width: 100%;
		padding: var(--sp-3);
		border: none;
		border-left: 3px solid var(--edge);
		border-radius: var(--r-sm);
		text-align: left;
		cursor: pointer;
		transition: transform 120ms var(--ease);
	}
	.tile:hover {
		filter: brightness(1.15);
	}
	.tile:active {
		transform: scale(0.98);
	}
	.tile-title {
		display: flex;
		align-items: flex-start;
		gap: 6px;
		font-size: var(--text-sm);
		font-weight: 600;
		line-height: 1.3;
	}
	.tile-title :global(svg) {
		flex: none;
		margin-top: 2px;
	}
	.tile-meta {
		display: flex;
		align-items: center;
		gap: 6px;
		font-size: var(--text-xs);
	}
	.chore {
		--edge: var(--sky);
		background: var(--sky-tint);
		color: var(--sky-ink);
	}
	.chore.done {
		opacity: 0.5;
	}
	.chore.done .tile-title {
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
	.nothing {
		margin: auto;
		font-size: var(--text-xs);
		color: var(--ink-faint);
	}

	@media (max-width: 1100px) {
		.days {
			grid-template-columns: repeat(4, minmax(0, 1fr));
		}
		.day {
			min-height: 170px;
		}
	}

	/* phones: an agenda — day tile on the left, items on the right */
	@media (max-width: 760px) {
		.days {
			grid-template-columns: 1fr;
		}
		.day {
			grid-template-rows: none;
			grid-template-columns: 64px 1fr;
			min-height: 0;
		}
		.day-tile {
			flex-direction: column;
			align-items: center;
			justify-content: center;
			gap: 2px;
			padding: var(--sp-2);
		}
		.dnum {
			font-size: var(--text-xl);
		}
		.day.empty .items {
			background: transparent;
			box-shadow: none;
			justify-content: center;
		}
		.nothing {
			margin: 0;
		}
	}
</style>
