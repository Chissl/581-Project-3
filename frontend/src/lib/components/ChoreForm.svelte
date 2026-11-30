<!--
  ChoreForm.svelte
  Description: Add or edit a chore — what, who and when. Editing also offers delete.
  Inputs: members, meId, chore (null to add), onsaved(message), oncancel()
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { untrack } from 'svelte';
	import { Trash2 } from '@lucide/svelte';
	import Button from './Button.svelte';
	import Input from './Input.svelte';
	import Select from './Select.svelte';
	import Notice from './Notice.svelte';
	import { api } from '#lib/api.js';
	import { todayISO } from '#lib/format.js';

	let { members, meId, chore = null, defaultDate = null, onsaved, oncancel } = $props();

	// created fresh each time the dialog opens, so copying props once is intended
	const start = untrack(() => ({
		id: chore?.id,
		title: chore?.title ?? '',
		assignee: chore?.assignee_id ?? meId,
		due: chore?.due_on ?? defaultDate ?? todayISO()
	}));
	const editing = !!start.id;

	let title = $state(start.title);
	let assignee = $state(start.assignee);
	let due = $state(start.due);
	let errors = $state({});
	let formError = $state('');
	let busy = $state(false);
	let confirmDelete = $state(false);

	async function save(e) {
		e.preventDefault();
		errors = {};
		formError = '';
		if (!title.trim()) errors.title = 'Name the chore';
		if (!due) errors.due_on = 'Pick a due date';
		if (Object.keys(errors).length) return;

		busy = true;
		const body = { title, assignee_id: assignee, due_on: due };
		try {
			if (editing) await api.put(`/chores/${start.id}`, body);
			else await api.post('/chores', body);
			onsaved?.(editing ? 'Chore updated' : 'Chore added');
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
			await api.del(`/chores/${start.id}`);
			onsaved?.('Chore deleted');
		} catch (err) {
			formError = err.message;
			busy = false;
		}
	}
</script>

<form class="form" onsubmit={save} novalidate>
	<Input label="Chore" placeholder="e.g. Take out trash" maxlength="80" bind:value={title} error={errors.title} />
	<div class="row">
		<Select
			label="Who's doing it"
			bind:value={assignee}
			options={members.map((m) => ({ value: m.id, label: m.id === meId ? `${m.name} (you)` : m.name }))}
			error={errors.assignee_id}
		/>
		<Input label="Due" type="date" bind:value={due} error={errors.due_on} />
	</div>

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
		<Button type="submit" disabled={busy}>{editing ? 'Save changes' : 'Add chore'}</Button>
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
