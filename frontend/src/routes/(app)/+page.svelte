<!--
  +page.svelte (Dashboard)
  Description: Home screen — my balance and who I owe, this week's chores and
               events, the grocery list and recent expenses, all at a glance.
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { onMount } from 'svelte';
	import { Plus, Check } from '@lucide/svelte';
	import Button from '#lib/components/Button.svelte';
	import Card from '#lib/components/Card.svelte';
	import Avatar from '#lib/components/Avatar.svelte';
	import Notice from '#lib/components/Notice.svelte';
	import Modal from '#lib/components/Modal.svelte';
	import Toast from '#lib/components/Toast.svelte';
	import WeekStrip from '#lib/components/WeekStrip.svelte';
	import ExpenseForm from '#lib/components/ExpenseForm.svelte';
	import SettleForm from '#lib/components/SettleForm.svelte';
	import ChoreForm from '#lib/components/ChoreForm.svelte';
	import EventForm from '#lib/components/EventForm.svelte';
	import { api } from '#lib/api.js';
	import { session, firstName } from '#lib/session.svelte.js';
	import { money, shortDate, todayISO, weekStart, weekDays, timeLabel } from '#lib/format.js';

	let moneyData = $state(null);
	let chores = $state([]);
	let events = $state([]);
	let groceries = $state([]);
	let loadError = $state('');
	let toast = $state('');

	// { kind: 'expense' | 'settle' | 'chore' | 'event', item }
	let dialog = $state(null);
	let dialogOpen = $state(false);

	const today = todayISO();
	const days = weekDays(weekStart(today));

	async function load() {
		try {
			const [m, c, e, g] = await Promise.all([
				api.get('/expenses'),
				api.get('/chores'),
				api.get('/events'),
				api.get('/groceries')
			]);
			moneyData = m;
			chores = c.chores;
			events = e.events;
			groceries = g.items;
			loadError = '';
		} catch (err) {
			loadError = err.message;
		}
	}
	onMount(load);

	function open(kind, item = null) {
		dialog = { kind, item };
		dialogOpen = true;
	}
	async function saved(message) {
		dialogOpen = false;
		toast = message;
		await load();
	}

	async function toggleGrocery(item) {
		item.bought = !item.bought;
		try {
			await api.post(`/groceries/${item.id}/bought`, { bought: item.bought });
		} catch (err) {
			item.bought = !item.bought;
			loadError = err.message;
		}
	}

	let house = $derived(session.household ?? { name: '', join_code: '', members: [] }); // briefly empty if the session expires
	let members = $derived(house.members);
	let meId = $derived(session.user?.id);
	let alone = $derived(members.length === 1);
	const nameOf = (id) => members.find((m) => m.id === id)?.name ?? 'Former roommate';
	const first = (id) => (id === meId ? 'You' : nameOf(id).split(' ')[0]);

	const hour = new Date().getHours();
	const greeting = hour < 12 ? 'Morning' : hour < 17 ? 'Afternoon' : 'Evening';
	const todayLabel = new Date().toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' });

	let net = $derived(moneyData?.my_balance ?? 0);
	let myTransfers = $derived(moneyData?.transfers.filter((t) => t.from === meId || t.to === meId) ?? []);
	let recent = $derived(moneyData?.expenses.slice(0, 4) ?? []);
	let toBuy = $derived(groceries.filter((g) => !g.bought));
	let overdue = $derived(chores.filter((c) => !c.done && c.due_on < today).length);

	let weekItems = $derived([
		...chores.map((c) => ({
			key: `c${c.id}`,
			date: c.due_on,
			type: 'chore',
			title: c.title,
			done: c.done,
			person: { id: c.assignee_id, name: nameOf(c.assignee_id) },
			meta: first(c.assignee_id),
			raw: c
		})),
		...events.map((e) => ({
			key: `e${e.id}`,
			date: e.starts_at.slice(0, 10),
			type: 'event',
			kind: e.kind,
			title: e.title,
			meta: timeLabel(e.starts_at),
			sort: e.starts_at,
			raw: e
		}))
	]);

	const dialogTitles = { expense: 'Add an expense', settle: 'Settle up', chore: 'Add a chore', event: 'Edit event' };
	let dialogTitle = $derived(
		dialog?.kind === 'chore' && dialog.item ? 'Edit chore' : (dialogTitles[dialog?.kind] ?? '')
	);
</script>

<svelte:head><title>Home · Roommate Manager</title></svelte:head>

<header class="top">
	<div>
		<p class="where">{house.name}, {todayLabel}</p>
		<h1>{greeting}, {firstName(session.user?.name ?? '')}</h1>
	</div>
	<div class="actions">
		<Button variant="ghost" icon={Plus} onclick={() => open('chore')}>Add chore</Button>
		<Button icon={Plus} onclick={() => open('expense')}>Add expense</Button>
	</div>
</header>

{#if alone}
	<div class="solo">
		<Notice tone="info">
			You're the only one here so far. Share code <strong class="num">{house.join_code}</strong>
			with your roommates so they can join.
		</Notice>
	</div>
{/if}

{#if loadError}
	<div class="solo"><Notice>{loadError}</Notice></div>
{/if}

<section class="money" aria-labelledby="bal-h">
	<div class="net">
		<h2 id="bal-h" class="net-label">Your balance</h2>
		<p class="net-figure num" class:pos={net > 0} class:neg={net < 0}>
			{net > 0 ? '+' : net < 0 ? '−' : ''}{money(net)}
		</p>
		<p class="net-note">
			{#if net > 0}The house owes you overall.
			{:else if net < 0}You owe the house overall.
			{:else}You're all square.{/if}
		</p>
	</div>

	{#if myTransfers.length}
		<ul class="ledger" class:has-actions={myTransfers.some((t) => t.from === meId)}>
			{#each myTransfers as t (`${t.from}-${t.to}`)}
				{@const other = t.from === meId ? t.to : t.from}
				<li>
					<Avatar name={nameOf(other)} id={other} size={40} />
					<p class="who">
						{#if t.to === meId}<strong>{first(other)}</strong> owes you
						{:else}You owe <strong>{first(other)}</strong>{/if}
					</p>
					<span class="amt num" class:pos={t.to === meId} class:neg={t.from === meId}>{money(t.cents)}</span>
					{#if t.from === meId}
						<Button size="sm" variant="secondary" onclick={() => open('settle', t)}>Settle up</Button>
					{:else if myTransfers.some((x) => x.from === meId)}
						<span class="settle-gap" aria-hidden="true"></span>
					{/if}
				</li>
			{/each}
		</ul>
	{:else}
		<p class="square">
			{moneyData?.expenses.length
				? 'Nothing to settle right now.'
				: 'No shared expenses yet. Add one and it gets split automatically.'}
		</p>
	{/if}
</section>

<section class="week" aria-labelledby="week-h">
	<div class="week-head">
		<h2 id="week-h">This week</h2>
		<div class="legend">
			{#if overdue}
				<a class="overdue" href="/chores">{overdue} overdue {overdue === 1 ? 'chore' : 'chores'}</a>
			{/if}
			<span class="key key-chore" aria-hidden="true">Chores</span>
			<span class="key key-event" aria-hidden="true">Events</span>
		</div>
	</div>
	<WeekStrip {days} {today} items={weekItems} onselect={(item) => open(item.type, item.raw)} />
</section>

<div class="lower">
	<Card title="Groceries">
		{#snippet action()}
			<a class="see-all" href="/groceries">{toBuy.length} to buy</a>
		{/snippet}
		{#if toBuy.length}
			<ul class="grocery">
				{#each toBuy.slice(0, 6) as g (g.id)}
					<li>
						<button class="g-item" class:bought={g.bought} onclick={() => toggleGrocery(g)}>
							<span class="box" class:on={g.bought} aria-hidden="true">
								{#if g.bought}<Check size={13} strokeWidth={3} />{/if}
							</span>
							<span class="g-name">{g.name}</span>
							<span class="added">{first(g.added_by)}</span>
						</button>
					</li>
				{/each}
			</ul>
			{#if toBuy.length > 6}<a class="more" href="/groceries">and {toBuy.length - 6} more</a>{/if}
		{:else}
			<p class="none">The list is clear. <a href="/groceries">Add something</a></p>
		{/if}
	</Card>

	<Card title="Recent expenses">
		{#snippet action()}
			<a class="see-all" href="/expenses">See all</a>
		{/snippet}
		{#if recent.length}
			<ul class="expenses">
				{#each recent as e (e.id)}
					<li>
						<Avatar name={nameOf(e.paid_by)} id={e.paid_by} size={32} />
						<div>
							<p class="exp-title">{e.description}</p>
							<p class="exp-meta num">{first(e.paid_by)} paid on {shortDate(e.spent_on)}</p>
						</div>
						<span class="exp-amt num">{money(e.amount_cents)}</span>
					</li>
				{/each}
			</ul>
		{:else}
			<p class="none">Nothing yet. Expenses you add show up here.</p>
		{/if}
	</Card>
</div>

<Modal bind:open={dialogOpen} title={dialogTitle}>
	{#if dialogOpen && dialog?.kind === 'expense'}
		<ExpenseForm {members} {meId} onsaved={saved} oncancel={() => (dialogOpen = false)} />
	{:else if dialogOpen && dialog?.kind === 'settle'}
		<SettleForm transfer={dialog.item} {nameOf} {meId} onsaved={saved} oncancel={() => (dialogOpen = false)} />
	{:else if dialogOpen && dialog?.kind === 'chore'}
		<ChoreForm {members} {meId} chore={dialog.item} onsaved={saved} oncancel={() => (dialogOpen = false)} />
	{:else if dialogOpen && dialog?.kind === 'event'}
		<EventForm event={dialog.item} onsaved={saved} oncancel={() => (dialogOpen = false)} />
	{/if}
</Modal>

<Toast bind:message={toast} />

<style>
	/* header */
	.top {
		display: flex;
		flex-wrap: wrap;
		align-items: flex-end;
		justify-content: space-between;
		gap: var(--sp-4);
		margin-bottom: var(--sp-10);
	}
	.where {
		color: var(--ink-muted);
		font-size: var(--text-sm);
		margin-bottom: var(--sp-1);
	}
	h1 {
		font-size: var(--text-3xl);
		font-weight: 700;
		letter-spacing: -0.03em;
	}
	.actions {
		display: flex;
		gap: var(--sp-2);
	}
	.solo {
		margin: calc(var(--sp-4) * -1) 0 var(--sp-8);
	}
	.solo strong {
		color: var(--ink);
		letter-spacing: 0.04em;
	}

	/* balance */
	.money {
		display: grid;
		grid-template-columns: minmax(260px, 340px) 1fr;
		gap: var(--sp-8);
		align-items: center;
		padding-bottom: var(--sp-10);
		margin-bottom: var(--sp-10);
		border-bottom: 1px solid var(--line);
	}
	.net-label {
		font-family: var(--font-body);
		font-size: var(--text-sm);
		font-weight: 500;
		letter-spacing: 0;
		color: var(--ink-muted);
	}
	.net-figure {
		font-family: var(--font-display);
		font-size: 3.25rem;
		font-weight: 700;
		letter-spacing: -0.04em;
		line-height: 1.05;
	}
	.net-note {
		color: var(--ink-muted);
		font-size: var(--text-sm);
	}
	.pos {
		color: var(--owed);
	}
	.neg {
		color: var(--owe);
	}
	.ledger {
		list-style: none;
		margin: 0;
		padding: 0;
		display: grid;
		gap: var(--sp-2);
	}
	.ledger li {
		display: grid;
		grid-template-columns: auto 1fr auto;
		align-items: center;
		gap: var(--sp-4);
		padding: var(--sp-3) var(--sp-4);
		background: var(--surface);
		border-radius: var(--r-md);
		box-shadow: var(--shadow-raised);
	}
	.who {
		color: var(--ink-muted);
	}
	.who strong {
		color: var(--ink);
		font-weight: 600;
	}
	.amt {
		font-family: var(--font-display);
		font-size: var(--text-lg);
		font-weight: 600;
	}
	/* only reserve a button column when at least one row has Settle up */
	.ledger.has-actions li {
		grid-template-columns: auto 1fr auto 96px;
	}
	.ledger :global(.btn) {
		justify-self: end;
	}
	.square {
		padding: var(--sp-5);
		border-radius: var(--r-md);
		border: 1.5px dashed var(--line);
		color: var(--ink-muted);
	}

	/* week */
	.week {
		margin-bottom: var(--sp-10);
	}
	.week-head {
		display: flex;
		align-items: baseline;
		justify-content: space-between;
		gap: var(--sp-4);
		margin-bottom: var(--sp-4);
	}
	.week-head h2 {
		font-size: var(--text-xl);
	}
	.legend {
		display: flex;
		align-items: baseline;
		gap: var(--sp-4);
		font-size: var(--text-xs);
		color: var(--ink-muted);
	}
	.overdue {
		color: var(--owe);
		font-weight: 600;
		text-underline-offset: 3px;
	}
	.key::before {
		content: '';
		display: inline-block;
		width: 10px;
		height: 10px;
		border-radius: 3px;
		margin-right: 6px;
		vertical-align: -1px;
	}
	.key-chore::before {
		background: var(--sky);
	}
	.key-event::before {
		background: var(--lavender);
	}

	/* lower cards */
	.lower {
		display: grid;
		grid-template-columns: 1fr 1.3fr;
		gap: var(--sp-6);
	}
	.see-all,
	.more {
		font-size: var(--text-sm);
		color: var(--ink-muted);
		text-underline-offset: 3px;
	}
	.see-all:hover,
	.more:hover {
		color: var(--ink);
	}
	.more {
		display: inline-block;
		margin-top: var(--sp-3);
	}
	.none {
		font-size: var(--text-sm);
		color: var(--ink-muted);
	}
	.none a {
		color: var(--ink);
	}
	.grocery,
	.expenses {
		list-style: none;
		margin: 0;
		padding: 0;
	}
	.grocery li + li,
	.expenses li + li {
		border-top: 1px solid var(--line);
	}
	.g-item {
		width: 100%;
		display: flex;
		align-items: center;
		gap: var(--sp-3);
		padding: var(--sp-3) 0;
		border: none;
		background: none;
		text-align: left;
		cursor: pointer;
	}
	.box {
		display: grid;
		place-items: center;
		flex: none;
		width: 20px;
		height: 20px;
		border: 2px solid var(--line-strong);
		border-radius: 5px;
		color: var(--on-accent);
	}
	.g-item:hover .box {
		border-color: var(--lime);
	}
	.box.on {
		background: var(--lime);
		border-color: var(--lime);
	}
	.g-name {
		flex: 1;
		min-width: 0;
	}
	.bought .g-name {
		color: var(--ink-faint);
		text-decoration: line-through;
	}
	.added {
		font-size: var(--text-xs);
		color: var(--ink-faint);
	}
	.expenses li {
		display: grid;
		grid-template-columns: auto 1fr auto;
		align-items: center;
		gap: var(--sp-3);
		padding: var(--sp-3) 0;
	}
	.exp-title {
		font-weight: 600;
	}
	.exp-meta {
		font-size: var(--text-xs);
		color: var(--ink-muted);
	}
	.exp-amt {
		font-family: var(--font-display);
		font-weight: 600;
		font-size: var(--text-lg);
	}

	/* phone */
	@media (max-width: 760px) {
		.top {
			margin-bottom: var(--sp-6);
		}
		h1 {
			font-size: var(--text-2xl);
		}
		.actions {
			width: 100%;
		}
		.actions :global(.btn) {
			flex: 1;
		}
		.money {
			grid-template-columns: 1fr;
			gap: var(--sp-5);
			padding-bottom: var(--sp-8);
			margin-bottom: var(--sp-8);
		}
		.net-figure {
			font-size: var(--text-3xl);
		}
		.ledger li,
		.ledger.has-actions li {
			grid-template-columns: auto 1fr auto;
			gap: var(--sp-3);
		}
		.ledger :global(.btn) {
			grid-column: 2 / -1;
		}
		.settle-gap {
			display: none;
		}
		.week-head {
			flex-direction: column;
			gap: var(--sp-1);
		}
		.lower {
			grid-template-columns: 1fr;
		}
	}
</style>
