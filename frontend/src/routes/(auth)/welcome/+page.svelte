<!--
  welcome/+page.svelte
  Description: After signing up, either start a new household or join one with
               the code a roommate shared.
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { Plus, KeyRound } from '@lucide/svelte';
	import Button from '#lib/components/Button.svelte';
	import Input from '#lib/components/Input.svelte';
	import Notice from '#lib/components/Notice.svelte';
	import { api } from '#lib/api.js';
	import { session, setHousehold, logout, firstName } from '#lib/session.svelte.js';

	let mode = $state('create');
	let name = $state('');
	let code = $state('');
	let errors = $state({});
	let formError = $state('');
	let busy = $state(false);

	function pick(next) {
		mode = next;
		errors = {};
		formError = '';
	}

	async function submit(e) {
		e.preventDefault();
		errors = {};
		formError = '';
		if (mode === 'create' && !name.trim()) errors.name = 'Give your household a name';
		if (mode === 'join' && !code.trim()) errors.code = 'Enter the code your roommate shared';
		if (Object.keys(errors).length) return;

		busy = true;
		try {
			const { household } =
				mode === 'create'
					? await api.post('/households', { name })
					: await api.post('/households/join', { code });
			setHousehold(household); // layout sends us to the dashboard
		} catch (err) {
			if (err.field) errors[err.field] = err.message;
			else formError = err.message;
		} finally {
			busy = false;
		}
	}
</script>

<svelte:head><title>Set up your household · Roommate Manager</title></svelte:head>

<h1
	class="auth-title spot-text"
	data-spot
	data-text="Hi {firstName(session.user?.name)}, where do you live?"
>
	Hi {firstName(session.user?.name)}, where do you live?
</h1>
<p class="auth-sub">Start a household for your place, or join the one your roommates made.</p>

<div class="switcher" role="tablist" aria-label="Household setup">
	<button
		role="tab"
		aria-selected={mode === 'create'}
		class:on={mode === 'create'}
		onclick={() => pick('create')}
	>
		<Plus size={16} aria-hidden="true" /> Start one
	</button>
	<button
		role="tab"
		aria-selected={mode === 'join'}
		class:on={mode === 'join'}
		onclick={() => pick('join')}
	>
		<KeyRound size={16} aria-hidden="true" /> Join with a code
	</button>
</div>

<form class="auth-form" onsubmit={submit} novalidate>
	{#if mode === 'create'}
		<Input
			label="Household name"
			placeholder="e.g. 1420 Ohio St."
			hint="Your address or a nickname works. You'll get a code to share."
			bind:value={name}
			error={errors.name}
		/>
	{:else}
		<Input
			label="Join code"
			placeholder="K7Q-2MX"
			autocomplete="off"
			hint="Ask a roommate. It's on their household panel."
			bind:value={code}
			error={errors.code}
		/>
	{/if}
	{#if formError}<Notice>{formError}</Notice>{/if}
	<Button type="submit" disabled={busy} data-spot>
		{#if busy}Working…{:else if mode === 'create'}Create household{:else}Join household{/if}
	</Button>
</form>

<p class="auth-switch">
	Not {firstName(session.user?.name)}? <button class="link" onclick={logout}>Log out</button>
</p>

<style>
	.switcher {
		display: grid;
		grid-template-columns: 1fr 1fr;
		gap: 4px;
		padding: 4px;
		margin-bottom: var(--sp-6);
		border-radius: var(--r-md);
		background: var(--surface);
		box-shadow: var(--shadow-raised);
	}
	.switcher button {
		display: flex;
		align-items: center;
		justify-content: center;
		gap: var(--sp-2);
		height: 40px;
		border: none;
		border-radius: var(--r-sm);
		background: transparent;
		color: var(--ink-muted);
		font-weight: 600;
		font-size: var(--text-sm);
		cursor: pointer;
	}
	.switcher button:hover:not(.on) {
		color: var(--ink);
		background: var(--surface-sunk);
	}
	.switcher .on {
		background: var(--surface-sunk);
		color: var(--ink);
		box-shadow: 0 0 0 1px var(--line-strong);
	}
	.link {
		border: none;
		background: none;
		padding: 0;
		color: var(--ink);
		font-weight: 600;
		text-decoration: underline;
		text-underline-offset: 3px;
		cursor: pointer;
	}
</style>
