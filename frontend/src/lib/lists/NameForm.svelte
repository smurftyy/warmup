<script lang="ts">
	import { onMount, tick } from 'svelte';
	import { ApiError } from '#lib/api/client.ts';
	import { nameError } from './list.ts';

	interface Props {
		label: string;
		hideLabel?: boolean;
		placeholder?: string;
		/** The name to start from. */
		initial?: string;
		submitLabel: string;
		/** Saves the trimmed name. If it throws, the form stays open with the message. */
		onsave: (name: string) => Promise<void>;
		oncancel: () => void;
	}

	let {
		label,
		hideLabel = false,
		placeholder,
		initial = '',
		submitLabel,
		onsave,
		oncancel
	}: Props = $props();

	const id = $props.id();
	// Only the starting value.
	// svelte-ignore state_referenced_locally
	let name = $state(initial);
	let error = $state('');
	let sending = $state(false);
	let input: HTMLInputElement;

	onMount(() => input.select());

	async function submit(event: SubmitEvent) {
		event.preventDefault();
		if (sending) return;

		error = nameError(name) ?? '';
		if (!error) {
			sending = true;
			try {
				await onsave(name.trim());
				return;
			} catch (cause) {
				if (!(cause instanceof ApiError)) throw cause;
				error = cause.fields.name ?? cause.message;
			} finally {
				sending = false;
			}
			await tick();
		}
		input?.focus();
	}

	function cancelOnEscape(event: KeyboardEvent) {
		if (event.key === 'Escape' && !sending) oncancel();
	}
</script>

<form novalidate onsubmit={submit}>
	<label class={{ 'visually-hidden': hideLabel }} for={id}>{label}</label>
	<div class="fields">
		<div class="control">
			<input
				{id}
				{placeholder}
				type="text"
				autocomplete="off"
				readonly={sending}
				bind:this={input}
				bind:value={name}
				oninput={() => (error = '')}
				onkeydown={cancelOnEscape}
				aria-invalid={error ? 'true' : undefined}
				aria-describedby={error ? `${id}-error` : undefined}
			/>
			{#if error}<p id="{id}-error" role="alert">{error}</p>{/if}
		</div>
		<button class="button" type="submit" disabled={sending}>{submitLabel}</button>
		<button class="button secondary" type="button" disabled={sending} onclick={oncancel}>
			Cancel
		</button>
	</div>
</form>

<style>
	form {
		flex: 1;
		min-width: 0;
	}

	label {
		display: block;
		margin-bottom: 8px;
		font-size: 0.875rem;
		font-weight: 600;
	}

	.fields {
		display: flex;
		align-items: flex-start;
		gap: 10px;
	}

	.control {
		flex: 1;
		min-width: 0;
	}

	input {
		display: block;
		width: 100%;
		height: 44px;
		padding: 0 14px;
		border: 1px solid var(--color-field-line);
		border-radius: var(--radius-control);
		background: var(--color-surface);
		color: var(--color-text);
		font-size: 1rem;
	}

	input::placeholder {
		color: var(--color-text-muted);
		opacity: 1;
	}

	input:focus {
		border-color: var(--color-accent);
		outline: 3px solid rgb(15 106 115 / 0.35);
		outline-offset: 0;
	}

	input[aria-invalid] {
		border-color: var(--color-danger);
	}

	input[aria-invalid]:focus {
		outline-color: rgb(179 38 30 / 0.3);
	}

	p {
		margin: 6px 0 0;
		color: var(--color-danger);
		font-size: 0.8125rem;
		font-weight: 500;
		line-height: 18px;
	}

	@media (min-width: 900px) {
		input {
			font-size: 0.9375rem;
		}
	}

	@media (max-width: 599px) {
		.fields {
			flex-wrap: wrap;
		}

		.control {
			flex: 1 0 100%;
		}

		button {
			flex: 1;
		}
	}
</style>
