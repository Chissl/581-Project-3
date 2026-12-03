<!--
  StatTile.svelte
  Description: Compact dashboard tile: a tinted icon chip, a label, one big value
               and a short line of context. Links to the page with the details.
  Inputs: href, icon (lucide component), tint ('lime' | 'lavender' | 'sky' | 'peach'),
          label, value, sub, figure (optional snippet shown on the right, e.g. a ring)
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-12-03
-->
<script>
	let { href, icon: Icon, tint = 'lavender', label, value, sub = '', figure } = $props();
</script>

<a class="tile {tint}" {href}>
	<div class="body">
		<span class="chip" aria-hidden="true"><Icon size={17} strokeWidth={2} /></span>
		<span class="label">{label}</span>
		<span class="value num">{value}</span>
		{#if sub}<span class="sub">{sub}</span>{/if}
	</div>
	{#if figure}<div class="figure">{@render figure()}</div>{/if}
</a>

<style>
	.tile {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: var(--sp-3);
		min-width: 0;
		padding: var(--sp-5);
		border-radius: var(--r-lg);
		background: linear-gradient(180deg, var(--surface-hi), var(--surface));
		box-shadow: var(--shadow-raised), var(--edge-hi);
		color: inherit;
		text-decoration: none;
		transition: transform 160ms var(--ease);
	}
	/* tiles are links, so they answer the pointer */
	.tile:hover {
		transform: translateY(-2px);
		box-shadow: var(--shadow-lift), var(--edge-hi);
	}
	.tile:active {
		transform: translateY(0);
	}
	.body {
		display: grid;
		gap: 2px;
		min-width: 0;
	}
	.chip {
		display: grid;
		place-items: center;
		width: 34px;
		height: 34px;
		margin-bottom: var(--sp-3);
		border-radius: 10px;
		background: rgb(var(--tint-rgb) / 0.14);
		color: rgb(var(--tint-rgb));
		box-shadow: inset 0 0 0 1px rgb(var(--tint-rgb) / 0.22);
	}
	.label {
		font-size: var(--text-sm);
		color: var(--ink-muted);
	}
	.value {
		font-family: var(--font-display);
		font-size: 1.75rem;
		font-weight: 600;
		letter-spacing: -0.03em;
		line-height: 1.15;
		overflow: hidden;
		text-overflow: ellipsis;
		white-space: nowrap;
	}
	.sub {
		font-size: var(--text-xs);
		color: var(--ink-faint);
		overflow: hidden;
		text-overflow: ellipsis;
		white-space: nowrap;
	}
	.figure {
		flex: none;
	}
	.lime {
		--tint-rgb: 221 242 71;
	}
	.lavender {
		--tint-rgb: 180 160 255;
	}
	.sky {
		--tint-rgb: 140 207 221;
	}
	.peach {
		--tint-rgb: 245 179 138;
	}
</style>
