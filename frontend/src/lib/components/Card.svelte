<!--
  Card.svelte
  Description: A raised white surface for grouping content. Use sparingly — not
               everything needs to be a card.
  Inputs: title (optional heading), action (optional snippet beside the title), children
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	let { title = '', action, children, ...rest } = $props();
</script>

<section class="card" {...rest}>
	{#if title || action}
		<header>
			{#if title}<h2>{title}</h2>{/if}
			{@render action?.()}
		</header>
	{/if}
	{@render children?.()}
</section>

<style>
	.card {
		background: var(--surface);
		border-radius: var(--r-md);
		box-shadow: var(--shadow-raised);
		padding: var(--sp-6);
	}
	header {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: var(--sp-3);
		margin-bottom: var(--sp-4);
	}
	h2 {
		font-size: var(--text-lg);
	}
</style>
