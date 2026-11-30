<!--
  Avatar.svelte
  Description: Round initials badge for a roommate. Color is picked from the
               person's id so it stays the same everywhere.
  Inputs: name, id (number), size (px), ring (adds an outline for stacking)
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	let { name, id = 0, size = 36, ring = false } = $props();

	const palettes = [
		['var(--lime)', 'var(--on-accent)'],
		['var(--lavender)', 'var(--on-accent)'],
		['var(--sky)', 'var(--on-accent)'],
		['var(--peach)', 'var(--on-accent)']
	];

	let initials = $derived(
		name
			.split(/\s+/)
			.map((p) => p[0])
			.join('')
			.slice(0, 2)
			.toUpperCase()
	);
	let [bg, fg] = $derived(palettes[id % palettes.length]);
</script>

<span
	class="avatar"
	class:ring
	style:width="{size}px"
	style:height="{size}px"
	style:font-size="{Math.round(size * 0.38)}px"
	style:background={bg}
	style:color={fg}
	title={name}
>
	<span aria-hidden="true">{initials}</span>
	<span class="sr-only">{name}</span>
</span>

<style>
	.avatar {
		display: inline-grid;
		place-items: center;
		flex: none;
		border-radius: 50%;
		font-family: var(--font-display);
		font-weight: 600;
		letter-spacing: -0.01em;
	}
	.ring {
		box-shadow: 0 0 0 2px var(--canvas);
	}
</style>
