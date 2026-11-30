<!--
  ExpenseForm.svelte
  Description: Add or edit a shared expense. Splits equally between the roommates
               you tick, and previews each person's share as you type.
  Inputs: members, meId, expense (null to add, an existing expense to edit),
          onsaved(), oncancel()
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { Check, Trash2 } from '@lucide/svelte';
	import Button from './Button.svelte';
	import Input from './Input.svelte';
	import Select from './Select.svelte';
	import Avatar from './Avatar.svelte';
	import Notice from './Notice.svelte';
	import { api } from '#lib/api.js';
	import { money, centsToInput, todayISO } from '#lib/format.js';

	import { untrack } from 'svelte';

	let { members, meId, expense = null, onsaved, oncancel } = $props();

	// the form is created fresh each time the dialog opens, so copying props once is intended
	const start = untrack(() => ({
		editing: !!expense,
		id: expense?.id,
		description: expense?.description ?? '',
		amount: expense ? centsToInput(expense.amount_cents) : '',
		spentOn: expense?.spent_on ?? todayISO(),
		paidBy: expense?.paid_by ?? meId,
		splitWith: expense ? expense.splits.map((s) => s.user_id) : members.map((m) => m.id),
		// an existing expense with uneven shares opens in custom mode
		mode:
			expense && Math.max(...expense.splits.map((s) => s.amount_cents)) - Math.min(...expense.splits.map((s) => s.amount_cents)) > 1
				? 'custom'
				: 'equal',
		custom: Object.fromEntries((expense?.splits ?? []).map((s) => [s.user_id, centsToInput(s.amount_cents)]))
	}));
	const editing = start.editing;
	let description = $state(start.description);
	let amount = $state(start.amount);
	let spentOn = $state(start.spentOn);
	let paidBy = $state(start.paidBy);
	let splitWith = $state(start.splitWith);
	let mode = $state(start.mode);
	let custom = $state(start.custom);

	let errors = $state({});
	let formError = $state('');
	let busy = $state(false);
	let confirmDelete = $state(false);

	const toCents = (v) => Math.round(parseFloat(String(v ?? '').replace(/[$,]/g, '')) * 100) || 0;
	let totalCents = $derived(toCents(amount));
	// how much of the total the custom shares still need to cover
	let remaining = $derived(totalCents - members.reduce((sum, m) => sum + toCents(custom[m.id]), 0));

	// live preview of the per-person share (server does the real math)
	let preview = $derived.by(() => {
		const cents = totalCents;
		if (!cents || cents < 0 || !splitWith.length) return '';
		const each = Math.floor(cents / splitWith.length);
		const extra = cents % splitWith.length ? ' (a cent more for some)' : '';
		return splitWith.length === 1
			? `One person covers all ${money(cents)}`
			: `${money(each)} each for ${splitWith.length} people${extra}`;
	});

	function toggle(id) {
		errors.split_with = '';
		splitWith = splitWith.includes(id) ? splitWith.filter((x) => x !== id) : [...splitWith, id];
	}

	async function save(e) {
		e.preventDefault();
		errors = {};
		formError = '';
		if (!description.trim()) errors.description = 'Say what it was for';
		if (!String(amount).trim()) errors.amount = 'Enter an amount';
		if (mode === 'equal' && !splitWith.length) errors.split_with = 'Pick at least one person to split with';
		if (mode === 'custom' && totalCents && remaining !== 0)
			errors.split_with = remaining > 0 ? `${money(remaining)} still needs a person` : `Shares are ${money(remaining)} over the total`;
		if (Object.keys(errors).length) return;

		busy = true;
		const body = { description, amount: String(amount), spent_on: spentOn, paid_by: paidBy, split_with: splitWith };
		if (mode === 'custom') body.custom = Object.fromEntries(members.map((m) => [m.id, String(custom[m.id] ?? '')]));
		try {
			if (editing) await api.put(`/expenses/${start.id}`, body);
			else await api.post('/expenses', body);
			onsaved?.(editing ? 'Expense updated' : 'Expense added');
		} catch (err) {
			if (err.field) errors[err.field] = err.message;
			else formError = err.message;
		} finally {
			busy = false;
		}
	}

	async function remove() {
		busy = true;
		try {
			await api.del(`/expenses/${start.id}`);
			onsaved?.('Expense deleted');
		} catch (err) {
			formError = err.message;
			busy = false;
		}
	}
</script>

<form class="form" onsubmit={save} novalidate>
	<Input
		label="What was it for?"
		placeholder="e.g. Costco run"
		maxlength="80"
		bind:value={description}
		error={errors.description}
	/>

	<div class="row">
		<div class="amount">
			<Input
				label="Amount"
				inputmode="decimal"
				placeholder="0.00"
				bind:value={amount}
				error={errors.amount}
			/>
			<span class="dollar" aria-hidden="true">$</span>
		</div>
		<Input label="Date" type="date" bind:value={spentOn} error={errors.spent_on} />
	</div>

	<Select
		label="Paid by"
		bind:value={paidBy}
		options={members.map((m) => ({ value: m.id, label: m.id === meId ? `${m.name} (you)` : m.name }))}
		error={errors.paid_by}
	/>

	<fieldset>
		<div class="split-head">
			<legend>Split</legend>
			<div class="modes" role="group" aria-label="How to split">
				<button type="button" class:on={mode === 'equal'} aria-pressed={mode === 'equal'} onclick={() => (mode = 'equal')}>
					Equally
				</button>
				<button type="button" class:on={mode === 'custom'} aria-pressed={mode === 'custom'} onclick={() => (mode = 'custom')}>
					Custom amounts
				</button>
			</div>
		</div>

		{#if mode === 'equal'}
			<div class="chips">
				{#each members as m (m.id)}
					{@const on = splitWith.includes(m.id)}
					<button type="button" class="chip" class:on aria-pressed={on} onclick={() => toggle(m.id)}>
						<Avatar name={m.name} id={m.id} size={24} />
						{m.id === meId ? 'You' : m.name.split(' ')[0]}
						{#if on}<Check size={14} strokeWidth={3} aria-hidden="true" />{/if}
					</button>
				{/each}
			</div>
		{:else}
			<ul class="shares">
				{#each members as m (m.id)}
					<li>
						<label for="share-{m.id}">
							<Avatar name={m.name} id={m.id} size={24} />
							{m.id === meId ? 'You' : m.name.split(' ')[0]}
						</label>
						<span class="share-input">
							<span aria-hidden="true">$</span>
							<input
								id="share-{m.id}"
								inputmode="decimal"
								placeholder="0.00"
								bind:value={custom[m.id]}
								oninput={() => (errors.split_with = '')}
							/>
						</span>
					</li>
				{/each}
			</ul>
		{/if}

		{#if errors.split_with}
			<p class="err">{errors.split_with}</p>
		{:else if mode === 'equal' && preview}
			<p class="preview num">{preview}</p>
		{:else if mode === 'custom' && totalCents}
			<p class="preview num" class:ok={remaining === 0} class:over={remaining < 0}>
				{#if remaining === 0}All {money(totalCents)} assigned
				{:else if remaining > 0}{money(remaining)} left to assign
				{:else}{money(remaining)} over the total{/if}
			</p>
		{/if}
	</fieldset>

	{#if formError}<Notice>{formError}</Notice>{/if}

	<div class="actions">
		{#if editing}
			{#if confirmDelete}
				<Button variant="danger" icon={Trash2} disabled={busy} onclick={remove}>Yes, delete it</Button>
			{:else}
				<Button variant="ghost" icon={Trash2} onclick={() => (confirmDelete = true)}>Delete</Button>
			{/if}
		{/if}
		<span class="spacer"></span>
		<Button variant="ghost" onclick={oncancel}>Cancel</Button>
		<Button type="submit" disabled={busy}>{editing ? 'Save changes' : 'Add expense'}</Button>
	</div>
</form>

<style>
	.form {
		display: grid;
		gap: var(--sp-5);
	}
	.row {
		display: grid;
		grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
		gap: var(--sp-3);
	}
	/* $ sits inside the amount box */
	.amount {
		position: relative;
	}
	.amount :global(input) {
		padding-left: 30px;
	}
	.dollar {
		position: absolute;
		left: 14px;
		top: 28px; /* label height */
		height: 46px;
		display: flex;
		align-items: center;
		color: var(--ink-muted);
		font-weight: 600;
	}
	fieldset {
		border: none;
		margin: 0;
		padding: 0;
		min-width: 0;
	}
	legend {
		padding: 0;
		margin-bottom: 6px;
		font-size: var(--text-sm);
		font-weight: 550;
	}
	.chips {
		display: flex;
		flex-wrap: wrap;
		gap: var(--sp-2);
	}
	.chip {
		display: inline-flex;
		align-items: center;
		gap: var(--sp-2);
		height: 36px;
		padding: 0 var(--sp-3) 0 6px;
		border: 1px solid var(--line-strong);
		border-radius: var(--r-pill);
		background: transparent;
		color: var(--ink-muted);
		font-size: var(--text-sm);
		font-weight: 600;
		cursor: pointer;
		transition: transform 120ms var(--ease);
	}
	.chip:hover {
		color: var(--ink);
	}
	.chip:active {
		transform: scale(0.97);
	}
	.chip.on {
		border-color: var(--lime);
		color: var(--ink);
		background: rgb(221 242 71 / 0.08);
	}
	.chip :global(svg) {
		color: var(--lime);
	}
	.preview {
		margin-top: var(--sp-2);
		font-size: var(--text-sm);
		color: var(--ink-muted);
	}
	.preview.ok {
		color: var(--owed);
	}
	.preview.over {
		color: var(--owe);
	}
	.split-head {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: var(--sp-3);
		margin-bottom: var(--sp-2);
	}
	.split-head legend {
		float: left; /* lets the legend sit in a flex row */
		margin: 0;
	}
	.modes {
		display: flex;
		gap: 2px;
		padding: 3px;
		border-radius: var(--r-sm);
		background: var(--surface-sunk);
	}
	.modes button {
		height: 28px;
		padding: 0 var(--sp-3);
		border: none;
		border-radius: 4px;
		background: none;
		color: var(--ink-muted);
		font-size: var(--text-xs);
		font-weight: 600;
		cursor: pointer;
	}
	.modes button:hover {
		color: var(--ink);
	}
	.modes button.on {
		background: var(--surface);
		color: var(--ink);
		box-shadow: 0 0 0 1px var(--line-strong);
	}
	.shares {
		list-style: none;
		margin: 0;
		padding: 0;
		display: grid;
		gap: var(--sp-2);
	}
	.shares li {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: var(--sp-3);
	}
	.shares label {
		display: flex;
		align-items: center;
		gap: var(--sp-2);
		font-size: var(--text-sm);
		font-weight: 600;
	}
	.share-input {
		display: flex;
		align-items: center;
		gap: 6px;
		width: 140px;
		height: 40px;
		padding: 0 var(--sp-3);
		border: 1px solid var(--line);
		border-radius: var(--r-sm);
		background: var(--surface-sunk);
		color: var(--ink-muted);
	}
	.share-input:focus-within {
		border-color: var(--lime);
	}
	.share-input input {
		flex: 1;
		min-width: 0;
		border: none;
		background: none;
		color: var(--ink);
		font-variant-numeric: tabular-nums;
		text-align: right;
		outline: none;
	}
	.share-input input:focus-visible {
		box-shadow: none; /* the wrapper shows focus instead */
	}
	.err {
		margin-top: var(--sp-2);
		font-size: var(--text-xs);
		color: var(--owe);
	}
	.actions {
		display: flex;
		flex-wrap: wrap;
		gap: var(--sp-2);
		margin-top: var(--sp-2);
	}
	.spacer {
		flex: 1;
	}
	@media (max-width: 480px) {
		.row {
			grid-template-columns: 1fr;
		}
	}
</style>
