<!--
  EventForm.svelte
  Description: Add or edit a house event — guests, a party, quiet hours or other.
               An end time earlier than the start means it runs overnight.
  Inputs: event (null to add), defaultDate, onsaved(message), oncancel()
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { untrack } from 'svelte';
	import { Moon, UserRound, PartyPopper, Sparkles, Trash2 } from '@lucide/svelte';
	import Button from './Button.svelte';
	import Input from './Input.svelte';
	import Notice from './Notice.svelte';
	import { api } from '#lib/api.js';
	import { todayISO } from '#lib/format.js';

	let { event = null, defaultDate = null, onsaved, oncancel } = $props();

	const kinds = [
		{ value: 'guest', label: 'Guests', icon: UserRound },
		{ value: 'party', label: 'Party', icon: PartyPopper },
		{ value: 'quiet', label: 'Quiet hours', icon: Moon },
		{ value: 'other', label: 'Other', icon: Sparkles }
	];

	const start = untrack(() => ({
		id: event?.id,
		title: event?.title ?? '',
		kind: event?.kind ?? 'guest',
		date: event?.starts_at?.slice(0, 10) ?? defaultDate ?? todayISO(),
		from: event?.starts_at?.slice(11, 16) ?? '19:00',
		to: event?.ends_at?.slice(11, 16) ?? ''
	}));
	const editing = !!start.id;

	let title = $state(start.title);
	let kind = $state(start.kind);
	let date = $state(start.date);
	let from = $state(start.from);
	let to = $state(start.to);
	let errors = $state({});
	let formError = $state('');
	let busy = $state(false);
	let confirmDelete = $state(false);

	let overnight = $derived(to && from && to < from);

	async function save(e) {
		e.preventDefault();
		errors = {};
		formError = '';
		if (!title.trim()) errors.title = 'Give the event a name';
		if (!date) errors.date = 'Pick a date';
		if (!from) errors.start = 'Pick a start time';
		if (Object.keys(errors).length) return;

		busy = true;
		const body = { title, kind, date, start: from, end: to || null };
		try {
			if (editing) await api.put(`/events/${start.id}`, body);
			else await api.post('/events', body);
			onsaved?.(editing ? 'Event updated' : 'Event added');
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
			await api.del(`/events/${start.id}`);
			onsaved?.('Event deleted');
		} catch (err) {
			formError = err.message;
			busy = false;
		}
	}
</script>

<form class="form" onsubmit={save} novalidate>
	<fieldset>
		<legend>Type</legend>
		<div class="kinds">
			{#each kinds as k (k.value)}
				<button
					type="button"
					class="kind {k.value}"
					class:on={kind === k.value}
					aria-pressed={kind === k.value}
					onclick={() => (kind = k.value)}
				>
					<k.icon size={16} aria-hidden="true" />
					{k.label}
				</button>
			{/each}
		</div>
		{#if errors.kind}<p class="err">{errors.kind}</p>{/if}
	</fieldset>

	<Input
		label="What's happening"
		placeholder={kind === 'quiet' ? 'e.g. Finals week' : kind === 'party' ? 'e.g. Birthday party' : "e.g. Lea's sister visiting"}
		maxlength="80"
		bind:value={title}
		error={errors.title}
	/>

	<Input label="Date" type="date" bind:value={date} error={errors.date} />

	<div class="row">
		<Input label="Starts" type="time" bind:value={from} error={errors.start} />
		<Input
			label="Ends (optional)"
			type="time"
			bind:value={to}
			error={errors.end}
			hint={overnight ? 'Ends the next morning' : ''}
		/>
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
		<Button type="submit" disabled={busy}>{editing ? 'Save changes' : 'Add event'}</Button>
	</div>
</form>

<style>
	.form {
		display: grid;
		gap: var(--sp-5);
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
	.kinds {
		display: grid;
		grid-template-columns: repeat(4, minmax(0, 1fr));
		gap: var(--sp-2);
	}
	.kind {
		display: grid;
		justify-items: center;
		gap: 4px;
		padding: var(--sp-3) var(--sp-1);
		border: 1px solid var(--line-strong);
		border-radius: var(--r-sm);
		background: transparent;
		color: var(--ink-muted);
		font-size: var(--text-xs);
		font-weight: 600;
		cursor: pointer;
		transition: transform 120ms var(--ease);
	}
	.kind:hover {
		color: var(--ink);
	}
	.kind:active {
		transform: scale(0.97);
	}
	/* the selected type takes on that event's calendar color */
	.kind.on {
		color: var(--ink);
		border-color: var(--edge);
		background: var(--tint);
	}
	.guest {
		--edge: var(--lavender);
		--tint: var(--lavender-tint);
	}
	.party {
		--edge: var(--lavender);
		--tint: rgb(180 160 255 / 0.25);
	}
	.quiet {
		--edge: var(--peach);
		--tint: var(--peach-tint);
	}
	.other {
		--edge: var(--ink-muted);
		--tint: var(--surface-sunk);
	}
	.row {
		display: grid;
		grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
		gap: var(--sp-3);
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
</style>
