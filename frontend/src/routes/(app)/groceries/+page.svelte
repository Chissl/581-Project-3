<!--
  groceries/+page.svelte
  Description: The shared grocery list. Add items, tap to check them off as bought,
               remove mistakes, and clear the bought ones when you're done.
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { onMount } from 'svelte';
	import { Plus, ShoppingBasket, Check, X } from '@lucide/svelte';
	import Button from '#lib/components/Button.svelte';
	import EmptyState from '#lib/components/EmptyState.svelte';
	import Notice from '#lib/components/Notice.svelte';
	import Toast from '#lib/components/Toast.svelte';
	import { api } from '#lib/api.js';
	import { session } from '#lib/session.svelte.js';

	let items = $state(null);
	let loadError = $state('');
	let toast = $state('');
	let name = $state('');
	let addError = $state('');
	let adding = $state(false);
	let input;

	let members = $derived(session.household?.members ?? []);
	let meId = $derived(session.user?.id);
	const first = (id) =>
		id === meId ? 'you' : (members.find((m) => m.id === id)?.name.split(' ')[0] ?? 'someone');

	let toBuy = $derived((items ?? []).filter((i) => !i.bought));
	let bought = $derived((items ?? []).filter((i) => i.bought));

	async function load() {
		try {
			items = (await api.get('/groceries')).items;
			loadError = '';
		} catch (err) {
			loadError = err.message;
		}
	}
	onMount(load);

	async function add(e) {
		e.preventDefault();
		addError = '';
		if (!name.trim()) {
			addError = 'Type what you need';
			return;
		}
		adding = true;
		try {
			await api.post('/groceries', { name });
			name = '';
			await load();
			input?.focus(); // ready for the next item
		} catch (err) {
			addError = err.message;
		} finally {
			adding = false;
		}
	}

	async function toggle(item) {
		item.bought = !item.bought;
		try {
			await api.post(`/groceries/${item.id}/bought`, { bought: item.bought });
		} catch (err) {
			item.bought = !item.bought;
			loadError = err.message;
		}
	}

	async function remove(item) {
		items = items.filter((i) => i.id !== item.id);
		try {
			await api.del(`/groceries/${item.id}`);
			toast = `Removed ${item.name}`;
		} catch (err) {
			loadError = err.message;
			await load();
		}
	}

	// common things houses run out of; anything already on the list is hidden
	const STAPLES = [
		'Toilet paper',
		'Paper towels',
		'Dish soap',
		'Trash bags',
		'Laundry detergent',
		'Hand soap',
		'Sponges',
		'Milk',
		'Eggs',
		'Bread',
		'Coffee'
	];
	let suggestions = $derived(
		STAPLES.filter((s) => !toBuy.some((i) => i.name.toLowerCase() === s.toLowerCase())).slice(0, 8)
	);

	async function quickAdd(staple) {
		try {
			await api.post('/groceries', { name: staple });
			toast = `Added ${staple}`;
			await load();
		} catch (err) {
			addError = err.message;
		}
	}

	async function clearBought() {
		try {
			await api.del('/groceries/bought');
			toast = 'Cleared bought items';
			await load();
		} catch (err) {
			loadError = err.message;
		}
	}
</script>

<svelte:head><title>Groceries · Roommate Manager</title></svelte:head>

<header class="top">
	<h1 class="page-title">Groceries</h1>
	{#if items}<p class="sub num">{toBuy.length} to buy</p>{/if}
</header>

<!-- wide screens: list on the left, bought items in their own column -->
<div class="cols">
<div class="main-col">
<form class="adder" onsubmit={add} novalidate>
	<label for="new-item" class="sr-only">Add an item</label>
	<input
		id="new-item"
		bind:this={input}
		bind:value={name}
		placeholder="Add an item, e.g. oat milk"
		maxlength="60"
		autocomplete="off"
		class:invalid={!!addError}
		aria-invalid={!!addError}
		aria-describedby={addError ? 'add-err' : undefined}
	/>
	<Button type="submit" icon={Plus} disabled={adding}>Add</Button>
</form>
{#if addError}<p class="add-err" id="add-err">{addError}</p>{/if}

{#if loadError}
	<Notice>{loadError}</Notice>
{/if}

{#if items === null && !loadError}
	<div class="skeleton" aria-busy="true" aria-label="Loading"></div>
{:else if items && !items.length}
	<EmptyState
		icon={ShoppingBasket}
		title="The list is empty"
		text="Add what the house needs. Everyone sees the same list, so nothing gets bought twice."
	/>
{:else if items}
	{#if toBuy.length}
		<ul class="list">
			{#each toBuy as item (item.id)}
				<li>
					<button class="item" onclick={() => toggle(item)}>
						<span class="box" aria-hidden="true"></span>
						<span class="name">{item.name}</span>
						<span class="by">added by {first(item.added_by)}</span>
					</button>
					<button class="remove" onclick={() => remove(item)} aria-label="Remove {item.name}">
						<X size={16} />
					</button>
				</li>
			{/each}
		</ul>
	{:else}
		<p class="clear">Everything's bought. Add more above when you need it.</p>
	{/if}
{/if}
</div>

{#if items}
	<aside class="side-col" aria-label="Quick add and bought items">
		<section class="panel">
			<h2 class="panel-h">Running low?</h2>
			<p class="panel-sub">Tap a house staple to put it on the list.</p>
			{#if suggestions.length}
				<div class="staples">
					{#each suggestions as s (s)}
						<button class="staple" onclick={() => quickAdd(s)}>
							<Plus size={14} aria-hidden="true" />{s}
						</button>
					{/each}
				</div>
			{:else}
				<p class="side-empty">All the usual staples are already on the list.</p>
			{/if}
		</section>

		<section>
			<div class="bought-head">
				<h2 class="group">Bought</h2>
				{#if bought.length}
					<Button variant="ghost" size="sm" onclick={clearBought}>Clear bought</Button>
				{/if}
			</div>
			{#if bought.length}
				<ul class="list bought">
					{#each bought as item (item.id)}
						<li>
							<button class="item" onclick={() => toggle(item)} aria-label="Put {item.name} back on the list">
								<span class="box on" aria-hidden="true"><Check size={14} strokeWidth={3} /></span>
								<span class="name">{item.name}</span>
							</button>
							<button class="remove" onclick={() => remove(item)} aria-label="Remove {item.name}">
								<X size={16} />
							</button>
						</li>
					{/each}
				</ul>
			{:else}
				<p class="side-empty">Items you check off land here, so the list stays short.</p>
			{/if}
		</section>
	</aside>
{/if}
</div>

<Toast bind:message={toast} />

<style>
	.top {
		display: flex;
		align-items: baseline;
		gap: var(--sp-4);
		margin-bottom: var(--sp-6);
	}
	.top :global(.page-title) {
		margin: 0;
	}
	.sub {
		color: var(--ink-muted);
	}
	.skeleton {
		height: 220px;
		border-radius: var(--r-md);
		background: var(--surface);
		box-shadow: var(--shadow-raised);
	}

	.adder {
		display: flex;
		gap: var(--sp-2);
		max-width: 640px;
	}
	.adder input {
		flex: 1;
		min-width: 0;
		height: 46px;
		padding: 0 var(--sp-4);
		border: 1px solid var(--line);
		border-radius: var(--r-sm);
		background: var(--surface-sunk);
	}
	.adder input::placeholder {
		color: var(--ink-faint);
	}
	.adder input:hover {
		border-color: var(--line-strong);
	}
	.adder input:focus-visible {
		border-color: var(--lime);
	}
	.adder input.invalid {
		border-color: var(--owe);
	}
	.adder :global(.btn) {
		height: 46px;
	}
	.add-err {
		margin-top: 6px;
		font-size: var(--text-xs);
		color: var(--owe);
	}

	.list {
		list-style: none;
		margin: var(--sp-6) 0 0;
		padding: 0;
		max-width: 640px;
		border-radius: var(--r-md);
		background: var(--surface);
		box-shadow: var(--shadow-raised);
		overflow: hidden;
	}
	.list li {
		display: flex;
		align-items: center;
	}
	.list li + li {
		border-top: 1px solid var(--line);
	}
	.item {
		flex: 1;
		min-width: 0;
		display: flex;
		align-items: center;
		gap: var(--sp-3);
		padding: var(--sp-4) var(--sp-5);
		border: none;
		background: none;
		text-align: left;
		cursor: pointer;
	}
	.item:hover {
		background: var(--surface-sunk);
	}
	.item:focus-visible {
		box-shadow: inset 0 0 0 2px var(--lime);
	}
	.box {
		display: grid;
		place-items: center;
		flex: none;
		width: 22px;
		height: 22px;
		border: 2px solid var(--line-strong);
		border-radius: 6px;
		color: var(--on-accent);
	}
	.item:hover .box {
		border-color: var(--lime);
	}
	.box.on {
		background: var(--lime);
		border-color: var(--lime);
	}
	.name {
		flex: 1;
		min-width: 0;
		overflow: hidden;
		text-overflow: ellipsis;
		white-space: nowrap;
	}
	.by {
		font-size: var(--text-xs);
		color: var(--ink-faint);
	}
	.remove {
		display: grid;
		place-items: center;
		width: 44px;
		height: 44px;
		margin-right: var(--sp-2);
		border: none;
		border-radius: var(--r-sm);
		background: none;
		color: var(--ink-faint);
		cursor: pointer;
	}
	.remove:hover {
		color: var(--owe);
		background: var(--owe-tint);
	}
	.bought .name {
		color: var(--ink-faint);
		text-decoration: line-through;
	}

	.bought-head {
		display: flex;
		align-items: center;
		justify-content: space-between;
		max-width: 640px;
		margin-top: var(--sp-8);
	}

	.main-col {
		min-width: 0;
	}
	.side-col {
		display: grid;
		gap: var(--sp-2);
		max-width: 640px;
	}
	.panel {
		margin-top: var(--sp-8);
		padding: var(--sp-5);
		border-radius: var(--r-md);
		background: var(--surface);
		box-shadow: var(--shadow-raised);
	}
	.panel-h {
		font-size: var(--text-md);
	}
	.panel-sub {
		margin: 2px 0 var(--sp-4);
		font-size: var(--text-sm);
		color: var(--ink-muted);
	}
	.staples {
		display: flex;
		flex-wrap: wrap;
		gap: var(--sp-2);
	}
	.staple {
		display: inline-flex;
		align-items: center;
		gap: 6px;
		height: 34px;
		padding: 0 var(--sp-3);
		border: 1px solid var(--line-strong);
		border-radius: var(--r-pill);
		background: transparent;
		color: var(--ink-muted);
		font-size: var(--text-sm);
		font-weight: 600;
		cursor: pointer;
		transition: transform 120ms var(--ease);
	}
	.staple:hover {
		color: var(--ink);
		border-color: var(--lime);
	}
	.staple:hover :global(svg) {
		color: var(--lime);
	}
	.staple:active {
		transform: scale(0.96);
	}
	.side-empty {
		padding: var(--sp-4);
		border: 1.5px dashed var(--line);
		border-radius: var(--r-md);
		font-size: var(--text-sm);
		color: var(--ink-muted);
	}
	.panel .side-empty {
		padding: 0;
		border: none;
	}
	@media (min-width: 1100px) {
		.cols {
			display: grid;
			grid-template-columns: minmax(0, 640px) minmax(260px, 380px);
			gap: var(--sp-10);
			align-items: start;
		}
		.side-col .panel {
			margin-top: 0;
		}
	}
	.bought-head + .list {
		margin-top: var(--sp-2);
	}
	.group {
		font-family: var(--font-body);
		font-size: var(--text-sm);
		font-weight: 600;
		letter-spacing: 0;
		color: var(--ink-muted);
	}
	.clear {
		margin-top: var(--sp-6);
		max-width: 640px;
		padding: var(--sp-5);
		border: 1.5px dashed var(--line);
		border-radius: var(--r-md);
		color: var(--ink-muted);
	}

	@media (max-width: 760px) {
		.by {
			display: none;
		}
		.item {
			padding: var(--sp-4);
		}
	}
</style>
