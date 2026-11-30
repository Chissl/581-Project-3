<!--
  calendar/+page.svelte
  Description: House calendar. A week view you can page through (events plus
               chores if you want them), and a list of what's coming up.
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { onMount } from 'svelte';
	import { Plus, ChevronLeft, ChevronRight, CalendarDays, Moon, UserRound, PartyPopper, Sparkles } from '@lucide/svelte';
	import Button from '#lib/components/Button.svelte';
	import Modal from '#lib/components/Modal.svelte';
	import Notice from '#lib/components/Notice.svelte';
	import Toast from '#lib/components/Toast.svelte';
	import MonthGrid from '#lib/components/MonthGrid.svelte';
	import EventForm from '#lib/components/EventForm.svelte';
	import ChoreForm from '#lib/components/ChoreForm.svelte';
	import { api } from '#lib/api.js';
	import { session } from '#lib/session.svelte.js';
	import { todayISO, addDays, weekStart, timeLabel, shortDate } from '#lib/format.js';

	let events = $state(null);
	let chores = $state([]);
	let loadError = $state('');
	let toast = $state('');
	let showChores = $state(true);
	let start = $state(weekStart(todayISO()));
	let dialog = $state(null); // { kind: 'event' | 'chore', item, date }
	let dialogOpen = $state(false);

	const today = todayISO();
	let members = $derived(session.household?.members ?? []);
	let meId = $derived(session.user?.id);
	const nameOf = (id) => members.find((m) => m.id === id)?.name ?? 'Former roommate';
	const first = (id) => (id === meId ? 'You' : nameOf(id).split(' ')[0]);
	const kindIcon = { quiet: Moon, guest: UserRound, party: PartyPopper, other: Sparkles };
	const kindName = { quiet: 'Quiet hours', guest: 'Guests', party: 'Party', other: 'Other' };

	async function load() {
		try {
			const [e, c] = await Promise.all([api.get('/events'), api.get('/chores')]);
			events = e.events;
			chores = c.chores;
			loadError = '';
		} catch (err) {
			loadError = err.message;
		}
	}
	onMount(load);

	const timeRange = (e) => (e.ends_at ? `${timeLabel(e.starts_at)} to ${timeLabel(e.ends_at)}` : timeLabel(e.starts_at));

	const SPAN = 35; // five weeks, so you always see the next month or so
	let rangeLabel = $derived(`${shortDate(start)} to ${shortDate(addDays(start, SPAN - 1))}`);
	// "21:00" -> "9p", "18:30" -> "6:30p" for the small calendar chips
	const shortTime = (t) => timeLabel(t).replace(' am', 'a').replace(' pm', 'p');

	let gridItems = $derived([
		...(events ?? []).map((e) => ({
			key: `e${e.id}`,
			date: e.starts_at.slice(0, 10),
			type: 'event',
			kind: e.kind,
			title: e.title,
			meta: timeRange(e),
			short: shortTime(e.starts_at),
			sort: e.starts_at,
			raw: e
		})),
		...(showChores ? chores : []).map((c) => ({
			key: `c${c.id}`,
			date: c.due_on,
			type: 'chore',
			title: c.title,
			done: c.done,
			person: { id: c.assignee_id, name: nameOf(c.assignee_id) },
			meta: first(c.assignee_id),
			raw: c
		}))
	]);

	let upcoming = $derived(
		(events ?? []).filter((e) => e.starts_at.slice(0, 10) >= today && e.starts_at.slice(0, 10) <= addDays(today, 30))
	);

	function open(kind, item = null, date = null) {
		dialog = { kind, item, date };
		dialogOpen = true;
	}
	async function saved(message) {
		dialogOpen = false;
		toast = message;
		await load();
	}
</script>

<svelte:head><title>Calendar · Roommate Manager</title></svelte:head>

<header class="top">
	<h1 class="page-title">Calendar</h1>
	<Button icon={Plus} onclick={() => open('event')}>Add event</Button>
</header>

{#if loadError}<Notice>{loadError}</Notice>{/if}

<div class="bar">
	<div class="nav">
		<button class="icon-btn" onclick={() => (start = addDays(start, -SPAN))} aria-label="Previous five weeks">
			<ChevronLeft size={18} />
		</button>
		<button class="icon-btn" onclick={() => (start = addDays(start, SPAN))} aria-label="Next five weeks">
			<ChevronRight size={18} />
		</button>
		<h2 class="range num">{rangeLabel}</h2>
		{#if start !== weekStart(today)}
			<Button variant="ghost" size="sm" onclick={() => (start = weekStart(today))}>Today</Button>
		{/if}
	</div>
	<label class="toggle">
		<input type="checkbox" bind:checked={showChores} />
		Show chores
	</label>
</div>

{#if events === null && !loadError}
	<div class="skeleton" aria-busy="true" aria-label="Loading"></div>
{:else}
	<MonthGrid
		{start}
		{today}
		items={gridItems}
		onselect={(item) => open(item.type, item.raw)}
		onadd={(iso) => open('event', null, iso)}
	/>

	<section class="upcoming" aria-labelledby="up-h">
		<h2 id="up-h" class="sub-h">Coming up</h2>
		{#if !upcoming.length}
			<div class="empty">
				<CalendarDays size={20} aria-hidden="true" />
				<p>Nothing on the calendar for the next month. Add guests, parties or quiet hours so everyone knows.</p>
			</div>
		{:else}
			<ul class="list">
				{#each upcoming as e (e.id)}
					{@const Icon = kindIcon[e.kind]}
					<li>
						<button class="row" onclick={() => open('event', e)}>
							<span class="when">
								<span class="mon">{new Date(e.starts_at).toLocaleDateString('en-US', { month: 'short' })}</span>
								<span class="dd num">{Number(e.starts_at.slice(8, 10))}</span>
							</span>
							<span class="main">
								<span class="title">{e.title}</span>
								<span class="meta num">{timeRange(e)}</span>
							</span>
							<span class="badge {e.kind}"><Icon size={14} aria-hidden="true" />{kindName[e.kind]}</span>
						</button>
					</li>
				{/each}
			</ul>
		{/if}
	</section>
{/if}

<Modal
	bind:open={dialogOpen}
	title={dialog?.kind === 'chore' ? 'Edit chore' : dialog?.item ? 'Edit event' : 'Add an event'}
>
	{#if dialogOpen && dialog?.kind === 'event'}
		<EventForm event={dialog.item} defaultDate={dialog.date ?? (start <= today && today <= addDays(start, SPAN - 1) ? today : start)} onsaved={saved} oncancel={() => (dialogOpen = false)} />
	{:else if dialogOpen && dialog?.kind === 'chore'}
		<ChoreForm {members} {meId} chore={dialog.item} onsaved={saved} oncancel={() => (dialogOpen = false)} />
	{/if}
</Modal>

<Toast bind:message={toast} />

<style>
	.top {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: var(--sp-4);
		margin-bottom: var(--sp-6);
	}
	.top :global(.page-title) {
		margin: 0;
	}
	.skeleton {
		height: 260px;
		border-radius: var(--r-md);
		background: var(--surface);
		box-shadow: var(--shadow-raised);
	}

	.bar {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		justify-content: space-between;
		gap: var(--sp-3);
		margin-bottom: var(--sp-4);
	}
	.nav {
		display: flex;
		align-items: center;
		gap: var(--sp-2);
	}
	.icon-btn {
		display: grid;
		place-items: center;
		width: 36px;
		height: 36px;
		border: 1px solid var(--line-strong);
		border-radius: var(--r-sm);
		background: transparent;
		cursor: pointer;
	}
	.icon-btn:hover {
		background: var(--surface-sunk);
	}
	.icon-btn:active {
		transform: scale(0.95);
	}
	.range {
		font-size: var(--text-lg);
		margin: 0 var(--sp-2);
	}
	.toggle {
		display: flex;
		align-items: center;
		gap: var(--sp-2);
		font-size: var(--text-sm);
		color: var(--ink-muted);
		cursor: pointer;
	}
	.toggle input {
		width: 18px;
		height: 18px;
		accent-color: var(--lime);
		cursor: pointer;
	}

	.upcoming {
		margin-top: var(--sp-10);
		max-width: 760px;
	}
	.sub-h {
		font-size: var(--text-lg);
		margin-bottom: var(--sp-4);
	}
	.empty {
		display: flex;
		gap: var(--sp-3);
		align-items: flex-start;
		padding: var(--sp-5);
		border: 1.5px dashed var(--line);
		border-radius: var(--r-md);
		color: var(--ink-muted);
	}
	.empty :global(svg) {
		flex: none;
		margin-top: 2px;
	}
	.list {
		list-style: none;
		margin: 0;
		padding: 0;
		border-radius: var(--r-md);
		background: var(--surface);
		box-shadow: var(--shadow-raised);
		overflow: hidden;
	}
	.list li + li {
		border-top: 1px solid var(--line);
	}
	.row {
		width: 100%;
		display: grid;
		grid-template-columns: auto 1fr auto;
		align-items: center;
		gap: var(--sp-4);
		padding: var(--sp-3) var(--sp-5);
		border: none;
		background: none;
		text-align: left;
		cursor: pointer;
	}
	.row:hover {
		background: var(--surface-sunk);
	}
	.row:focus-visible {
		box-shadow: inset 0 0 0 2px var(--lime);
	}
	.when {
		display: grid;
		justify-items: center;
		width: 48px;
		padding: 4px 0;
		border-radius: var(--r-sm);
		background: var(--surface-sunk);
		line-height: 1.1;
	}
	.mon {
		font-size: var(--text-xs);
		color: var(--ink-muted);
	}
	.dd {
		font-family: var(--font-display);
		font-size: var(--text-xl);
		font-weight: 600;
	}
	.main {
		display: grid;
		min-width: 0;
	}
	.title {
		font-weight: 600;
		overflow: hidden;
		text-overflow: ellipsis;
		white-space: nowrap;
	}
	.meta {
		font-size: var(--text-xs);
		color: var(--ink-muted);
	}
	.badge {
		display: inline-flex;
		align-items: center;
		gap: 6px;
		padding: 4px 10px;
		border-radius: var(--r-pill);
		font-size: var(--text-xs);
		font-weight: 600;
	}
	.badge.guest {
		background: var(--lavender-tint);
		color: var(--lavender-ink);
	}
	.badge.party {
		background: var(--lavender);
		color: var(--on-accent);
	}
	.badge.quiet {
		background: var(--peach-tint);
		color: var(--peach-ink);
	}
	.badge.other {
		background: var(--surface-sunk);
		color: var(--ink-muted);
	}

	@media (max-width: 760px) {
		.range {
			font-size: var(--text-md);
		}
		.row {
			padding: var(--sp-3) var(--sp-4);
			gap: var(--sp-3);
		}
		.badge {
			display: none;
		}
		.upcoming {
			display: none; /* the day list above already shows these */
		}
	}
</style>
