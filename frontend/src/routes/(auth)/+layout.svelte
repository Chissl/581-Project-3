<!--
  (auth)/+layout.svelte
  Description: Split-screen frame for login, register and household setup. The left
               side shows what the app does; the right side holds the form.
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { goto } from '$app/navigation';
	import { page } from '$app/state';
	import { House, Check, Moon } from '@lucide/svelte';
	import { session } from '#lib/session.svelte.js';
	import AuthBackdrop from '#lib/components/AuthBackdrop.svelte';

	let { children } = $props();

	// already signed in? skip ahead to the right place
	$effect(() => {
		const onWelcome = page.url.pathname.startsWith('/welcome');
		if (session.user && session.household) goto('/', { replaceState: true });
		else if (session.user && !onWelcome) goto('/welcome', { replaceState: true });
		else if (!session.user && onWelcome) goto('/login', { replaceState: true });
	});
</script>

<div class="auth">
	<aside class="pitch" aria-hidden="true">
		<AuthBackdrop />
		<div class="brand">
			<span class="mark"><House size={28} strokeWidth={2.2} /></span>
			<span class="spot-text" data-spot data-text="Roommate Manager">Roommate Manager</span>
		</div>

		<div class="preview">
			<p class="headline spot-text" data-spot data-text="Rent, chores and groceries, settled between roommates.">
				Rent, chores and groceries, settled between roommates.
			</p>
			<div class="tiles">
				<div class="tile money">
					<span>You owe Ethan</span>
					<strong class="num">$12.50</strong>
				</div>
				<div class="tile chore">
					<Check size={14} strokeWidth={3} />
					<span>Trash out, Thursday</span>
				</div>
				<div class="tile quiet">
					<Moon size={14} />
					<span>Quiet hours from 10 pm</span>
				</div>
			</div>
		</div>
	</aside>

	<main class="form-side">
		<div class="mobile-brand">
			<span class="mark"><House size={18} strokeWidth={2.4} /></span>
			Roommate Manager
		</div>
		{#key page.url.pathname}
			<div class="form-wrap page-enter">
				{@render children()}
			</div>
		{/key}
	</main>
</div>

<style>
	.auth {
		min-height: 100dvh;
		display: grid;
		grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
		background: var(--shell);
	}

	.pitch {
		position: relative;
		display: flex;
		flex-direction: column;
		justify-content: space-between;
		padding: var(--sp-10);
		margin: 12px 0 12px 12px;
		border-radius: var(--r-canvas);
		overflow: hidden;
		/* the one place a gradient is allowed: a quiet lime→lavender glow */
		background:
			radial-gradient(120% 80% at 0% 100%, rgb(221 242 71 / 0.16), transparent 60%),
			radial-gradient(90% 70% at 100% 0%, rgb(180 160 255 / 0.18), transparent 60%),
			var(--canvas);
		box-shadow: inset 0 0 0 1px var(--shell-line);
	}
	/* keep the brand and headline above the drifting tiles */
	.brand,
	.preview {
		position: relative;
		z-index: 1;
	}
	/* darkens the corner behind the headline so it stays easy to read */
	.pitch::after {
		content: '';
		position: absolute;
		inset: 0;
		background:
			radial-gradient(85% 60% at 0% 100%, rgb(18 18 21 / 0.95), transparent 80%),
			radial-gradient(60% 26% at 0% 0%, rgb(18 18 21 / 0.96) 35%, transparent 90%);
		pointer-events: none;
	}
	.brand,
	.mobile-brand {
		display: flex;
		align-items: center;
		gap: var(--sp-3);
		font-family: var(--font-display);
		font-weight: 600;
		font-size: var(--text-lg);
		letter-spacing: -0.02em;
	}
	/* the desktop logo is the panel's anchor, so it gets more size */
	.brand {
		gap: var(--sp-4);
		font-size: 2rem;
		font-weight: 700;
		letter-spacing: -0.03em;
	}
	.brand .mark {
		width: 56px;
		height: 56px;
		border-radius: 16px;
	}
	.mark {
		display: grid;
		place-items: center;
		width: 40px;
		height: 40px;
		border-radius: var(--r-md);
		background: var(--lavender);
		color: var(--on-accent);
	}
	.headline {
		--spot-r: 85px; /* the big headline gets a wider glow */
		max-width: 16ch;
		font-family: var(--font-display);
		font-size: clamp(2.25rem, 3.6vw, 3.25rem);
		font-weight: 700;
		line-height: 1.05;
		letter-spacing: -0.035em;
		margin-bottom: var(--sp-8);
	}
	/* the one orchestrated moment: example tiles settle in on first load */
	.tile {
		animation: tile-in 420ms var(--ease) both;
	}
	.tile:nth-child(2) {
		animation-delay: 90ms;
	}
	.tile:nth-child(3) {
		animation-delay: 180ms;
	}
	@keyframes tile-in {
		from {
			opacity: 0;
			transform: translateX(-12px);
		}
	}
	.tiles {
		display: grid;
		gap: var(--sp-2);
		max-width: 340px;
	}
	.tile {
		display: flex;
		align-items: center;
		gap: var(--sp-2);
		padding: var(--sp-3) var(--sp-4);
		border-radius: var(--r-sm);
		font-size: var(--text-sm);
		font-weight: 600;
		border-left: 3px solid var(--edge);
	}
	.money {
		--edge: var(--owe);
		justify-content: space-between;
		background: var(--surface);
		color: var(--ink-muted);
	}
	.money strong {
		font-family: var(--font-display);
		font-size: var(--text-lg);
		color: var(--owe);
	}
	.chore {
		--edge: var(--sky);
		background: var(--sky-tint);
		color: var(--sky-ink);
		margin-left: var(--sp-8);
	}
	.quiet {
		--edge: var(--peach);
		background: var(--peach-tint);
		color: var(--peach-ink);
		margin-left: var(--sp-4);
	}

	.form-side {
		display: grid;
		align-content: center;
		justify-items: center;
		padding: var(--sp-10) var(--sp-6);
	}
	.mobile-brand {
		display: none;
	}
	/* the form sits on a raised card, same surface and hairline edge as app cards */
	.form-wrap {
		width: 100%;
		max-width: 460px;
		padding: var(--sp-10);
		border-radius: var(--r-lg);
		background: var(--surface);
		/* lavender glow that hugs the card edges, echoing the art panel */
		box-shadow:
			var(--shadow-lift),
			0 0 0 1px rgb(180 160 255 / 0.14),
			0 0 28px rgb(180 160 255 / 0.16),
			0 0 72px rgb(180 160 255 / 0.07);
	}

	@media (max-width: 860px) {
		.auth {
			grid-template-columns: 1fr;
		}
		.pitch {
			display: none;
		}
		.form-side {
			align-content: start;
			justify-items: stretch;
			gap: var(--sp-10);
			padding: var(--sp-8) var(--sp-4);
			background: none;
		}
		.mobile-brand {
			display: flex;
		}
		/* phones: no card, the form uses the full width */
		.form-wrap {
			max-width: none;
			padding: 0;
			background: none;
			box-shadow: none;
		}
	}
</style>
