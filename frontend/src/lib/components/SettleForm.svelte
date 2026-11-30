<!--
  SettleForm.svelte
  Description: Record a settle-up payment between two roommates (money changes
               hands outside the app; this just logs it so balances update).
  Inputs: transfer { from, to, cents }, nameOf(id), meId, onsaved(), oncancel()
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { untrack } from 'svelte';
	import { ArrowRight } from '@lucide/svelte';
	import Button from './Button.svelte';
	import Input from './Input.svelte';
	import Avatar from './Avatar.svelte';
	import Notice from './Notice.svelte';
	import { api } from '#lib/api.js';
	import { centsToInput } from '#lib/format.js';

	let { transfer, nameOf, meId, onsaved, oncancel } = $props();

	let amount = $state(untrack(() => centsToInput(transfer.cents)));
	let errors = $state({});
	let formError = $state('');
	let busy = $state(false);

	const label = (id) => (id === meId ? 'You' : nameOf(id).split(' ')[0]);

	async function save(e) {
		e.preventDefault();
		errors = {};
		formError = '';
		busy = true;
		try {
			await api.post('/payments', { from_user: transfer.from, to_user: transfer.to, amount: String(amount) });
			onsaved?.('Payment recorded');
		} catch (err) {
			if (err.field === 'amount') errors.amount = err.message;
			else formError = err.message;
		} finally {
			busy = false;
		}
	}
</script>

<form class="form" onsubmit={save} novalidate>
	<div class="who">
		<div class="person">
			<Avatar name={nameOf(transfer.from)} id={transfer.from} size={44} />
			<span>{label(transfer.from)}</span>
		</div>
		<ArrowRight size={22} aria-label="paid" />
		<div class="person">
			<Avatar name={nameOf(transfer.to)} id={transfer.to} size={44} />
			<span>{label(transfer.to)}</span>
		</div>
	</div>

	<div class="amount">
		<Input label="Amount paid" inputmode="decimal" bind:value={amount} error={errors.amount} />
		<span class="dollar" aria-hidden="true">$</span>
	</div>
	<p class="hint">Pay through Venmo, cash or whatever you use, then record it here so the balance clears.</p>

	{#if formError}<Notice>{formError}</Notice>{/if}

	<div class="actions">
		<Button variant="ghost" onclick={oncancel}>Cancel</Button>
		<Button type="submit" disabled={busy}>Record payment</Button>
	</div>
</form>

<style>
	.form {
		display: grid;
		gap: var(--sp-4);
	}
	.who {
		display: flex;
		align-items: center;
		justify-content: center;
		gap: var(--sp-6);
		padding: var(--sp-4);
		border-radius: var(--r-md);
		background: var(--surface-sunk);
		color: var(--ink-muted);
	}
	.person {
		display: grid;
		justify-items: center;
		gap: var(--sp-1);
		color: var(--ink);
		font-weight: 600;
		font-size: var(--text-sm);
	}
	.amount {
		position: relative;
	}
	.amount :global(input) {
		padding-left: 30px;
		font-variant-numeric: tabular-nums;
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
	.hint {
		font-size: var(--text-xs);
		color: var(--ink-faint);
	}
	.actions {
		display: flex;
		justify-content: flex-end;
		gap: var(--sp-2);
		margin-top: var(--sp-2);
	}
</style>
