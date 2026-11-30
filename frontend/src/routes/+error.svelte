<!--
  +error.svelte
  Description: Shown for unknown pages (404) and unexpected errors, in the app's
               own style with a way back home.
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { page } from '$app/state';
	import { House } from '@lucide/svelte';
	import Button from '#lib/components/Button.svelte';

	let missing = $derived(page.status === 404);
</script>

<svelte:head><title>{missing ? 'Page not found' : 'Something went wrong'} · Roommate Manager</title></svelte:head>

<main class="wrap">
	<p class="code num">{page.status}</p>
	<h1>{missing ? "That page doesn't exist" : 'Something went wrong'}</h1>
	<p class="text">
		{missing
			? 'The link may be old or mistyped. Everything for your house is one tap away from home.'
			: 'Try again in a moment. If it keeps happening, refresh the page.'}
	</p>
	<Button href="/" icon={House}>Back to home</Button>
</main>

<style>
	.wrap {
		min-height: 100dvh;
		display: grid;
		place-content: center;
		justify-items: start;
		gap: var(--sp-4);
		max-width: 480px;
		margin: 0 auto;
		padding: var(--sp-8) var(--sp-4);
	}
	.code {
		font-family: var(--font-display);
		font-size: 5rem;
		font-weight: 700;
		line-height: 1;
		letter-spacing: -0.04em;
		color: var(--lavender);
	}
	h1 {
		font-size: var(--text-2xl);
		font-weight: 700;
		letter-spacing: -0.03em;
	}
	.text {
		color: var(--ink-muted);
		margin-bottom: var(--sp-2);
	}
</style>
