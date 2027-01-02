<script lang="ts">
	import type { Snippet } from 'svelte';
	import type { HTMLInputAttributes } from 'svelte/elements';
	import Icon from '#lib/components/Icon.svelte';

	interface Props extends Omit<HTMLInputAttributes, 'value'> {
		name: string;
		label: string;
		icon: 'mail' | 'lock';
		value: string;
		/** Help with what to enter. An error takes its place. */
		hint?: string;
		error?: string;
		input?: HTMLInputElement;
		/** Called each time the person edits the field. */
		onedit?: () => void;
		/** Extra content after the error message. */
		errorAction?: Snippet;
	}

	let {
		name,
		label,
		icon,
		type,
		value = $bindable(),
		hint,
		error,
		input = $bindable(),
		onedit,
		errorAction,
		...rest
	}: Props = $props();

	let revealed = $state(false);
	const isPassword = $derived(type === 'password');
</script>

<div class={{ invalid: error }}>
	<label class="visually-hidden" for={name}>{label}</label>
	<div class="control">
		<span class="icon"><Icon name={icon} /></span>
		<input
			{...rest}
			bind:this={input}
			id={name}
			{name}
			type={isPassword && revealed ? 'text' : type}
			placeholder={label}
			{value}
			oninput={(event) => {
				value = event.currentTarget.value;
				onedit?.();
			}}
			class={{ 'with-toggle': isPassword }}
			aria-invalid={error ? 'true' : undefined}
			aria-describedby={error ? `${name}-error` : hint ? `${name}-hint` : undefined}
		/>
		{#if isPassword}
			<button
				type="button"
				aria-label={revealed ? 'Hide password' : 'Show password'}
				onclick={() => (revealed = !revealed)}
			>
				<Icon name={revealed ? 'eye-off' : 'eye'} />
			</button>
		{/if}
	</div>
	{#if error}
		<p id="{name}-error">{error} {@render errorAction?.()}</p>
	{:else if hint}
		<p class="hint" id="{name}-hint">{hint}</p>
	{/if}
</div>

<style>
	.control {
		position: relative;
		color: var(--color-text-muted);
	}

	.icon {
		position: absolute;
		top: 0;
		left: 14px;
		display: grid;
		height: 100%;
		place-items: center;
		pointer-events: none;
	}

	input {
		display: block;
		width: 100%;
		height: 44px;
		padding: 0 14px 0 40px;
		border: 1px solid var(--color-field-line);
		border-radius: var(--radius-control);
		background: var(--color-surface);
		color: var(--color-text);
		font-size: 1rem;
		transition: border-color 150ms ease-out;
	}

	input.with-toggle {
		padding-right: 46px;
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

	button {
		position: absolute;
		top: 0;
		right: 0;
		display: grid;
		width: 44px;
		height: 44px;
		padding: 0;
		border: 0;
		border-radius: var(--radius-control);
		background: none;
		color: inherit;
		cursor: pointer;
		place-items: center;
	}

	button:hover {
		color: var(--color-text);
	}

	button:focus-visible {
		outline-offset: -4px;
	}

	.invalid .icon {
		color: var(--color-danger);
	}

	.invalid input {
		border-color: var(--color-danger);
	}

	.invalid input:focus {
		outline-color: rgb(179 38 30 / 0.3);
	}

	p {
		margin: 6px 0 0;
		color: var(--color-danger);
		font-size: 0.8125rem;
		font-weight: 500;
		line-height: 18px;
	}

	.hint {
		color: var(--color-text-muted);
		font-weight: 400;
	}

	@media (min-width: 900px) {
		input {
			font-size: 0.9375rem;
		}
	}
</style>
