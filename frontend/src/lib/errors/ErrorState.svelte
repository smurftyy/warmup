<script lang="ts">
	import { onMount } from 'svelte';
	import { afterNavigate, goto } from '$app/navigation';
	import { resolve } from '$app/paths';
	import { page } from '$app/state';
	import { APP_NAME, pageTitle } from '#lib/brand.ts';
	import Logo from '#lib/components/Logo.svelte';
	import ThemeButton from '#lib/components/ThemeButton.svelte';
	import { theme } from '#lib/theme.svelte.ts';
	// Inlined, because these have to show when nothing can be downloaded.
	import unplugged from '#lib/assets/checkbox-unplugged.svg?inline';
	import unpluggedDark from '#lib/assets/checkbox-unplugged-dark.svg?inline';
	import pencil from '#lib/assets/pencil-character.webp?inline';
	import pencilDark from '#lib/assets/pencil-character-dark.svg?inline';
	import stickyNote from '#lib/assets/sticky-note-character.webp';
	import stickyNoteDark from '#lib/assets/sticky-note-character-dark.svg';
	import searching from '#lib/assets/sticky-note-searching.svg';
	import searchingDark from '#lib/assets/sticky-note-searching-dark.svg';
	import type { ErrorPage } from './error-page.ts';

	interface Props {
		/** `list-not-found` is a card for the signed-in layout. The others fill the screen. */
		kind: ErrorPage;
	}

	let { kind }: Props = $props();

	const content = {
		'page-not-found': {
			images: [stickyNote, stickyNoteDark],
			heading: 'We can’t find that page',
			text: 'The link may be old, or the address may have a typo.'
		},
		unexpected: {
			images: [pencil, pencilDark],
			heading: 'Something went wrong',
			text: 'The problem is on our side. Try again in a moment.'
		},
		unreachable: {
			images: [unplugged, unpluggedDark],
			heading: 'We can’t reach the server',
			text: 'Check your connection, then try again.'
		},
		'list-not-found': {
			images: [searching, searchingDark],
			heading: 'We can’t find that list',
			text: 'It may have been deleted, or you may not have access to it.'
		}
	};

	const { images, heading, text } = $derived(content[kind]);

	let headingElement: HTMLHeadingElement;
	let retrying = $state(false);

	const focusHeading = () => headingElement.focus();
	onMount(focusHeading);
	// Also after a retry that failed again, when this component stays on the page.
	afterNavigate(focusHeading);

	async function retry() {
		if (retrying) return;
		retrying = true;
		try {
			// Not refreshAll(): that leaves the error up when a component failed to render.
			// eslint-disable-next-line svelte/no-navigation-without-resolve -- already a full address
			await goto(page.url.href, { replace: true, refreshAll: true });
		} finally {
			retrying = false;
		}
	}
</script>

<svelte:head>
	<title>{pageTitle(heading)}</title>
</svelte:head>

<div class={kind === 'list-not-found' ? 'card' : 'screen'}>
	{#if kind !== 'list-not-found'}
		<div class="brand"><Logo />{APP_NAME}</div>
		<ThemeButton place="corner" />
	{/if}

	<div class="message">
		<img src={theme.pick(images[0], images[1])} alt="" />
		<h1 tabindex="-1" bind:this={headingElement}>{heading}</h1>
		<p>{text}</p>
		<div class="actions">
			{#if kind === 'page-not-found'}
				<a class="button" href={resolve('/')}>Go to home page</a>
			{:else if kind === 'list-not-found'}
				<a class="button" href={resolve('/(app)/lists')}>All lists</a>
			{:else}
				<button class="button" type="button" disabled={retrying} onclick={retry}>Try again</button>
				{#if kind === 'unexpected'}
					<a class="button secondary" href={resolve('/')}>Go to home page</a>
				{/if}
			{/if}
		</div>
	</div>
</div>

<style>
	.screen,
	.card {
		display: grid;
		place-items: center;
	}

	.screen {
		position: relative;
		min-height: 100dvh;
		padding: 72px 16px;
		background: var(--hero-background);
	}

	.card {
		padding: clamp(40px, 10vw, 100px) 16px;
	}

	.brand {
		position: absolute;
		top: 20px;
		left: 24px;
		display: flex;
		align-items: center;
		gap: 10px;
		font-weight: 600;
		line-height: 22px;
		letter-spacing: -0.1px;
	}

	.message {
		display: grid;
		max-width: 400px;
		justify-items: center;
		text-align: center;
	}

	img {
		width: auto;
		height: 200px;
		margin-bottom: 24px;
	}

	h1 {
		margin-bottom: 6px;
	}

	/* Focused only so that screen readers announce it. */
	h1:focus {
		outline: none;
	}

	p {
		margin-bottom: 24px;
		color: var(--color-text-muted);
		font-size: 0.9375rem;
		line-height: 22px;
		text-wrap: balance;
	}

	.actions {
		display: flex;
		flex-wrap: wrap;
		justify-content: center;
		gap: 10px;
	}
</style>
