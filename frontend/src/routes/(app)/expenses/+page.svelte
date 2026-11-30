<!--
  expenses/+page.svelte (Money)
  Description: Shared expenses — your balance, who owes whom with settle-up actions,
               and the full history of expenses and payments. Click any row to edit.
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { onMount } from 'svelte';
	import { Plus, Wallet, ArrowRight, HandCoins } from '@lucide/svelte';
	import Button from '#lib/components/Button.svelte';
	import Avatar from '#lib/components/Avatar.svelte';
	import Modal from '#lib/components/Modal.svelte';
	import EmptyState from '#lib/components/EmptyState.svelte';
	import Notice from '#lib/components/Notice.svelte';
	import Toast from '#lib/components/Toast.svelte';
	import ExpenseForm from '#lib/components/ExpenseForm.svelte';
	import SettleForm from '#lib/components/SettleForm.svelte';
	import { api } from '#lib/api.js';
	import { session } from '#lib/session.svelte.js';
	import { money, shortDate, monthLabel } from '#lib/format.js';

	let data = $state(null);
	let loadError = $state('');
	let toast = $state('');

	// which dialog is open: { kind: 'add' } | { kind: 'edit', expense } | { kind: 'settle', transfer } | { kind: 'payment', payment }
	let dialog = $state(null);
	let dialogOpen = $state(false);

	let members = $derived(session.household?.members ?? []);
	let meId = $derived(session.user?.id);

	const nameOf = (id) => members.find((m) => m.id === id)?.name ?? 'Former roommate';
	const first = (id) => (id === meId ? 'You' : nameOf(id).split(' ')[0]);
	const obj = (id) => (id === meId ? 'you' : first(id)); // "Lea paid you", not "Lea paid You"

	async function load() {
		try {
			data = await api.get('/expenses');
			loadError = '';
		} catch (err) {
			loadError = err.message;
		}
	}
	onMount(load);

	function open(next) {
		dialog = next;
		dialogOpen = true;
	}
	async function saved(message) {
		dialogOpen = false;
		toast = message;
		await load();
	}
	async function undoPayment(id) {
		try {
			await api.del(`/payments/${id}`);
			await saved('Payment removed');
		} catch (err) {
			loadError = err.message;
		}
	}

	// my transfers first, then everyone else's
	let mine = $derived(data?.transfers.filter((t) => t.from === meId || t.to === meId) ?? []);
	let others = $derived(data?.transfers.filter((t) => t.from !== meId && t.to !== meId) ?? []);

	// expenses + payments in one timeline, grouped by month
	let months = $derived.by(() => {
		if (!data) return [];
		const items = [
			...data.expenses.map((e) => ({ ...e, type: 'expense', day: e.spent_on })),
			...data.payments.map((p) => ({ ...p, type: 'payment', day: p.paid_on }))
		].sort((a, b) => (a.day === b.day ? b.id - a.id : a.day < b.day ? 1 : -1));
		const groups = [];
		for (const item of items) {
			const label = monthLabel(item.day);
			if (groups.at(-1)?.label !== label) groups.push({ label, items: [] });
			groups.at(-1).items.push(item);
		}
		return groups;
	});

	// how an expense affects me, e.g. "you lent $20.00"
	function myPart(e) {
		const share = e.splits.find((s) => s.user_id === meId)?.amount_cents ?? 0;
		if (e.paid_by === meId) {
			const lent = e.amount_cents - share;
			return lent > 0 ? { text: `you lent ${money(lent)}`, tone: 'pos' } : { text: 'just you', tone: '' };
		}
		return share > 0 ? { text: `you borrowed ${money(share)}`, tone: 'neg' } : { text: 'not involved', tone: '' };
	}

	const dialogTitle = $derived(
		{ add: 'Add an expense', edit: 'Edit expense', settle: 'Settle up', payment: 'Payment' }[dialog?.kind] ?? ''
	);
</script>

<svelte:head><title>Money · Roommate Manager</title></svelte:head>

<header class="top">
	<h1 class="page-title">Money</h1>
	<Button icon={Plus} onclick={() => open({ kind: 'add' })}>Add expense</Button>
</header>

{#if loadError}
	<Notice>{loadError}</Notice>
{:else if !data}
	<div class="skeleton" aria-busy="true" aria-label="Loading"></div>
{:else}
	<section class="summary" aria-labelledby="bal-h">
		<div class="net">
			<h2 id="bal-h" class="net-label">Your balance</h2>
			<p class="net-figure num" class:pos={data.my_balance > 0} class:neg={data.my_balance < 0}>
				{data.my_balance > 0 ? '+' : data.my_balance < 0 ? '−' : ''}{money(data.my_balance)}
			</p>
			<p class="net-note">
				{#if data.my_balance > 0}The house owes you overall.
				{:else if data.my_balance < 0}You owe the house overall.
				{:else}You're all square.{/if}
			</p>
		</div>

		<div class="transfers">
			<h2 class="sub-h">Who owes whom</h2>
			{#if !data.transfers.length}
				<p class="square">Everyone's square. Nothing to settle.</p>
			{:else}
				<ul>
					{#each [...mine, ...others] as t (`${t.from}-${t.to}`)}
						{@const involved = t.from === meId || t.to === meId}
						<li class:dim={!involved}>
							<div class="pair">
								<Avatar name={nameOf(t.from)} id={t.from} size={34} />
								<ArrowRight size={16} aria-hidden="true" />
								<Avatar name={nameOf(t.to)} id={t.to} size={34} />
							</div>
							<p class="who">
								{#if t.from === meId}You owe <strong>{first(t.to)}</strong>
								{:else if t.to === meId}<strong>{first(t.from)}</strong> owes you
								{:else}<strong>{first(t.from)}</strong> owes <strong>{first(t.to)}</strong>{/if}
							</p>
							<span class="amt num" class:pos={t.to === meId} class:neg={t.from === meId}>{money(t.cents)}</span>
							<Button
								size="sm"
								variant={t.from === meId ? 'primary' : 'ghost'}
								onclick={() => open({ kind: 'settle', transfer: t })}
							>
								{t.from === meId ? 'Settle up' : 'Mark paid'}
							</Button>
						</li>
					{/each}
				</ul>
			{/if}
		</div>
	</section>

	<section aria-labelledby="hist-h">
		<h2 id="hist-h" class="sub-h">History</h2>
		{#if !months.length}
			<EmptyState
				icon={Wallet}
				title="No expenses yet"
				text="Add rent, groceries or anything you've paid for the house and it'll be split for you."
			>
				<Button icon={Plus} onclick={() => open({ kind: 'add' })}>Add the first one</Button>
			</EmptyState>
		{:else}
			{#each months as month (month.label)}
				<h3 class="month">{month.label}</h3>
				<ul class="history">
					{#each month.items as item (`${item.type}-${item.id}`)}
						<li>
							{#if item.type === 'expense'}
								{@const part = myPart(item)}
								<button class="row" onclick={() => open({ kind: 'edit', expense: item })}>
									<span class="date num">{shortDate(item.day)}</span>
									<Avatar name={nameOf(item.paid_by)} id={item.paid_by} size={36} />
									<span class="main">
										<span class="title">{item.description}</span>
										<span class="meta">
											{first(item.paid_by)} paid<span class="m-split">, split {item.splits.length === 1 ? 'with 1 person' : `${item.splits.length} ways`}</span><span class="m-date">, {shortDate(item.day)}</span>
										</span>
									</span>
									<span class="figures">
										<span class="total num">{money(item.amount_cents)}</span>
										<span class="part num {part.tone}">{part.text}</span>
									</span>
								</button>
							{:else}
								<button class="row payment" onclick={() => open({ kind: 'payment', payment: item })}>
									<span class="date num">{shortDate(item.day)}</span>
									<span class="pay-icon"><HandCoins size={18} aria-hidden="true" /></span>
									<span class="main">
										<span class="title">{first(item.from_user)} paid {obj(item.to_user)}</span>
										<span class="meta">Settle-up payment<span class="m-date">, {shortDate(item.day)}</span></span>
									</span>
									<span class="figures">
										<span class="total num">{money(item.amount_cents)}</span>
									</span>
								</button>
							{/if}
						</li>
					{/each}
				</ul>
			{/each}
		{/if}
	</section>
{/if}

<Modal bind:open={dialogOpen} title={dialogTitle}>
	{#if dialogOpen && dialog}
		{#if dialog.kind === 'add' || dialog.kind === 'edit'}
			<ExpenseForm
				{members}
				{meId}
				expense={dialog.expense ?? null}
				onsaved={saved}
				oncancel={() => (dialogOpen = false)}
			/>
		{:else if dialog.kind === 'settle'}
			<SettleForm
				transfer={dialog.transfer}
				{nameOf}
				{meId}
				onsaved={saved}
				oncancel={() => (dialogOpen = false)}
			/>
		{:else if dialog.kind === 'payment'}
			<div class="pay-detail">
				<p>
					<strong>{first(dialog.payment.from_user)}</strong> paid
					<strong>{obj(dialog.payment.to_user)}</strong>
					<span class="num">{money(dialog.payment.amount_cents)}</span> on {shortDate(dialog.payment.paid_on)}.
				</p>
				<p class="hint">Removing it puts that amount back on the balance.</p>
				<div class="pay-actions">
					<Button variant="ghost" onclick={() => (dialogOpen = false)}>Keep it</Button>
					<Button variant="danger" onclick={() => undoPayment(dialog.payment.id)}>Remove payment</Button>
				</div>
			</div>
		{/if}
	{/if}
</Modal>

<Toast bind:message={toast} />

<style>
	.top {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: var(--sp-4);
		margin-bottom: var(--sp-8);
	}
	.top :global(.page-title) {
		margin: 0;
	}
	.skeleton {
		height: 220px;
		border-radius: var(--r-md);
		background: var(--surface);
		box-shadow: var(--shadow-raised);
	}

	/* summary */
	.summary {
		display: grid;
		grid-template-columns: minmax(260px, 340px) 1fr;
		gap: var(--sp-8);
		align-items: start;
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
	.sub-h {
		font-size: var(--text-lg);
		margin-bottom: var(--sp-4);
	}
	.square {
		padding: var(--sp-5);
		border-radius: var(--r-md);
		border: 1.5px dashed var(--line);
		color: var(--ink-muted);
	}
	.transfers ul {
		list-style: none;
		margin: 0;
		padding: 0;
		display: grid;
		gap: var(--sp-2);
	}
	.transfers li {
		display: grid;
		grid-template-columns: auto 1fr auto 104px;
		align-items: center;
		gap: var(--sp-4);
		padding: var(--sp-3) var(--sp-4);
		background: var(--surface);
		border-radius: var(--r-md);
		box-shadow: var(--shadow-raised);
	}
	.transfers li.dim {
		background: transparent;
	}
	.transfers li :global(.btn) {
		justify-self: end;
	}
	.pair {
		display: flex;
		align-items: center;
		gap: 4px;
		color: var(--ink-faint);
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

	/* history */
	.month {
		font-family: var(--font-body);
		font-size: var(--text-sm);
		font-weight: 600;
		letter-spacing: 0;
		color: var(--ink-muted);
		margin: var(--sp-6) 0 var(--sp-2);
	}
	.history {
		list-style: none;
		margin: 0;
		padding: 0;
		border-radius: var(--r-md);
		background: var(--surface);
		box-shadow: var(--shadow-raised);
		overflow: hidden;
	}
	.history li + li {
		border-top: 1px solid var(--line);
	}
	.row {
		width: 100%;
		display: grid;
		grid-template-columns: 52px auto 1fr auto;
		align-items: center;
		gap: var(--sp-4);
		padding: var(--sp-3) var(--sp-5);
		border: none;
		background: transparent;
		text-align: left;
		cursor: pointer;
	}
	.row:hover {
		background: var(--surface-sunk);
	}
	.row:focus-visible {
		box-shadow: inset 0 0 0 2px var(--lime);
	}
	.date {
		font-size: var(--text-sm);
		color: var(--ink-muted);
	}
	.m-date {
		display: none;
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
	.figures {
		display: grid;
		justify-items: end;
	}
	.total {
		font-family: var(--font-display);
		font-weight: 600;
		font-size: var(--text-lg);
	}
	.part {
		font-size: var(--text-xs);
		color: var(--ink-faint);
	}
	.pay-icon {
		display: grid;
		place-items: center;
		width: 36px;
		height: 36px;
		border-radius: 50%;
		background: var(--owed-tint);
		color: var(--owed);
	}
	.payment .total {
		color: var(--ink-muted);
	}

	.pay-detail {
		display: grid;
		gap: var(--sp-3);
	}
	.hint {
		font-size: var(--text-sm);
		color: var(--ink-muted);
	}
	.pay-actions {
		display: flex;
		justify-content: flex-end;
		gap: var(--sp-2);
		margin-top: var(--sp-3);
	}

	@media (max-width: 760px) {
		.summary {
			grid-template-columns: 1fr;
			gap: var(--sp-6);
			padding-bottom: var(--sp-8);
			margin-bottom: var(--sp-8);
		}
		.net-figure {
			font-size: var(--text-3xl);
		}
		.transfers li {
			grid-template-columns: 1fr auto;
			gap: var(--sp-3);
		}
		.pair {
			display: none; /* the sentence already says who */
		}
		.transfers li :global(.btn) {
			grid-column: 1 / -1;
			justify-self: stretch;
		}
		.row {
			grid-template-columns: auto 1fr auto;
			gap: var(--sp-3);
			padding: var(--sp-3) var(--sp-4);
		}
		.date {
			display: none;
		}
		.m-date {
			display: inline;
		}
		.m-split {
			display: none; /* keeps each row to one line on phones */
		}
	}
</style>
