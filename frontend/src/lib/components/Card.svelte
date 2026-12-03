<!--
  Card.svelte
  Description: A raised surface for grouping content. Use sparingly — not
               everything needs to be a card.
  Inputs: title (optional heading), sub (optional one-line description),
          action (optional snippet beside the title), children
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	let { title = '', sub = '', action, children, ...rest } = $props();
</script>

<section class="card" {...rest}>
	{#if title || action}
		<header>
			<div>
				{#if title}<h2>{title}</h2>{/if}
				{#if sub}<p class="sub">{sub}</p>{/if}
			</div>
			{@render action?.()}
		</header>
	{/if}
	{@render children?.()}
</section>

<style>
	.card {
		min-width: 0;
		padding: var(--sp-6);
		border-radius: var(--r-lg);
		/* a barely-there vertical gradient + top highlight reads as a lit surface */
		background: linear-gradient(180deg, var(--surface-hi), var(--surface) 120px);
		box-shadow: var(--shadow-raised), var(--edge-hi);
	}
	header {
		display: flex;
		flex-wrap: wrap;
		align-items: flex-start;
		justify-content: space-between;
		gap: var(--sp-3);
		margin-bottom: var(--sp-5);
	}
	h2 {
		font-size: var(--text-md);
		font-weight: 600;
		letter-spacing: -0.01em;
	}
	.sub {
		margin-top: 2px;
		font-size: var(--text-xs);
		color: var(--ink-faint);
	}
</style>
