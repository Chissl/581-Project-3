<!--
  calendar/+page.svelte
  Description: House calendar. Five weeks of day tiles (events, plus chores if you
               want them) with a sidebar: a mini month to jump around, this week's
               chore progress, and what's coming up.
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { onMount } from 'svelte';
	import { Plus, ChevronLeft, ChevronRight, CalendarDays } from '@lucide/svelte';
	import Button from '#lib/components/Button.svelte';
	import Modal from '#lib/components/Modal.svelte';
	import Notice from '#lib/components/Notice.svelte';
	import Toast from '#lib/components/Toast.svelte';
	import MonthGrid from '#lib/components/MonthGrid.svelte';
	import MiniMonth from '#lib/components/MiniMonth.svelte';
	import ProgressRing from '#lib/components/ProgressRing.svelte';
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
	const thisWeek = weekStart(today);
	const SPAN = 35; // five weeks, so you always see the next month or so

	let members = $derived(session.household?.members ?? []);
	let meId = $derived(session.user?.id);
	const nameOf = (id) => members.find((m) => m.id === id)?.name ?? 'Former roommate';
	const first = (id) => (id === meId ? 'You' : nameOf(id).split(' ')[0]);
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
	// "21:00" -> "9p", "18:30" -> "6:30p" for the compact rows
	const shortTime = (t) => timeLabel(t).replace(' am', 'a').replace(' pm', 'p');

	let rangeLabel = $derived(`${shortDate(start)} to ${shortDate(addDays(start, SPAN - 1))}`);
	let atToday = $derived(start === thisWeek);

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
			meta: first(c.assignee_id),
			raw: c
		}))
	]);

	// days that have anything on them, for the dots in the mini month
	let marks = $derived(new Set(gridItems.map((i) => i.date)));

	let weekChores = $derived(chores.filter((c) => c.due_on >= thisWeek && c.due_on <= addDays(thisWeek, 6)));
	let weekDone = $derived(weekChores.filter((c) => c.done).length);
	let weekEvents = $derived(
		(events ?? []).filter((e) => e.starts_at.slice(0, 10) >= thisWeek && e.starts_at.slice(0, 10) <= addDays(thisWeek, 6))
			.length
	);
	let upcoming = $derived(
		(events ?? [])
			.filter((e) => e.starts_at.slice(0, 10) >= today && e.starts_at.slice(0, 10) <= addDays(today, 30))
			.slice(0, 5)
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
	<div>
		<h1 class="page-title">Calendar</h1>
		<p class="range num">{rangeLabel}</p>
	</div>
	<Button icon={Plus} onclick={() => open('event')}>Add event</Button>
</header>

{#if loadError}<Notice>{loadError}</Notice>{/if}

<div class="layout">
	<div class="main">
		<div class="bar">
			<div class="seg" role="group" aria-label="Move through the calendar">
				<button onclick={() => (start = addDays(start, -SPAN))} aria-label="Previous five weeks">
					<ChevronLeft size={16} />
				</button>
				<button class="today-btn" class:on={atToday} onclick={() => (start = thisWeek)}>Today</button>
				<button onclick={() => (start = addDays(start, SPAN))} aria-label="Next five weeks">
					<ChevronRight size={16} />
				</button>
			</div>

			<div class="bar-right">
				<div class="legend" aria-hidden="true">
					<span class="k guest">Guests</span>
					<span class="k party">Party</span>
					<span class="k quiet">Quiet hours</span>
					{#if showChores}<span class="k chore">Chores</span>{/if}
				</div>
				<label class="switch">
					<input type="checkbox" role="switch" bind:checked={showChores} />
					<span class="track" aria-hidden="true"><span class="knob"></span></span>
					Show chores
				</label>
			</div>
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
		{/if}
	</div>

	<aside class="side" aria-label="Calendar overview">
		<section class="panel">
			<MiniMonth {today} {start} span={SPAN} {marks} onpick={(iso) => (start = weekStart(iso))} />
		</section>

		<section class="panel week">
			<ProgressRing
				done={weekDone}
				total={weekChores.length}
				size={84}
				label="{weekDone} of {weekChores.length} chores done this week"
			/>
			<div class="week-text">
				<h2>This week</h2>
				<p><strong class="num">{weekDone} of {weekChores.length}</strong> chores done</p>
				<p><strong class="num">{weekEvents}</strong> {weekEvents === 1 ? 'event' : 'events'} on the calendar</p>
			</div>
		</section>

		<section class="panel">
			<h2 class="panel-h">Coming up</h2>
			{#if upcoming.length}
				<ul class="upcoming">
					{#each upcoming as e (e.id)}
						<li>
							<button class="up-row" onclick={() => open('event', e)}>
								<span class="ring {e.kind}" aria-hidden="true"></span>
								<span class="up-main">
									<span class="up-title">{e.title}</span>
									<span class="up-meta num">{shortDate(e.starts_at)}, {timeLabel(e.starts_at)}</span>
								</span>
								<span class="sr-only">{kindName[e.kind]}</span>
							</button>
						</li>
					{/each}
				</ul>
			{:else}
				<p class="empty"><CalendarDays size={16} aria-hidden="true" /> Nothing in the next month yet.</p>
			{/if}
			<button class="add-link" onclick={() => open('event')}><Plus size={14} aria-hidden="true" /> Add an event</button>
		</section>
	</aside>
</div>

<Modal
	bind:open={dialogOpen}
	title={dialog?.kind === 'chore' ? 'Edit chore' : dialog?.item ? 'Edit event' : 'Add an event'}
>
	{#if dialogOpen && dialog?.kind === 'event'}
		<EventForm
			event={dialog.item}
			defaultDate={dialog.date ?? (start <= today && today <= addDays(start, SPAN - 1) ? today : start)}
			onsaved={saved}
			oncancel={() => (dialogOpen = false)}
		/>
	{:else if dialogOpen && dialog?.kind === 'chore'}
		<ChoreForm {members} {meId} chore={dialog.item} onsaved={saved} oncancel={() => (dialogOpen = false)} />
	{/if}
</Modal>

<Toast bind:message={toast} />

<style>
	.top {
		display: flex;
		align-items: flex-end;
		justify-content: space-between;
		gap: var(--sp-4);
		margin-bottom: var(--sp-6);
	}
	.top :global(.page-title) {
		margin: 0;
	}
	.range {
		margin-top: var(--sp-1);
		color: var(--ink-muted);
	}
	.skeleton {
		height: 520px;
		border-radius: var(--r-lg);
		background: var(--surface);
		box-shadow: var(--shadow-raised);
	}

	/* grid on the left, overview on the right */
	.layout {
		display: grid;
		grid-template-columns: minmax(0, 1fr) 300px;
		gap: var(--sp-6);
		align-items: start;
	}
	.main {
		min-width: 0;
	}

	/* ---- toolbar ---- */
	.bar {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		justify-content: space-between;
		gap: var(--sp-3);
		margin-bottom: var(--sp-4);
	}
	/* prev / today / next as one segmented control */
	.seg {
		display: inline-flex;
		padding: 3px;
		border-radius: var(--r-md);
		background: var(--surface);
		box-shadow: var(--edge-hi), 0 0 0 1px var(--line);
	}
	.seg button {
		display: grid;
		place-items: center;
		height: 32px;
		min-width: 32px;
		padding: 0 var(--sp-3);
		border: none;
		border-radius: var(--r-sm);
		background: none;
		color: var(--ink-muted);
		font-size: var(--text-sm);
		font-weight: 600;
		cursor: pointer;
	}
	.seg button:hover {
		background: var(--surface-sunk);
		color: var(--ink);
	}
	.seg button:active {
		transform: scale(0.96);
	}
	.seg .today-btn.on {
		background: var(--surface-sunk);
		color: var(--ink);
		box-shadow: 0 0 0 1px var(--line-strong);
	}
	.bar-right {
		display: flex;
		align-items: center;
		gap: var(--sp-5);
	}
	.legend {
		display: flex;
		gap: var(--sp-4);
		font-size: var(--text-xs);
		color: var(--ink-muted);
	}
	.k::before {
		content: '';
		display: inline-block;
		width: 7px;
		height: 7px;
		margin-right: 6px;
		border-radius: 50%;
		vertical-align: 1px;
		background: var(--c);
	}
	.k.guest {
		--c: var(--lavender);
	}
	.k.party {
		--c: var(--lavender);
	}
	.k.party::before {
		box-shadow: 0 0 0 3px rgb(180 160 255 / 0.25);
	}
	.k.quiet {
		--c: var(--peach);
	}
	.k.chore {
		--c: var(--sky);
	}

	/* on/off switch built on a real checkbox, so keyboard and screen readers just work */
	.switch {
		display: inline-flex;
		align-items: center;
		gap: var(--sp-2);
		font-size: var(--text-sm);
		color: var(--ink-muted);
		cursor: pointer;
		white-space: nowrap;
	}
	.switch input {
		position: absolute;
		opacity: 0;
		width: 1px;
		height: 1px;
	}
	.track {
		position: relative;
		width: 34px;
		height: 20px;
		border-radius: var(--r-pill);
		background: var(--surface-sunk);
		box-shadow: inset 0 0 0 1px var(--line-strong);
	}
	.knob {
		position: absolute;
		top: 3px;
		left: 3px;
		width: 14px;
		height: 14px;
		border-radius: 50%;
		background: var(--ink-muted);
		transition: transform 160ms var(--ease);
	}
	.switch input:checked + .track {
		background: var(--lime);
		box-shadow: none;
	}
	.switch input:checked + .track .knob {
		transform: translateX(14px);
		background: var(--on-accent);
	}
	.switch input:focus-visible + .track {
		box-shadow: var(--focus-ring);
	}

	/* ---- sidebar ---- */
	.side {
		display: grid;
		gap: var(--sp-4);
		position: sticky;
		top: var(--sp-6);
	}
	.panel {
		padding: var(--sp-5);
		border-radius: var(--r-lg);
		background: linear-gradient(180deg, var(--surface-hi), var(--surface) 120px);
		box-shadow: var(--shadow-raised), var(--edge-hi);
	}
	.panel-h {
		font-size: var(--text-md);
		font-weight: 600;
		margin-bottom: var(--sp-3);
	}
	.week {
		display: flex;
		align-items: center;
		gap: var(--sp-4);
	}
	.week-text h2 {
		font-size: var(--text-md);
		font-weight: 600;
		margin-bottom: var(--sp-1);
	}
	.week-text p {
		font-size: var(--text-sm);
		color: var(--ink-muted);
	}
	.week-text strong {
		color: var(--ink);
		font-weight: 600;
	}
	.upcoming {
		list-style: none;
		margin: 0;
		padding: 0;
		display: grid;
		gap: 2px;
	}
	.up-row {
		width: 100%;
		display: flex;
		align-items: center;
		gap: var(--sp-3);
		padding: var(--sp-2);
		border: none;
		border-radius: var(--r-sm);
		background: none;
		text-align: left;
		cursor: pointer;
	}
	.up-row:hover {
		background: var(--surface-sunk);
	}
	/* hollow ring in the event's color, like a legend key */
	.ring {
		flex: none;
		width: 12px;
		height: 12px;
		border-radius: 50%;
		border: 2px solid var(--c);
	}
	.ring.guest,
	.ring.party {
		--c: var(--lavender);
	}
	.ring.party {
		background: rgb(180 160 255 / 0.35);
	}
	.ring.quiet {
		--c: var(--peach);
	}
	.ring.other {
		--c: var(--ink-muted);
	}
	.up-main {
		display: grid;
		min-width: 0;
	}
	.up-title {
		font-size: var(--text-sm);
		font-weight: 600;
		overflow: hidden;
		text-overflow: ellipsis;
		white-space: nowrap;
	}
	.up-meta {
		font-size: var(--text-xs);
		color: var(--ink-faint);
	}
	.empty {
		display: flex;
		align-items: center;
		gap: var(--sp-2);
		font-size: var(--text-sm);
		color: var(--ink-muted);
	}
	.add-link {
		display: inline-flex;
		align-items: center;
		gap: 6px;
		margin-top: var(--sp-3);
		padding: var(--sp-1) var(--sp-2);
		border: none;
		border-radius: var(--r-sm);
		background: none;
		color: var(--ink-muted);
		font-size: var(--text-sm);
		font-weight: 600;
		cursor: pointer;
	}
	.add-link:hover {
		color: var(--lime);
	}

	/* narrower screens: overview moves under the grid */
	@media (max-width: 1440px) {
		.layout {
			grid-template-columns: 1fr;
		}
		.side {
			position: static;
			align-items: start; /* cards keep their own height when side by side */
			grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
		}
	}
	@media (max-width: 760px) {
		.legend {
			display: none;
		}
		.bar-right {
			gap: var(--sp-3);
		}
	}
</style>
