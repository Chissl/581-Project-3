<!--
  (app)/+layout.svelte
  Description: Wraps every signed-in page in the app shell. Sends people to /login
               if they're logged out, or /welcome if they haven't joined a household.
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { goto } from '$app/navigation';
	import { page } from '$app/state';
	import AppShell from '#lib/components/AppShell.svelte';
	import { session } from '#lib/session.svelte.js';

	let { children } = $props();

	$effect(() => {
		if (!session.user) goto('/login', { replaceState: true });
		else if (!session.household) goto('/welcome', { replaceState: true });
	});
</script>

{#if session.user && session.household}
	<AppShell household={session.household} roommates={session.household.members}>
		<!-- re-keying on the path replays the entrance animation for each page -->
		{#key page.url.pathname}
			<div class="page-enter">{@render children()}</div>
		{/key}
	</AppShell>
{/if}
