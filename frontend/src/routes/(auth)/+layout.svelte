<script lang="ts">
	import { page } from '$app/state';
	import loginCharacters from '#lib/assets/hero-characters.webp';
	import signupCharacters from '#lib/assets/sign-up-characters.svg';
	import type { LayoutProps } from './$types';

	let { children }: LayoutProps = $props();

	const hero = $derived(
		page.route.id === '/(auth)/signup'
			? { src: signupCharacters, width: 612, height: 362 }
			: { src: loginCharacters, width: 800, height: 481 }
	);
</script>

<div class="split">
	<div class="hero">
		<img {...hero} alt="" />
	</div>
	<main>{@render children()}</main>
</div>

<style>
	.hero {
		display: grid;
		height: 250px;
		background: var(--hero-background);
		place-items: center;
	}

	img {
		width: 86%;
		max-width: 640px;
		height: auto;
		max-height: 226px;
		object-fit: contain;
	}

	main {
		display: grid;
		padding: 32px 16px;
		justify-items: center;
	}

	@media (min-width: 900px) {
		.split {
			display: grid;
			min-height: 100dvh;
			grid-template-columns: 1fr 1fr;
		}

		.hero {
			height: auto;
		}

		img {
			max-height: none;
		}

		main {
			padding-inline: 24px;
			align-items: center;
		}
	}
</style>
