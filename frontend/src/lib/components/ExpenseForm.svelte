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
		splitWith: expense ? expense.splits.map((s) => s.user_id) : members.map((m) => m.id)
	}));
	const editing = start.editing;
	let description = $state(start.description);
	let amount = $state(start.amount);
	let spentOn = $state(start.spentOn);
	let paidBy = $state(start.paidBy);
	let splitWith = $state(start.splitWith);

	let errors = $state({});
	let formError = $state('');
	let busy = $state(false);
	let confirmDelete = $state(false);

	// live preview of the per-person share (server does the real math)
	let preview = $derived.by(() => {
		const cents = Math.round(parseFloat(String(amount).replace(/[$,]/g, '')) * 100);
		if (!cents || cents < 0 || !splitWith.length) return '';
		const each = Math.floor(cents / splitWith.length);
		const extra = cents % splitWith.length ? ' (a cent more for some)' : '';
		return splitWith.length === 1
			? `One person covers all ${money(cents)}`
			: `${money(each)} each for ${splitWith.length} people${extra}`;
	});

	function toggle(id) {
		splitWith = splitWith.includes(id) ? splitWith.filter((x) => x !== id) : [...splitWith, id];
	}

	async function save(e) {
		e.preventDefault();
		errors = {};
		formError = '';
		if (!description.trim()) errors.description = 'Say what it was for';
		if (!String(amount).trim()) errors.amount = 'Enter an amount';
		if (!splitWith.length) errors.split_with = 'Pick at least one person to split with';
		if (Object.keys(errors).length) return;

		busy = true;
		const body = { description, amount: String(amount), spent_on: spentOn, paid_by: paidBy, split_with: splitWith };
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
		<legend>Split equally between</legend>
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
		{#if errors.split_with}
			<p class="err">{errors.split_with}</p>
		{:else if preview}
			<p class="preview num">{preview}</p>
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
