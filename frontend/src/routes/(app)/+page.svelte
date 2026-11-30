<!--
  +page.svelte (Dashboard)
  Description: Home screen — my balance with each roommate, this week's chores and
               events, the grocery list and recent expenses. Phase 1: uses mock data.
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { Plus, Moon, UserRound, PartyPopper, Sparkles, Check } from '@lucide/svelte';
	import Button from '#lib/components/Button.svelte';
	import Card from '#lib/components/Card.svelte';
	import Avatar from '#lib/components/Avatar.svelte';
	import Notice from '#lib/components/Notice.svelte';
	import Modal from '#lib/components/Modal.svelte';
	import Toast from '#lib/components/Toast.svelte';
	import ExpenseForm from '#lib/components/ExpenseForm.svelte';
	import SettleForm from '#lib/components/SettleForm.svelte';
	import { onMount } from 'svelte';
	import { api } from '#lib/api.js';
	import { money as fmt } from '#lib/format.js';
	import { session, firstName as first } from '#lib/session.svelte.js';
	// chores, events and groceries are still sample data until phase 4
	import { me, week, today, chores, events, groceries, firstName, nameOf } from '#lib/mock.js';

	let groceryList = $state(groceries.map((g) => ({ ...g })));

	// real money data from the API
	let moneyData = $state(null);
	let dialog = $state(null); // { kind: 'add' } | { kind: 'settle', transfer }
	let dialogOpen = $state(false);
	let toast = $state('');

	async function loadMoney() {
		try {
			moneyData = await api.get('/expenses');
		} catch {
			moneyData = null;
		}
	}
	onMount(loadMoney);

	function open(next) {
		dialog = next;
		dialogOpen = true;
	}
	async function saved(message) {
		dialogOpen = false;
		toast = message;
		await loadMoney();
	}

	let meId = $derived(session.user.id);
	let members = $derived(session.household.members);
	const memberName = (id) => members.find((m) => m.id === id)?.name ?? 'Former roommate';
	const memberFirst = (id) => (id === meId ? 'You' : memberName(id).split(' ')[0]);

	let net = $derived(moneyData?.my_balance ?? 0);
	let myTransfers = $derived(
		moneyData?.transfers.filter((t) => t.from === meId || t.to === meId) ?? []
	);
	let recent = $derived(moneyData?.expenses.slice(0, 4) ?? []);
	let toBuy = $derived(groceryList.filter((g) => !g.bought).length);

	const eventIcon = { quiet: Moon, guest: UserRound, party: PartyPopper, other: Sparkles };

	// everything happening on a given day, chores first
	const itemsOn = (date) => [
		...chores.filter((c) => c.due === date).map((c) => ({ ...c, type: 'chore' })),
		...events.filter((e) => e.date === date).map((e) => ({ ...e, type: 'event' }))
	];

	const shortDate = (iso) =>
		new Date(iso + 'T12:00').toLocaleDateString('en-US', { month: 'short', day: 'numeric' });

	const now = new Date();
	const hour = now.getHours();
	const greeting = hour < 12 ? 'Morning' : hour < 17 ? 'Afternoon' : 'Evening';
	const todayLabel = now.toLocaleDateString('en-US', {
		weekday: 'long',
		month: 'long',
		day: 'numeric'
	});

	let house = $derived(session.household);
	let alone = $derived(house.members.length === 1);
</script>

<header class="top">
	<div>
		<p class="where">{house.name}, {todayLabel}</p>
		<h1>{greeting}, {first(session.user.name)}</h1>
	</div>
	<div class="actions">
		<Button variant="ghost" icon={Plus} href="/chores">Add chore</Button>
		<Button icon={Plus} onclick={() => open({ kind: 'add' })}>Add expense</Button>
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

<section class="money" aria-labelledby="bal-h">
	<div class="net">
		<h2 id="bal-h" class="net-label">Your balance</h2>
		<p class="net-figure num" class:pos={net > 0} class:neg={net < 0}>
			{net > 0 ? '+' : net < 0 ? '−' : ''}{fmt(net)}
		</p>
		<p class="net-note">
			{#if net > 0}The house owes you overall.
			{:else if net < 0}You owe the house overall.
			{:else}You're all square.{/if}
		</p>
	</div>

	{#if myTransfers.length}
		<ul class="ledger">
			{#each myTransfers as t (`${t.from}-${t.to}`)}
				{@const other = t.from === meId ? t.to : t.from}
				<li>
					<Avatar name={memberName(other)} id={other} size={40} />
					<p class="who">
						{#if t.to === meId}
							<strong>{memberFirst(other)}</strong> owes you
						{:else}
							You owe <strong>{memberFirst(other)}</strong>
						{/if}
					</p>
					<span class="amt num" class:pos={t.to === meId} class:neg={t.from === meId}>{fmt(t.cents)}</span>
					{#if t.from === meId}
						<Button size="sm" variant="secondary" onclick={() => open({ kind: 'settle', transfer: t })}>
							Settle up
						</Button>
					{:else}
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
		<div class="legend" aria-hidden="true">
			<span class="key key-chore">Chores</span>
			<span class="key key-event">Events</span>
		</div>
	</div>

	<ol class="days">
		{#each week as d}
			{@const items = itemsOn(d.date)}
			<li class="day" class:today={d.date === today} class:empty={!items.length}>
				<div class="day-tile">
					<span class="dow">{d.dow}</span>
					<span class="dnum num">{d.day}</span>
				</div>
				<div class="items">
					{#each items as item}
						{#if item.type === 'chore'}
							{@const owner = item.assigneeId}
							<article class="tile chore" class:done={item.done}>
								<p class="tile-title">
									{#if item.done}<Check size={14} strokeWidth={3} aria-label="Done" />{/if}
									{item.title}
								</p>
								<p class="tile-meta">
									<Avatar name={nameOf(owner)} id={owner} size={20} />
									{owner === me.id ? 'You' : firstName(owner)}
								</p>
							</article>
						{:else}
							{@const Icon = eventIcon[item.kind]}
							<article class="tile event {item.kind}">
								<p class="tile-title"><Icon size={14} aria-hidden="true" />{item.title}</p>
								<p class="tile-meta num">{item.time}</p>
							</article>
						{/if}
					{:else}
						<p class="nothing">Nothing planned</p>
					{/each}
				</div>
			</li>
		{/each}
	</ol>
</section>

<div class="lower">
	<Card title="Groceries">
		{#snippet action()}
			<span class="count">{toBuy} to buy</span>
		{/snippet}
		<ul class="grocery">
			{#each groceryList as g (g.id)}
				<li>
					<label class:bought={g.bought}>
						<input type="checkbox" bind:checked={g.bought} />
						<span>{g.name}</span>
					</label>
					<span class="added">{firstName(g.addedBy)}</span>
				</li>
			{/each}
		</ul>
	</Card>

	<Card title="Recent expenses">
		{#snippet action()}
			<a class="see-all" href="/expenses">See all</a>
		{/snippet}
		{#if recent.length}
			<ul class="expenses">
				{#each recent as e (e.id)}
					<li>
						<Avatar name={memberName(e.paid_by)} id={e.paid_by} size={32} />
						<div>
							<p class="exp-title">{e.description}</p>
							<p class="exp-meta num">{memberFirst(e.paid_by)} paid on {shortDate(e.spent_on)}</p>
						</div>
						<span class="exp-amt num">{fmt(e.amount_cents)}</span>
					</li>
				{/each}
			</ul>
		{:else}
			<p class="none">Nothing yet. Expenses you add show up here.</p>
		{/if}
	</Card>
</div>

<Modal bind:open={dialogOpen} title={dialog?.kind === 'settle' ? 'Settle up' : 'Add an expense'}>
	{#if dialogOpen && dialog?.kind === 'add'}
		<ExpenseForm {members} {meId} onsaved={saved} oncancel={() => (dialogOpen = false)} />
	{:else if dialogOpen && dialog?.kind === 'settle'}
		<SettleForm
			transfer={dialog.transfer}
			nameOf={memberName}
			{meId}
			onsaved={saved}
			oncancel={() => (dialogOpen = false)}
		/>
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
		grid-template-columns: auto 1fr auto 96px;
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
	.ledger :global(.btn) {
		justify-self: end;
	}
	.square,
	.none {
		color: var(--ink-muted);
	}
	.square {
		padding: var(--sp-5);
		border-radius: var(--r-md);
		border: 1.5px dashed var(--line);
	}
	.none {
		font-size: var(--text-sm);
	}

	/* week strip */
	.week {
		margin-bottom: var(--sp-10);
	}
	.week-head {
		display: flex;
		align-items: baseline;
		justify-content: space-between;
		margin-bottom: var(--sp-4);
	}
	.week-head h2 {
		font-size: var(--text-xl);
	}
	.legend {
		display: flex;
		gap: var(--sp-4);
		font-size: var(--text-xs);
		color: var(--ink-muted);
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
		min-height: 260px;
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
		padding: var(--sp-3);
		border-radius: var(--r-sm);
		border-left: 3px solid var(--edge);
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
		margin-top: 6px;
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
	.nothing {
		margin: auto;
		font-size: var(--text-xs);
		color: var(--ink-faint);
	}

	/* lower cards */
	.lower {
		display: grid;
		grid-template-columns: 1fr 1.3fr;
		gap: var(--sp-6);
	}
	.count,
	.see-all {
		font-size: var(--text-sm);
		color: var(--ink-muted);
	}
	.see-all:hover {
		color: var(--ink);
	}
	.grocery,
	.expenses {
		list-style: none;
		margin: 0;
		padding: 0;
	}
	.grocery li {
		display: flex;
		align-items: center;
		justify-content: space-between;
		border-top: 1px solid var(--line);
	}
	.grocery li:first-child,
	.expenses li:first-child {
		border-top: none;
	}
	.grocery label {
		display: flex;
		align-items: center;
		gap: var(--sp-3);
		padding: var(--sp-3) 0;
		cursor: pointer;
		flex: 1;
	}
	.grocery input {
		width: 20px;
		height: 20px;
		accent-color: var(--lime);
		cursor: pointer;
	}
	.grocery .bought span {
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
		border-top: 1px solid var(--line);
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

	/* tablet */
	@media (max-width: 1100px) {
		.days {
			grid-template-columns: repeat(4, minmax(0, 1fr));
		}
		.day {
			min-height: 180px;
		}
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
		.ledger li {
			grid-template-columns: auto 1fr auto;
			gap: var(--sp-3);
		}
		.ledger :global(.btn) {
			grid-column: 2 / -1;
		}
		.settle-gap {
			display: none;
		}

		/* week becomes an agenda: day tile on the left, items on the right */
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
		.lower {
			grid-template-columns: 1fr;
		}
	}
</style>
