<script lang="ts">
	import Header from '#lib/components/Header.svelte';
	import LogOutButton from '#lib/auth/LogOutButton.svelte';
	import type { LayoutProps } from './$types';

	let { children }: LayoutProps = $props();
</script>

<Header>
	{#snippet actions()}
		<LogOutButton />
	{/snippet}
</Header>

<main>{@render children()}</main>

<style>
	main {
		max-width: calc(var(--content-width) + 2 * var(--gutter));
		margin-inline: auto;
		padding: 28px var(--gutter);
	}
</style>
