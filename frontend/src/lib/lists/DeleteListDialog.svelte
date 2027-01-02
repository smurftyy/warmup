<script lang="ts">
	import { onMount } from 'svelte';
	import { ApiError } from '#lib/api/client.ts';
	import Icon from '#lib/components/Icon.svelte';
	import type { List } from './list.ts';

	interface Props {
		list: List;
		/** Deletes the list. If it throws, the dialog stays open with the message. */
		ondelete: (list: List) => Promise<void>;
		onclose: () => void;
	}

	let { list, ondelete, onclose }: Props = $props();

	let error = $state('');
	let sending = $state(false);
	let dialog: HTMLDialogElement;
	let keepButton: HTMLButtonElement;

	onMount(() => {
		dialog.showModal();
		keepButton.focus();
	});

	async function submit() {
		if (sending) return;
		sending = true;
		error = '';
		try {
			await ondelete(list);
		} catch (cause) {
			if (!(cause instanceof ApiError)) throw cause;
			error = cause.message;
		} finally {
			sending = false;
		}
	}
</script>

<dialog
	bind:this={dialog}
	aria-labelledby="delete-title"
	aria-describedby="delete-text"
	oncancel={(event) => {
		if (sending) event.preventDefault();
	}}
	{onclose}
>
	<span class="tile"><Icon name="trash" size={20} /></span>
	<h2 id="delete-title">Delete {list.name}?</h2>
	<p id="delete-text">Everything in this list goes with it. You can’t undo this.</p>
	{#if error}<p class="notice" role="alert">{error}</p>{/if}
	<div class="actions">
		<button
			class="button secondary"
			type="button"
			disabled={sending}
			bind:this={keepButton}
			onclick={() => dialog.close()}
		>
			Keep list
		</button>
		<button class="button danger" type="button" disabled={sending} onclick={submit}>
			Delete list
		</button>
	</div>
</dialog>

<style>
	dialog {
		width: calc(100% - 40px);
		max-width: 400px;
		padding: 24px;
		border: 0;
		border-radius: var(--radius-card);
		background: var(--color-surface);
		box-shadow: var(--shadow-dialog);
		color: var(--color-text);
	}

	dialog::backdrop {
		background: var(--color-backdrop);
	}

	.tile {
		display: grid;
		width: 40px;
		height: 40px;
		border: 1px solid var(--color-danger-line);
		border-radius: var(--radius-tile);
		background: var(--color-danger-tint);
		color: var(--color-danger);
		place-items: center;
	}

	h2 {
		margin: 16px 0 6px;
		font-size: 1.5rem;
		font-weight: 700;
		line-height: 32px;
		letter-spacing: -0.3px;
	}

	#delete-text {
		margin-bottom: 20px;
		color: var(--color-text-muted);
		font-size: 0.9375rem;
		line-height: 22px;
		text-wrap: balance;
	}

	.notice {
		margin-bottom: 16px;
	}

	.actions {
		display: flex;
		gap: 12px;
	}

	button {
		flex: 1;
	}
</style>
