<script lang="ts">
	import type { Snippet } from 'svelte';
	import { resolve } from '$app/paths';

	interface Props {
		/** Shown at the end of the header. The logout button goes here. */
		actions?: Snippet;
	}

	let { actions }: Props = $props();
</script>

<header>
	<div class="bar">
		<a class="name" href={resolve('/')}>Warm-Up</a>
		{#if actions}
			<div class="actions">{@render actions()}</div>
		{/if}
	</div>
</header>

<style>
	header {
		background: var(--color-surface);
		border-bottom: 1px solid var(--color-line);
	}

	.bar {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: 1rem;
		max-width: calc(var(--content-width) + 2 * var(--gutter));
		min-height: 3.5rem;
		margin-inline: auto;
		padding-inline: var(--gutter);
	}

	.name {
		display: inline-flex;
		align-items: center;
		min-height: 2.75rem;
		color: var(--color-accent);
		font-size: 1.25rem;
		font-weight: 750;
		letter-spacing: -0.01em;
		text-decoration: none;
	}

	.name:hover {
		text-decoration: underline;
		text-underline-offset: 0.2em;
	}

	.actions {
		flex: none;
	}
</style>
