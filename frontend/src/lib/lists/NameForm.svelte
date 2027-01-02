<script lang="ts">
	import { onMount, tick } from 'svelte';
	import { ApiError } from '#lib/api/client.ts';
	import Icon from '#lib/components/Icon.svelte';

	interface Props {
		label: string;
		hideLabel?: boolean;
		placeholder?: string;
		icon?: 'add';
		/** The text to start from. */
		initial?: string;
		submitLabel: string;
		/** Stops the form from being sent, for example while the page loads. */
		disabled?: boolean;
		/** What the API calls this text, to find its message in an error. */
		field: 'name' | 'text';
		/** The message to show for the text, or undefined when it is fine. */
		check: (text: string) => string | undefined;
		/** Saves the trimmed text. If it throws, the form keeps the text and shows the message. */
		onsave: (text: string) => Promise<void>;
		/** Without this, the form stays on the page: it clears after saving, ready for the next one. */
		oncancel?: () => void;
	}

	let {
		label,
		hideLabel = false,
		placeholder,
		icon,
		initial = '',
		submitLabel,
		disabled = false,
		field,
		check,
		onsave,
		oncancel
	}: Props = $props();

	const id = $props.id();
	// Only the starting value.
	// svelte-ignore state_referenced_locally
	let text = $state(initial);
	let error = $state('');
	let sending = $state(false);
	let input = $state<HTMLInputElement>();

	onMount(() => {
		if (oncancel) input?.select();
	});

	async function submit(event: SubmitEvent) {
		event.preventDefault();
		if (sending || disabled) return;

		error = check(text) ?? '';
		if (!error) {
			sending = true;
			try {
				await onsave(text.trim());
				if (oncancel) return;
				text = '';
			} catch (cause) {
				if (!(cause instanceof ApiError)) throw cause;
				error = cause.fields[field] ?? cause.message;
			} finally {
				sending = false;
			}
			await tick();
		}
		input?.focus();
	}

	function cancelOnEscape(event: KeyboardEvent) {
		if (event.key === 'Escape' && !sending) oncancel?.();
	}
</script>

<form novalidate onsubmit={submit}>
	<label class={{ 'visually-hidden': hideLabel }} for={id}>{label}</label>
	<div class={{ fields: true, inline: !oncancel }}>
		<div class="control">
			{#if icon}<span class="icon"><Icon name={icon} size={18} /></span>{/if}
			<input
				class={{ 'with-icon': icon }}
				{id}
				{placeholder}
				type="text"
				autocomplete="off"
				readonly={sending}
				bind:this={input}
				bind:value={text}
				oninput={() => (error = '')}
				onkeydown={cancelOnEscape}
				aria-invalid={error ? 'true' : undefined}
				aria-describedby={error ? `${id}-error` : undefined}
			/>
			{#if error}<p id="{id}-error" role="alert">{error}</p>{/if}
		</div>
		<button class="button" type="submit" disabled={sending || disabled}>{submitLabel}</button>
		{#if oncancel}
			<button class="button secondary" type="button" disabled={sending} onclick={oncancel}>
				Cancel
			</button>
		{/if}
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

	.inline {
		gap: 12px;
	}

	.control {
		position: relative;
		flex: 1;
		min-width: 0;
	}

	.icon {
		position: absolute;
		top: 0;
		left: 14px;
		display: grid;
		height: 44px;
		color: var(--color-text-muted);
		place-items: center;
		pointer-events: none;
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

	.with-icon {
		padding-left: 42px;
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
		.fields:not(.inline) {
			flex-wrap: wrap;

			.control {
				flex: 1 0 100%;
			}

			button {
				flex: 1;
			}
		}

		.inline {
			gap: 8px;

			button {
				padding-inline: 14px;
			}
		}
	}
</style>
