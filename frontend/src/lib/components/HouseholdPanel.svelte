<!--
  HouseholdPanel.svelte
  Description: Contents of the household dialog — who lives here, the join code
               to invite more roommates, and log out.
  Inputs: household ({ name, join_code, members })
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { Copy, Check, LogOut } from '@lucide/svelte';
	import { goto } from '$app/navigation';
	import Avatar from './Avatar.svelte';
	import Button from './Button.svelte';
	import { session, logout } from '#lib/session.svelte.js';

	let { household } = $props();
	let copied = $state(false);

	async function copyCode() {
		try {
			await navigator.clipboard.writeText(household.join_code);
			copied = true;
			setTimeout(() => (copied = false), 1800);
		} catch {
			// clipboard can be blocked; the code is still on screen to read out
		}
	}

	async function doLogout() {
		await logout();
		goto('/login', { replaceState: true });
	}
</script>

<div class="panel">
	<section class="invite">
		<p class="label">Invite roommates with this code</p>
		<div class="code-row">
			<span class="code num">{household.join_code}</span>
			<Button variant="secondary" size="sm" icon={copied ? Check : Copy} onclick={copyCode}>
				{copied ? 'Copied' : 'Copy'}
			</Button>
		</div>
		<p class="hint">They sign up, pick "Join with a code" and enter it.</p>
	</section>

	<section>
		<p class="label">{household.members.length} living here</p>
		<ul class="members">
			{#each household.members as m (m.id)}
				<li>
					<Avatar name={m.name} id={m.id} size={36} />
					<div>
						<p class="name">{m.name}{m.id === session.user?.id ? ' (you)' : ''}</p>
						<p class="email">{m.email}</p>
					</div>
				</li>
			{/each}
		</ul>
	</section>

	<Button variant="ghost" icon={LogOut} onclick={doLogout}>Log out</Button>
</div>

<style>
	.panel {
		display: grid;
		gap: var(--sp-6);
	}
	.label {
		font-size: var(--text-sm);
		color: var(--ink-muted);
		margin-bottom: var(--sp-2);
	}
	.invite {
		padding: var(--sp-4);
		border-radius: var(--r-md);
		background: var(--surface-sunk);
		box-shadow: 0 0 0 1px var(--line);
	}
	.code-row {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: var(--sp-3);
	}
	.code {
		font-family: var(--font-display);
		font-size: var(--text-2xl);
		font-weight: 700;
		letter-spacing: 0.04em;
		color: var(--lime);
	}
	.hint {
		margin-top: var(--sp-2);
		font-size: var(--text-xs);
		color: var(--ink-faint);
	}
	.members {
		list-style: none;
		margin: 0;
		padding: 0;
		display: grid;
		gap: var(--sp-3);
	}
	.members li {
		display: flex;
		align-items: center;
		gap: var(--sp-3);
	}
	.name {
		font-weight: 600;
		line-height: 1.3;
	}
	.email {
		font-size: var(--text-xs);
		color: var(--ink-muted);
	}
</style>
