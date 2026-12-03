<!--
  +layout.svelte
  Description: Root layout. Loads fonts and global styles, and figures out who is
               logged in before any page renders.
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import '@fontsource/bricolage-grotesque/500.css';
	import '@fontsource/bricolage-grotesque/600.css';
	import '@fontsource/bricolage-grotesque/700.css';
	import '@fontsource-variable/inter';
	import '#lib/styles/tokens.css';
	import '#lib/styles/global.css';
	import favicon from '#lib/assets/favicon.svg';
	import { onMount } from 'svelte';
	import { session, loadSession } from '#lib/session.svelte.js';
	import { initSpotlight } from '#lib/spotlight.js';

	let { children } = $props();
	let failed = $state(false);

	onMount(() => {
		loadSession().catch(() => (failed = true));
		return initSpotlight();
	});
</script>

<svelte:head>
	<link rel="icon" href={favicon} />
	<title>Roommate Manager</title>
</svelte:head>

{#if failed}
	<div class="boot">
		<p>Can't reach the server right now.</p>
		<button onclick={() => location.reload()}>Try again</button>
	</div>
{:else if session.loaded}
	{@render children()}
{/if}

<style>
	.boot {
		min-height: 100dvh;
		display: grid;
		place-content: center;
		gap: var(--sp-4);
		justify-items: center;
		color: var(--ink-muted);
	}
	.boot button {
		height: 40px;
		padding: 0 var(--sp-5);
		border: 1px solid var(--line-strong);
		border-radius: var(--r-sm);
		background: var(--surface-sunk);
		color: var(--ink);
		cursor: pointer;
	}
</style>
