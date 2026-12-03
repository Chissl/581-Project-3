<!--
  +page.svelte (Dashboard)
  Description: Home screen. A hero balance card, four stat tiles (spending, chores,
               groceries, next event), weekly house spending, who owes whom, this
               week's plan, the grocery list and recent expenses.
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { onMount } from 'svelte';
	import {
		Plus,
		Check,
		Wallet,
		Receipt,
		ListChecks,
		ShoppingBasket,
		CalendarDays,
		TrendingUp,
		TrendingDown
	} from '@lucide/svelte';
	import Button from '#lib/components/Button.svelte';
	import Card from '#lib/components/Card.svelte';
	import Avatar from '#lib/components/Avatar.svelte';
	import Notice from '#lib/components/Notice.svelte';
	import Modal from '#lib/components/Modal.svelte';
	import Toast from '#lib/components/Toast.svelte';
	import WeekStrip from '#lib/components/WeekStrip.svelte';
	import StatTile from '#lib/components/StatTile.svelte';
	import ProgressRing from '#lib/components/ProgressRing.svelte';
	import SpendChart from '#lib/components/SpendChart.svelte';
	import ExpenseForm from '#lib/components/ExpenseForm.svelte';
	import SettleForm from '#lib/components/SettleForm.svelte';
	import ChoreForm from '#lib/components/ChoreForm.svelte';
	import EventForm from '#lib/components/EventForm.svelte';
	import { api } from '#lib/api.js';
	import { session, firstName } from '#lib/session.svelte.js';
	import { money, shortDate, todayISO, addDays, weekStart, weekDays, timeLabel } from '#lib/format.js';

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
	const thisWeek = weekStart(today);
	const days = weekDays(thisWeek);
	const pad = (n) => String(n).padStart(2, '0');
	const now = new Date();
	const nowStamp = `${today}T${pad(now.getHours())}:${pad(now.getMinutes())}`;
	const monthKey = today.slice(0, 7);
	const lastMonthKey = (() => {
		const d = new Date(`${today}T12:00`);
		d.setMonth(d.getMonth() - 1);
		return `${d.getFullYear()}-${pad(d.getMonth() + 1)}`;
	})();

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

	const hour = now.getHours();
	const greeting = hour < 12 ? 'Morning' : hour < 17 ? 'Afternoon' : 'Evening';
	const todayLabel = now.toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' });

	// ---- money ----
	let expenses = $derived(moneyData?.expenses ?? []);
	let net = $derived(moneyData?.my_balance ?? 0);
	let netText = $derived(money(net));
	let myTransfers = $derived(moneyData?.transfers.filter((t) => t.from === meId || t.to === meId) ?? []);
	let owedBy = $derived(myTransfers.filter((t) => t.to === meId).map((t) => t.from));
	let recent = $derived(expenses.slice(0, 4));
	const sum = (list) => list.reduce((s, e) => s + e.amount_cents, 0);
	let monthCents = $derived(sum(expenses.filter((e) => e.spent_on.startsWith(monthKey))));
	let lastMonthCents = $derived(sum(expenses.filter((e) => e.spent_on.startsWith(lastMonthKey))));
	let thisMonth = $derived(expenses.filter((e) => e.spent_on.startsWith(monthKey)));
	let paidMonth = $derived(sum(thisMonth.filter((e) => e.paid_by === meId)));
	let shareMonth = $derived(
		thisMonth.reduce((s, e) => s + (e.splits.find((x) => x.user_id === meId)?.amount_cents ?? 0), 0)
	);

	// how my balance moved over the last 7 days (expenses + settle-ups)
	let weekChange = $derived.by(() => {
		const since = addDays(today, -6);
		let delta = 0;
		for (const e of expenses) {
			if (e.spent_on < since) continue;
			const share = e.splits.find((s) => s.user_id === meId)?.amount_cents ?? 0;
			delta += (e.paid_by === meId ? e.amount_cents : 0) - share;
		}
		for (const p of moneyData?.payments ?? []) {
			if (p.paid_on < since) continue;
			if (p.from_user === meId) delta += p.amount_cents;
			if (p.to_user === meId) delta -= p.amount_cents;
		}
		return delta;
	});

	// six Monday-to-Sunday buckets ending with this week
	let spendWeeks = $derived(
		Array.from({ length: 6 }, (_, i) => {
			const start = addDays(thisWeek, -7 * (5 - i));
			const end = addDays(start, 6);
			return {
				start,
				label: shortDate(start),
				cents: sum(expenses.filter((e) => e.spent_on >= start && e.spent_on <= end))
			};
		})
	);

	function myPart(e) {
		const share = e.splits.find((s) => s.user_id === meId)?.amount_cents ?? 0;
		if (e.paid_by === meId) {
			const lent = e.amount_cents - share;
			return lent > 0 ? { text: `you lent ${money(lent)}`, tone: 'pos' } : { text: 'just you', tone: '' };
		}
		return share > 0 ? { text: `you owe ${money(share)}`, tone: 'neg' } : { text: 'not involved', tone: '' };
	}

	// ---- chores, groceries, events ----
	let weekChores = $derived(chores.filter((c) => c.due_on >= thisWeek && c.due_on <= addDays(thisWeek, 6)));
	let weekDone = $derived(weekChores.filter((c) => c.done).length);
	let overdue = $derived(chores.filter((c) => !c.done && c.due_on < today).length);
	let toBuy = $derived(groceries.filter((g) => !g.bought));
	let nextEvent = $derived(events.find((e) => e.starts_at >= nowStamp) ?? null);
	const eventWhen = (e) =>
		`${new Date(`${e.starts_at.slice(0, 10)}T12:00`).toLocaleDateString('en-US', { weekday: 'short' })}, ${shortDate(e.starts_at)} at ${timeLabel(e.starts_at)}`;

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
	<div class="notice">
		<Notice tone="info">
			You're the only one here so far. Share code <strong class="num">{house.join_code}</strong>
			with your roommates so they can join.
		</Notice>
	</div>
{/if}
{#if loadError}
	<div class="notice"><Notice>{loadError}</Notice></div>
{/if}

<!-- row 1: the hero balance and four quick stats -->
<div class="row overview">
	<section class="hero" aria-labelledby="bal-h">
		<div class="hero-top">
			<span class="hero-chip" aria-hidden="true"><Wallet size={18} /></span>
			<h2 id="bal-h">Your balance</h2>
			{#if weekChange}
				<span class="delta" class:up={weekChange > 0} class:down={weekChange < 0}>
					{#if weekChange > 0}<TrendingUp size={14} aria-hidden="true" />{:else}<TrendingDown
							size={14}
							aria-hidden="true"
						/>{/if}
					<span class="num">{weekChange > 0 ? '+' : '−'}{money(weekChange)}</span> this week
				</span>
			{/if}
		</div>

		<p class="hero-figure num">
			{#if net > 0}<span class="sign">+</span>{:else if net < 0}<span class="sign">−</span>{/if}{netText.slice(
				0,
				-3
			)}<span class="cents">{netText.slice(-3)}</span>
		</p>
		<p class="hero-note">
			{#if net > 0}The house owes you overall.
			{:else if net < 0}You owe the house overall.
			{:else}You're all square with everyone.{/if}
		</p>

		<dl class="hero-stats">
			<div>
				<dt>You paid this month</dt>
				<dd class="num">{money(paidMonth)}</dd>
			</div>
			<div>
				<dt>Your share</dt>
				<dd class="num">{money(shareMonth)}</dd>
			</div>
		</dl>

		<div class="hero-foot">
			{#if owedBy.length}
				<div class="stack" aria-hidden="true">
					{#each owedBy.slice(0, 4) as id (id)}
						<Avatar name={nameOf(id)} id={id} size={28} ring />
					{/each}
				</div>
				<span class="foot-text">
					{owedBy.length === 1 ? `${first(owedBy[0])} owes you` : `${owedBy.length} roommates owe you`}
				</span>
			{:else}
				<span class="foot-text">{myTransfers.length ? 'You have balances to settle' : 'Nothing to settle'}</span>
			{/if}
			<a class="pill-link on-lime" href="/expenses">Open money</a>
		</div>
	</section>

	<div class="tiles">
		<StatTile
			href="/expenses"
			icon={Receipt}
			tint="lime"
			label="Spent this month"
			value={money(monthCents)}
			sub={lastMonthCents ? `${money(lastMonthCents)} last month` : 'Across the whole house'}
		/>
		<StatTile
			href="/chores"
			icon={ListChecks}
			tint="sky"
			label="Chores this week"
			value={`${weekDone} of ${weekChores.length}`}
			sub={overdue ? `${overdue} overdue` : weekChores.length ? 'Nothing overdue' : 'None scheduled'}
		>
			{#snippet figure()}
				<ProgressRing
					done={weekDone}
					total={weekChores.length}
					size={60}
					label="{weekDone} of {weekChores.length} chores done this week"
				/>
			{/snippet}
		</StatTile>
		<StatTile
			href="/groceries"
			icon={ShoppingBasket}
			tint="peach"
			label="To buy"
			value={`${toBuy.length} ${toBuy.length === 1 ? 'item' : 'items'}`}
			sub={toBuy.length ? toBuy.slice(0, 3).map((g) => g.name).join(', ') : 'The list is clear'}
		/>
		<StatTile
			href="/calendar"
			icon={CalendarDays}
			tint="lavender"
			label="Next up"
			value={nextEvent ? nextEvent.title : 'Nothing planned'}
			sub={nextEvent ? eventWhen(nextEvent) : 'Add guests, parties or quiet hours'}
		/>
	</div>
</div>

<!-- row 2: spending trend and who owes whom -->
<div class="row split">
	<Card title="House spending" sub="Everyone's shared expenses, week by week">
		{#snippet action()}
			<span class="month-total num">{money(monthCents)} this month</span>
		{/snippet}
		<SpendChart weeks={spendWeeks} currentStart={thisWeek} />
	</Card>

	<Card title="Who owes whom" sub="Simplified to the fewest payments">
		{#snippet action()}
			<a class="pill-link" href="/expenses">See all</a>
		{/snippet}
		{#if myTransfers.length}
			<ul class="ledger">
				{#each myTransfers as t (`${t.from}-${t.to}`)}
					{@const other = t.from === meId ? t.to : t.from}
					<li>
						<Avatar name={nameOf(other)} id={other} size={36} />
						<p class="who">
							{#if t.to === meId}<strong>{first(other)}</strong> owes you
							{:else}You owe <strong>{first(other)}</strong>{/if}
						</p>
						<span class="amt num" class:pos={t.to === meId} class:neg={t.from === meId}>{money(t.cents)}</span>
						{#if t.from === meId}
							<Button size="sm" variant="secondary" onclick={() => open('settle', t)}>Settle up</Button>
						{/if}
					</li>
				{/each}
			</ul>
		{:else}
			<p class="quiet">
				{expenses.length ? "You're square with everyone." : 'Add a shared expense and it gets split for you.'}
			</p>
		{/if}
	</Card>
</div>

<!-- row 3: the week -->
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

<!-- row 4: groceries and recent expenses -->
<div class="row lower">
	<Card title="Groceries" sub="Tap to check off">
		{#snippet action()}
			<a class="pill-link" href="/groceries">{toBuy.length} to buy</a>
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
			<p class="quiet">The list is clear. <a href="/groceries">Add something</a></p>
		{/if}
	</Card>

	<Card title="Recent expenses" sub="Latest four, with your part">
		{#snippet action()}
			<a class="pill-link" href="/expenses">See all</a>
		{/snippet}
		{#if recent.length}
			<ul class="expenses">
				{#each recent as e (e.id)}
					{@const part = myPart(e)}
					<li>
						<Avatar name={nameOf(e.paid_by)} id={e.paid_by} size={34} />
						<div class="exp-main">
							<p class="exp-title">{e.description}</p>
							<p class="exp-meta num">{first(e.paid_by)} paid on {shortDate(e.spent_on)}</p>
						</div>
						<div class="exp-right">
							<span class="exp-amt num">{money(e.amount_cents)}</span>
							<span class="status {part.tone}">{part.text}</span>
						</div>
					</li>
				{/each}
			</ul>
		{:else}
			<p class="quiet">Nothing yet. Expenses you add show up here.</p>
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
		margin-bottom: var(--sp-8);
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
	.notice {
		margin: calc(var(--sp-2) * -1) 0 var(--sp-6);
	}
	.notice strong {
		color: var(--ink);
		letter-spacing: 0.04em;
	}

	/* shared row grid */
	.row {
		display: grid;
		gap: var(--sp-4);
		margin-bottom: var(--sp-4);
	}
	.overview {
		grid-template-columns: minmax(0, 5fr) minmax(0, 7fr);
	}
	.split {
		grid-template-columns: minmax(0, 7fr) minmax(0, 5fr);
		margin-bottom: var(--sp-10);
	}
	.lower {
		grid-template-columns: minmax(0, 5fr) minmax(0, 7fr);
		margin-top: var(--sp-10);
	}

	/* ---- hero balance: the one lit surface on the page ---- */
	.hero {
		position: relative;
		display: flex;
		flex-direction: column;
		padding: var(--sp-6);
		border-radius: var(--r-lg);
		overflow: hidden;
		background:
			radial-gradient(120% 90% at 100% 0%, rgb(221 242 71 / 0.16), transparent 55%),
			linear-gradient(160deg, rgb(221 242 71 / 0.1), rgb(221 242 71 / 0.02) 60%),
			var(--surface);
		box-shadow:
			0 0 0 1px rgb(221 242 71 / 0.22),
			inset 0 1px 0 rgb(221 242 71 / 0.18),
			0 18px 50px -20px rgb(221 242 71 / 0.28),
			0 0 40px rgb(221 242 71 / 0.06);
	}
	.hero-top {
		display: flex;
		align-items: center;
		flex-wrap: wrap;
		row-gap: var(--sp-2);
		gap: var(--sp-3);
	}
	.hero-top h2 {
		font-family: var(--font-body);
		font-size: var(--text-sm);
		font-weight: 500;
		letter-spacing: 0;
		color: var(--ink-muted);
	}
	.hero-chip {
		display: grid;
		place-items: center;
		width: 34px;
		height: 34px;
		border-radius: 10px;
		background: var(--lime);
		color: var(--on-accent);
	}
	.delta {
		display: inline-flex;
		white-space: nowrap;
		align-items: center;
		gap: 5px;
		margin-left: auto;
		padding: 4px 10px;
		border-radius: var(--r-pill);
		font-size: var(--text-xs);
		font-weight: 600;
		color: var(--ink-muted);
		background: var(--surface-sunk);
	}
	.delta.up {
		color: var(--owed);
		background: var(--owed-tint);
	}
	.delta.down {
		color: var(--owe);
		background: var(--owe-tint);
	}
	.hero-figure {
		margin-top: var(--sp-6);
		font-family: var(--font-display);
		font-size: 3.5rem;
		font-weight: 700;
		letter-spacing: -0.045em;
		line-height: 1;
	}
	.sign {
		color: var(--lime);
		margin-right: 2px;
	}
	/* smaller, dimmer cents keep the eye on the dollars */
	.cents {
		font-size: 0.5em;
		color: var(--ink-faint);
		letter-spacing: -0.02em;
	}
	.hero-note {
		margin-top: var(--sp-2);
		font-size: var(--text-sm);
		color: var(--ink-muted);
	}
	/* two supporting numbers, split by a hairline */
	.hero-stats {
		display: grid;
		grid-template-columns: 1fr 1fr;
		margin: var(--sp-6) 0 0;
		padding-top: var(--sp-5);
		border-top: 1px solid rgb(221 242 71 / 0.14);
	}
	.hero-stats div + div {
		padding-left: var(--sp-5);
		border-left: 1px solid rgb(221 242 71 / 0.14);
	}
	.hero-stats dt {
		font-size: var(--text-xs);
		color: var(--ink-muted);
	}
	.hero-stats dd {
		margin: 2px 0 0;
		font-family: var(--font-display);
		font-size: var(--text-xl);
		font-weight: 600;
		letter-spacing: -0.02em;
	}
	.hero-foot {
		display: flex;
		align-items: center;
		flex-wrap: wrap;
		gap: var(--sp-3);
		margin-top: auto;
		padding-top: var(--sp-6);
	}
	.stack {
		display: flex;
	}
	.stack :global(.avatar + .avatar) {
		margin-left: -8px;
	}
	.foot-text {
		font-size: var(--text-sm);
		color: var(--ink-muted);
	}
	.pill-link.on-lime {
		margin-left: auto;
		border-color: rgb(221 242 71 / 0.3);
		background: rgb(221 242 71 / 0.08);
		color: var(--lime);
	}
	.pill-link.on-lime:hover {
		border-color: var(--lime);
		color: var(--lime);
	}

	/* ---- stat tiles ---- */
	.tiles {
		display: grid;
		grid-template-columns: repeat(2, minmax(0, 1fr));
		gap: var(--sp-4);
	}

	/* ---- spending card ---- */
	.month-total {
		font-family: var(--font-display);
		font-size: var(--text-md);
		font-weight: 600;
		color: var(--ink);
		white-space: nowrap;
	}

	/* ---- who owes whom ---- */
	.ledger {
		list-style: none;
		margin: 0;
		padding: 0;
		display: grid;
	}
	.ledger li {
		display: grid;
		grid-template-columns: auto 1fr auto auto;
		align-items: center;
		gap: var(--sp-3);
		padding: var(--sp-3) 0;
	}
	.ledger li + li {
		border-top: 1px solid var(--line);
	}
	.who {
		color: var(--ink-muted);
		font-size: var(--text-sm);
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
	.pos {
		color: var(--owed);
	}
	.neg {
		color: var(--owe);
	}
	.quiet {
		font-size: var(--text-sm);
		color: var(--ink-muted);
	}
	.quiet a {
		color: var(--ink);
	}

	/* ---- week ---- */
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

	/* ---- groceries ---- */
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
		border-radius: 6px;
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
	.more {
		display: inline-block;
		margin-top: var(--sp-3);
		font-size: var(--text-sm);
		color: var(--ink-muted);
		text-underline-offset: 3px;
	}

	/* ---- recent expenses ---- */
	.expenses li {
		display: grid;
		grid-template-columns: auto 1fr auto;
		align-items: center;
		gap: var(--sp-3);
		padding: var(--sp-3) 0;
	}
	.exp-main {
		min-width: 0;
	}
	.exp-title {
		font-weight: 600;
		overflow: hidden;
		text-overflow: ellipsis;
		white-space: nowrap;
	}
	.exp-meta {
		font-size: var(--text-xs);
		color: var(--ink-muted);
	}
	.exp-right {
		display: grid;
		justify-items: end;
		gap: 4px;
	}
	.exp-amt {
		font-family: var(--font-display);
		font-weight: 600;
		font-size: var(--text-lg);
		line-height: 1.1;
	}
	/* small pill saying how the expense affects me */
	.status {
		padding: 2px 8px;
		border-radius: var(--r-pill);
		font-size: 11px;
		font-weight: 600;
		color: var(--ink-muted);
		background: var(--surface-sunk);
		white-space: nowrap;
	}
	.status.pos {
		color: var(--owed);
		background: var(--owed-tint);
	}
	.status.neg {
		color: var(--owe);
		background: var(--owe-tint);
	}

	/* ---- tablet ---- */
	@media (max-width: 1180px) {
		.overview,
		.split,
		.lower {
			grid-template-columns: 1fr;
		}
	}

	/* ---- phone ---- */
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
		.hero-figure {
			font-size: 2.75rem;
		}
		.delta {
			font-size: 11px;
			margin-left: 0; /* drops under the label on narrow screens */
		}
		.tiles {
			gap: var(--sp-3);
		}
		.week-head {
			flex-direction: column;
			gap: var(--sp-1);
		}
		.ledger li {
			grid-template-columns: auto 1fr auto;
		}
		.ledger :global(.btn) {
			grid-column: 2 / -1;
			justify-self: start;
		}
	}
	@media (max-width: 480px) {
		.tiles {
			grid-template-columns: 1fr;
		}
	}
</style>
