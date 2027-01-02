<script lang="ts">
	import { page } from '$app/state';
	import Header from '#lib/components/Header.svelte';
	import ThemeButton from '#lib/components/ThemeButton.svelte';
	import LogOutButton from '#lib/auth/LogOutButton.svelte';
	import { Lists, setLists } from '#lib/lists/lists.svelte.ts';
	import Sidebar from '#lib/lists/Sidebar.svelte';
	import type { LayoutProps } from './$types';

	let { data, children }: LayoutProps = $props();

	void setLists(new Lists()).load();

	// Every error except a missing list fills the screen, without the header and sidebar.
	const fullScreen = $derived(page.error && page.error.page !== 'list-not-found');
</script>

<div class={{ app: !fullScreen }}>
	{#if !fullScreen}
		<Header>
			{#snippet actions()}
				<ThemeButton place="bar" />
				<LogOutButton />
			{/snippet}
		</Header>
		<Sidebar user={data.user} />
	{/if}

	<main><div class={{ column: !fullScreen }}>{@render children()}</div></main>
</div>

<style>
	main {
		min-width: 0;
		flex: 1;
	}

	.column {
		max-width: calc(var(--content-width) + 2 * var(--gutter));
		margin-inline: auto;
		padding: 28px var(--gutter);
	}

	@media (min-width: 900px) {
		.app {
			display: flex;
		}

		.column {
			max-width: calc(var(--content-width) + 2 * 32px);
			padding: 36px 32px;
		}
	}
</style>
