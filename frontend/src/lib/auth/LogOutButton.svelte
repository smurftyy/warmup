<script lang="ts">
	import { goto } from '$app/navigation';
	import { resolve } from '$app/paths';
	import { ApiError } from '#lib/api/client.ts';
	import Icon from '#lib/components/Icon.svelte';
	import { logOut } from './auth';

	interface Props {
		/** For the sidebar: no text, and errors show above the button. */
		iconOnly?: boolean;
	}

	let { iconOnly = false }: Props = $props();

	let sending = $state(false);
	let error = $state('');

	async function submit() {
		if (sending) return;
		sending = true;
		error = '';
		try {
			await logOut();
			await goto(resolve('/(auth)/login'));
		} catch (cause) {
			// Stay on the page: the session may still be open on the server.
			if (!(cause instanceof ApiError)) throw cause;
			error = `You are still logged in. ${cause.message}`;
		} finally {
			sending = false;
		}
	}
</script>

<button class={{ iconOnly }} type="button" disabled={sending} onclick={submit}>
	<Icon name="log-out" />
	<span class={{ 'visually-hidden': iconOnly }}>Log out</span>
</button>
{#if error}<p class={{ above: iconOnly }} role="alert">{error}</p>{/if}

<style>
	button {
		display: inline-flex;
		align-items: center;
		gap: 6px;
		min-height: 44px;
		padding-inline: 12px;
		border: 1px solid var(--color-line);
		border-radius: var(--radius-control);
		background: var(--color-surface);
		box-shadow: var(--shadow-soft);
		color: var(--color-text);
		font-size: 0.875rem;
		line-height: 20px;
		cursor: pointer;
	}

	button:hover {
		background: var(--color-sidebar);
	}

	button:disabled {
		opacity: 0.65;
		cursor: progress;
	}

	button :global(svg) {
		color: var(--color-text-muted);
	}

	.iconOnly {
		width: 36px;
		min-height: 36px;
		flex: none;
		justify-content: center;
		padding: 0;
		border: 0;
		background: none;
		box-shadow: none;
	}

	.iconOnly:hover {
		background: rgb(23 38 45 / 0.06);
	}

	/* On its own line in the header. */
	p {
		flex: 0 0 100%;
		margin: 0 0 8px;
		padding: 10px 14px;
		border-radius: var(--radius-control);
		background: var(--color-danger-tint);
		color: var(--color-danger);
		font-size: 0.875rem;
		font-weight: 500;
		line-height: 20px;
	}

	.above {
		position: absolute;
		z-index: 1;
		right: 0;
		bottom: calc(100% + 8px);
		left: 0;
		margin: 0;
	}

	@media (pointer: coarse) {
		.iconOnly {
			width: 44px;
			min-height: 44px;
		}
	}
</style>
