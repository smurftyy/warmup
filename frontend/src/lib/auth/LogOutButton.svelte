<script lang="ts">
	import { goto } from '$app/navigation';
	import { resolve } from '$app/paths';
	import { ApiError } from '#lib/api/client.ts';
	import Icon from '#lib/components/Icon.svelte';
	import { logOut } from './auth';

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

<button type="button" disabled={sending} onclick={submit}>
	<Icon name="log-out" />
	Log out
</button>
{#if error}<p role="alert">{error}</p>{/if}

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

	p {
		position: absolute;
		z-index: 1;
		top: calc(100% + 8px);
		right: var(--gutter);
		max-width: min(340px, calc(100vw - 2 * var(--gutter)));
		margin: 0;
		padding: 10px 14px;
		border-radius: var(--radius-control);
		background: var(--color-danger-tint);
		color: var(--color-danger);
		font-size: 0.875rem;
		font-weight: 500;
		line-height: 20px;
	}
</style>
