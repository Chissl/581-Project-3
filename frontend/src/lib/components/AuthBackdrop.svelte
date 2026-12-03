<!--
  AuthBackdrop.svelte
  Description: Decorative background for the login/register panel. Tall tilted
               tiles with house icons drift slowly from the top-left corner to the
               bottom-right and loop. Purely visual, hidden from screen readers.
  Authors: Group 12 (Will Godderz et al.)
  Created: 2026-12-03
-->
<script>
	import {
		Receipt,
		ShoppingBasket,
		SprayCan,
		Moon,
		WashingMachine,
		PartyPopper,
		Wallet,
		KeyRound
	} from '@lucide/svelte';

	// one icon per thing the app helps with, in the app's accent colors
	const tiles = [
		{ icon: Receipt, tint: '180 160 255' }, // lavender
		{ icon: ShoppingBasket, tint: '140 207 221' }, // sky
		{ icon: SprayCan, tint: '245 179 138' }, // peach
		{ icon: Moon, tint: '180 160 255' },
		{ icon: WashingMachine, tint: '140 207 221' },
		{ icon: PartyPopper, tint: '221 242 71' }, // lime
		{ icon: Wallet, tint: '245 179 138' },
		{ icon: KeyRound, tint: '140 207 221' }
	];
</script>

<div class="backdrop" aria-hidden="true">
	{#each tiles as t, i}
		<div class="slot" style:--i={i} style:--tint={t.tint}>
			<div class="tile">
				<t.icon size={52} strokeWidth={1.5} />
			</div>
		</div>
	{/each}
</div>

<style>
	.backdrop {
		position: absolute;
		inset: 0;
		container-type: size; /* lets the path below scale with the panel, not the window */
		overflow: hidden;
		pointer-events: none;
		opacity: 0.6;
	}

	/* each slot rides the same diagonal path; negative delays spread them out
	   evenly so the belt is already full when the page opens */
	.slot {
		position: absolute;
		top: 0;
		left: 0;
		animation: drift 72s linear infinite;
		animation-delay: calc(var(--i) * -9s);
		will-change: transform;
	}
	@keyframes drift {
		from {
			transform: translate(38cqw, -55cqh);
		}
		to {
			transform: translate(94cqw, 110cqh);
		}
	}

	/* tall tilted card, fading out toward the bottom like an old photo strip */
	.tile {
		display: grid;
		place-items: start center;
		width: clamp(104px, 15cqw, 150px);
		aspect-ratio: 15 / 28;
		padding-top: 18%;
		border-radius: 20px;
		border: 1px solid rgb(255 255 255 / 0.06);
		background: linear-gradient(180deg, rgb(var(--tint) / 0.24), rgb(var(--tint) / 0.03) 75%);
		color: rgb(var(--tint) / 0.85);
		transform: rotate(-12deg);
		-webkit-mask-image: linear-gradient(180deg, #000 45%, transparent 100%);
		mask-image: linear-gradient(180deg, #000 45%, transparent 100%);
	}

	/* no motion: lay the tiles out along the same diagonal, standing still */
	@media (prefers-reduced-motion: reduce) {
		.slot {
			animation: none;
			transform: translate(calc(var(--i) * 7cqw + 38cqw), calc(var(--i) * 20cqh - 30cqh));
		}
	}
</style>
