<!--
  chores/+page.svelte
  Description: Household chores grouped by when they're due. Filter by roommate,
               switch between to-do and done, tick to complete, click to edit.
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { onMount } from 'svelte';
	import { Plus, ListChecks, Check } from '@lucide/svelte';
	import Button from '#lib/components/Button.svelte';
	import Avatar from '#lib/components/Avatar.svelte';
	import Modal from '#lib/components/Modal.svelte';
	import EmptyState from '#lib/components/EmptyState.svelte';
	import Notice from '#lib/components/Notice.svelte';
	import Toast from '#lib/components/Toast.svelte';
	import ChoreForm from '#lib/components/ChoreForm.svelte';
	import { api } from '#lib/api.js';
	import { session } from '#lib/session.svelte.js';
	import { todayISO, addDays, dueLabel } from '#lib/format.js';

	let chores = $state(null);
	let loadError = $state('');
	let toast = $state('');
	let person = $state('all'); // 'all' or a user id
	let showDone = $state(false);
	let editing = $state(null);
	let dialogOpen = $state(false);

	let members = $derived(session.household?.members ?? []);
	let meId = $derived(session.user?.id);
	const nameOf = (id) => members.find((m) => m.id === id)?.name ?? 'Former roommate';
	const first = (id) => (id === meId ? 'You' : nameOf(id).split(' ')[0]);

	async function load() {
		try {
			chores = (await api.get('/chores')).chores;
			loadError = '';
		} catch (err) {
			loadError = err.message;
		}
	}
	onMount(load);

	function open(chore = null) {
		editing = chore;
		dialogOpen = true;
	}
	async function saved(message) {
		dialogOpen = false;
		toast = message;
		await load();
	}

	// flip it on screen right away, then tell the server (undo if that fails)
	async function toggle(chore) {
		chore.done = !chore.done;
		try {
			await api.post(`/chores/${chore.id}/done`, { done: chore.done });
			toast = chore.done ? `Nice, "${chore.title}" is done` : 'Marked as not done';
		} catch (err) {
			chore.done = !chore.done;
			loadError = err.message;
		}
	}

	let visible = $derived(
		(chores ?? []).filter((c) => (person === 'all' || c.assignee_id === person) && c.done === showDone)
	);

	let groups = $derived.by(() => {
		if (showDone) return visible.length ? [{ label: 'Done', items: [...visible].reverse() }] : [];
		const today = todayISO();
		const weekEnd = addDays(today, 6);
		const buckets = [
			{ label: 'Overdue', test: (d) => d < today, tone: 'late' },
			{ label: 'Today', test: (d) => d === today },
			{ label: 'This week', test: (d) => d > today && d <= weekEnd },
			{ label: 'Later', test: (d) => d > weekEnd }
		];
		return buckets
			.map((b) => ({ ...b, items: visible.filter((c) => b.test(c.due_on)) }))
			.filter((b) => b.items.length);
	});

	// count follows the roommate filter so "To do 2" matches what you see
	let openCount = $derived(
		(chores ?? []).filter((c) => !c.done && (person === 'all' || c.assignee_id === person)).length
	);
</script>

<svelte:head><title>Chores · Roommate Manager</title></svelte:head>

<header class="top">
	<h1 class="page-title">Chores</h1>
	<Button icon={Plus} onclick={() => open()}>Add chore</Button>
</header>

{#if loadError}
	<Notice>{loadError}</Notice>
{/if}

{#if chores === null && !loadError}
	<div class="skeleton" aria-busy="true" aria-label="Loading"></div>
{:else if chores && !chores.length}
	<EmptyState icon={ListChecks} title="No chores yet" text="Add the jobs that keep the house running and who's on each one.">
		<Button icon={Plus} onclick={() => open()}>Add the first chore</Button>
	</EmptyState>
{:else if chores}
	<div class="filters">
		<div class="people" role="group" aria-label="Show chores for">
			<button class="pill" class:on={person === 'all'} aria-pressed={person === 'all'} onclick={() => (person = 'all')}>
				Everyone
			</button>
			{#each members as m (m.id)}
				<button class="pill" class:on={person === m.id} aria-pressed={person === m.id} onclick={() => (person = m.id)}>
					<Avatar name={m.name} id={m.id} size={22} />
					{first(m.id)}
				</button>
			{/each}
		</div>
		<div class="status" role="tablist" aria-label="Status">
			<button role="tab" aria-selected={!showDone} class:on={!showDone} onclick={() => (showDone = false)}>
				To do <span class="count num">{openCount}</span>
			</button>
			<button role="tab" aria-selected={showDone} class:on={showDone} onclick={() => (showDone = true)}>Done</button>
		</div>
	</div>

	{#if !groups.length}
		<p class="clear">
			{#if showDone}Nothing marked done yet.
			{:else if person === 'all'}All caught up. Nothing left to do.
			{:else}{person === meId ? "You're" : `${first(person)}'s`} all caught up.{/if}
		</p>
	{/if}

	{#each groups as group (group.label)}
		<h2 class="group" class:late={group.tone === 'late'}>{group.label}</h2>
		<ul class="list">
			{#each group.items as chore (chore.id)}
				{@const due = dueLabel(chore.due_on)}
				<li class:done={chore.done}>
					<button
						class="check"
						class:on={chore.done}
						onclick={() => toggle(chore)}
						aria-label={chore.done ? `Mark "${chore.title}" not done` : `Mark "${chore.title}" done`}
					>
						{#if chore.done}<Check size={16} strokeWidth={3} />{/if}
					</button>
					<button class="body" onclick={() => open(chore)}>
						<span class="title">{chore.title}</span>
						<span class="due {chore.done ? '' : due.tone}">{due.text}</span>
					</button>
					<span class="who">
						<Avatar name={nameOf(chore.assignee_id)} id={chore.assignee_id} size={28} />
						<span class="who-name">{first(chore.assignee_id)}</span>
					</span>
				</li>
			{/each}
		</ul>
	{/each}
{/if}

<Modal bind:open={dialogOpen} title={editing ? 'Edit chore' : 'Add a chore'}>
	{#if dialogOpen}
		<ChoreForm {members} {meId} chore={editing} onsaved={saved} oncancel={() => (dialogOpen = false)} />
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

	.filters {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		justify-content: space-between;
		gap: var(--sp-4);
		margin-bottom: var(--sp-6);
	}
	.people {
		display: flex;
		flex-wrap: wrap;
		gap: var(--sp-2);
	}
	.pill {
		display: inline-flex;
		align-items: center;
		gap: var(--sp-2);
		height: 36px;
		padding: 0 var(--sp-4);
		border: 1px solid var(--line-strong);
		border-radius: var(--r-pill);
		background: transparent;
		color: var(--ink-muted);
		font-size: var(--text-sm);
		font-weight: 600;
		cursor: pointer;
	}
	.pill:has(:global(.avatar)) {
		padding-left: 6px;
	}
	.pill:hover {
		color: var(--ink);
	}
	.pill.on {
		background: var(--ink);
		border-color: var(--ink);
		color: var(--on-accent);
	}
	.status {
		display: flex;
		gap: 4px;
		padding: 4px;
		border-radius: var(--r-md);
		background: var(--surface);
		box-shadow: var(--shadow-raised);
	}
	.status button {
		display: inline-flex;
		align-items: center;
		gap: var(--sp-2);
		height: 32px;
		padding: 0 var(--sp-4);
		border: none;
		border-radius: var(--r-sm);
		background: transparent;
		color: var(--ink-muted);
		font-size: var(--text-sm);
		font-weight: 600;
		cursor: pointer;
	}
	.status button.on {
		background: var(--surface-sunk);
		color: var(--ink);
		box-shadow: 0 0 0 1px var(--line-strong);
	}
	.count {
		font-size: var(--text-xs);
		color: var(--ink-faint);
	}

	.clear {
		padding: var(--sp-6);
		border: 1.5px dashed var(--line);
		border-radius: var(--r-md);
		color: var(--ink-muted);
		text-align: center;
	}
	.group {
		font-family: var(--font-body);
		font-size: var(--text-sm);
		font-weight: 600;
		letter-spacing: 0;
		color: var(--ink-muted);
		margin: var(--sp-6) 0 var(--sp-2);
	}
	.group.late {
		color: var(--owe);
	}
	.list {
		list-style: none;
		margin: 0;
		padding: 0;
		border-radius: var(--r-md);
		background: var(--surface);
		box-shadow: var(--shadow-raised);
		overflow: hidden;
	}
	.list li {
		display: grid;
		grid-template-columns: auto 1fr auto;
		align-items: center;
		gap: var(--sp-4);
		padding: var(--sp-2) var(--sp-5);
	}
	.list li + li {
		border-top: 1px solid var(--line);
	}
	.check {
		display: grid;
		place-items: center;
		width: 28px;
		height: 28px;
		border: 2px solid var(--line-strong);
		border-radius: 50%;
		background: transparent;
		color: var(--on-accent);
		cursor: pointer;
		transition: transform 120ms var(--ease);
	}
	.check:hover {
		border-color: var(--sky);
	}
	.check:active {
		transform: scale(0.9);
	}
	.check.on {
		background: var(--sky);
		border-color: var(--sky);
	}
	.body {
		display: grid;
		min-width: 0;
		padding: var(--sp-2) 0;
		border: none;
		background: none;
		text-align: left;
		cursor: pointer;
	}
	.body:hover .title {
		text-decoration: underline;
		text-underline-offset: 3px;
	}
	.title {
		font-weight: 600;
		overflow: hidden;
		text-overflow: ellipsis;
		white-space: nowrap;
	}
	.done .title {
		color: var(--ink-faint);
		text-decoration: line-through;
	}
	.due {
		font-size: var(--text-xs);
		color: var(--ink-muted);
	}
	.due.late {
		color: var(--owe);
	}
	.due.soon {
		color: var(--lime);
	}
	.who {
		display: flex;
		align-items: center;
		gap: var(--sp-2);
		font-size: var(--text-sm);
		color: var(--ink-muted);
	}

	@media (max-width: 760px) {
		.filters {
			flex-direction: column;
			align-items: stretch;
		}
		.status button {
			flex: 1;
			justify-content: center;
		}
		.list li {
			gap: var(--sp-3);
			padding: var(--sp-2) var(--sp-4);
		}
		.who-name {
			display: none;
		}
	}
</style>
