<script lang="ts">
	import '../app.css';
	import favicon from '#lib/assets/favicon.svg';
	import Header from '#lib/components/Header.svelte';
	import type { LayoutProps } from './$types';

	let { children }: LayoutProps = $props();
</script>

<svelte:head>
	<link rel="icon" href={favicon} />
</svelte:head>

<Header />

<main>
	{@render children()}
</main>

<style>
	main {
		max-width: calc(var(--content-width) + 2 * var(--gutter));
		margin-inline: auto;
		padding: clamp(1.5rem, 5vw, 3rem) var(--gutter);
	}
</style>
