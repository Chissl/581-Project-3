<!--
  AppShell.svelte
  Description: Dark navigation rail (desktop) / bottom tab bar (phone) wrapped
               around the light content canvas.
  Inputs: household, roommates, children (page content)
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-11-30
-->
<script>
	import { page } from '$app/state';
	import { House, Wallet, ListChecks, ShoppingBasket, CalendarDays, Users } from '@lucide/svelte';
	import Avatar from './Avatar.svelte';
	import Modal from './Modal.svelte';
	import HouseholdPanel from './HouseholdPanel.svelte';

	let { household, roommates = [], children } = $props();
	let houseOpen = $state(false);

	const links = [
		{ href: '/', label: 'Home', icon: House },
		{ href: '/expenses', label: 'Money', icon: Wallet },
		{ href: '/chores', label: 'Chores', icon: ListChecks },
		{ href: '/groceries', label: 'Groceries', icon: ShoppingBasket },
		{ href: '/calendar', label: 'Calendar', icon: CalendarDays }
	];

	const isActive = (href) =>
		href === '/' ? page.url.pathname === '/' : page.url.pathname.startsWith(href);
</script>

<a class="skip" href="#main">Skip to content</a>

<div class="shell">
	<nav class="rail" aria-label="Main">
		<a class="mark" href="/" aria-label="Roommate Manager home">
			<House size={22} strokeWidth={2.4} />
		</a>

		<ul>
			{#each links as link}
				<li>
					<a href={link.href} class="nav-link" aria-current={isActive(link.href) ? 'page' : undefined}>
						<link.icon size={21} aria-hidden="true" />
						<span class="label">{link.label}</span>
					</a>
				</li>
			{/each}
			<!-- phones only: the rail's roommate stack is hidden there -->
			<li class="house-tab">
				<button class="nav-link" onclick={() => (houseOpen = true)}>
					<Users size={21} aria-hidden="true" />
					<span class="label">House</span>
				</button>
			</li>
		</ul>

		<div class="house">
			<span class="divider"></span>
			<button
				class="people"
				onclick={() => (houseOpen = true)}
				aria-label="{household.name}: roommates and invite code"
			>
				{#each roommates.slice(0, 5) as r (r.id)}
					<Avatar name={r.name} id={r.id} size={38} />
				{/each}
			</button>
		</div>
	</nav>

	<main class="canvas" id="main" tabindex="-1">
		{@render children?.()}
	</main>
</div>

<Modal bind:open={houseOpen} title={household.name}>
	<HouseholdPanel {household} />
</Modal>

<style>
	/* hidden until a keyboard user tabs to it */
	.skip {
		position: fixed;
		top: 8px;
		left: 8px;
		z-index: 100;
		padding: var(--sp-2) var(--sp-4);
		border-radius: var(--r-sm);
		background: var(--lime);
		color: var(--on-accent);
		font-weight: 600;
		text-decoration: none;
		transform: translateY(-150%);
	}
	.skip:focus-visible {
		transform: none;
	}
	.canvas:focus {
		outline: none;
	}
	.shell {
		min-height: 100dvh;
		display: grid;
		grid-template-columns: 88px 1fr;
		gap: 12px;
		padding: 12px 12px 12px 0;
		background: var(--shell);
	}

	.rail {
		position: sticky;
		top: 12px;
		height: calc(100dvh - 24px);
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: var(--sp-6);
		padding-top: var(--sp-2);
	}
	.mark {
		display: grid;
		place-items: center;
		width: 56px;
		height: 56px;
		border-radius: var(--r-md);
		background: var(--lavender);
		color: var(--on-accent);
	}
	ul {
		list-style: none;
		margin: 0;
		padding: 0;
		display: grid;
		gap: var(--sp-2);
	}
	.nav-link {
		display: grid;
		justify-items: center;
		gap: 2px;
		width: 64px;
		padding: 10px 0 8px;
		border-radius: var(--r-md);
		color: var(--shell-muted);
		text-decoration: none;
		transition: opacity 120ms var(--ease);
	}
	.nav-link:hover {
		color: var(--shell-text);
		background: var(--shell-raised);
	}
	.nav-link[aria-current='page'] {
		color: var(--on-accent);
		background: var(--lime);
	}
	.nav-link:focus-visible {
		box-shadow: 0 0 0 2px var(--lime);
	}
	.label {
		font-size: 11px;
		font-weight: 550;
	}

	.house {
		margin-top: auto;
		display: grid;
		justify-items: center;
		gap: var(--sp-4);
		padding-bottom: var(--sp-2);
	}
	.divider {
		width: 40px;
		height: 1px;
		background: var(--shell-line);
	}
	.people {
		display: grid;
		gap: var(--sp-2);
		padding: 6px;
		border: none;
		border-radius: var(--r-pill);
		background: transparent;
		cursor: pointer;
	}
	.people:hover {
		background: var(--shell-raised);
	}
	.people:focus-visible {
		box-shadow: 0 0 0 2px var(--lime);
	}
	button.nav-link {
		border: none;
		background: none;
		cursor: pointer;
	}
	.house-tab {
		display: none;
	}

	.canvas {
		min-width: 0;
		background: var(--canvas);
		box-shadow: inset 0 0 0 1px var(--shell-line);
		border-radius: var(--r-canvas);
		padding: var(--sp-10) var(--sp-10) var(--sp-12);
	}

	/* phones: rail turns into a bottom tab bar, canvas goes edge to edge */
	@media (max-width: 760px) {
		.shell {
			display: block;
			padding: 0;
		}
		.canvas {
			min-height: 100dvh;
			border-radius: 0;
			padding: var(--sp-6) var(--sp-4) 104px;
		}
		.rail {
			position: fixed;
			inset: auto 0 0 0;
			top: auto;
			height: auto;
			z-index: 10;
			flex-direction: row;
			padding: 8px 8px calc(8px + env(safe-area-inset-bottom));
			border-radius: var(--r-lg) var(--r-lg) 0 0;
			background: var(--shell);
		}
		.mark,
		.house {
			display: none;
		}
		.house-tab {
			display: block;
		}
		ul {
			width: 100%;
			grid-auto-flow: column;
			grid-auto-columns: 1fr;
			gap: 4px;
		}
		.nav-link {
			width: auto;
		}
	}
</style>
