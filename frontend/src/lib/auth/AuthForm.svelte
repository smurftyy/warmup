<script lang="ts">
	import { tick } from 'svelte';
	import { goto } from '$app/navigation';
	import { resolve } from '$app/paths';
	import Logo from '#lib/components/Logo.svelte';
	import { authenticate, type AuthErrors, type AuthField as Field, type AuthMode } from './auth';
	import AuthField from './AuthField.svelte';

	interface Props {
		mode: AuthMode;
	}

	let { mode }: Props = $props();

	let email = $state('');
	let password = $state('');
	let errors = $state<AuthErrors>({});
	let sending = $state(false);

	let emailInput = $state<HTMLInputElement>();
	let passwordInput = $state<HTMLInputElement>();
	let formError = $state<HTMLElement>();

	const isLogin = $derived(mode === 'login');

	async function submit(event: SubmitEvent) {
		event.preventDefault();
		if (sending) return;

		sending = true;
		try {
			const result = await authenticate(mode, { email, password });
			if (!result) {
				await goto(resolve('/(app)/lists'));
				return;
			}
			errors = result;
		} finally {
			sending = false;
		}

		await tick();
		if (errors.form) formError?.focus();
		else if (errors.email) emailInput?.focus();
		else passwordInput?.focus();
	}

	function clearError(field: Field) {
		errors[field] = undefined;
		if (field === 'email') errors.emailTaken = false;
	}
</script>

<div class="auth">
	<div class="intro">
		<div class="badge"><Logo size={24} /></div>
		<h1>{isLogin ? 'Welcome back' : 'Create your account'}</h1>
		{#if isLogin}<p>Log in to see your lists.</p>{/if}
	</div>

	<!-- novalidate: the app shows its own messages instead of the browser's. -->
	<form novalidate onsubmit={submit}>
		{#if errors.form}
			<p class="form-error" role="alert" tabindex="-1" bind:this={formError}>{errors.form}</p>
		{/if}

		<AuthField
			name="email"
			label="Email"
			icon="mail"
			type="email"
			autocomplete="email"
			autocapitalize="none"
			spellcheck={false}
			error={errors.email}
			bind:value={email}
			bind:input={emailInput}
			onedit={() => clearError('email')}
		>
			{#snippet errorAction()}
				{#if errors.emailTaken}
					<a class="error-link" href={resolve('/(auth)/login')}>Log in</a> instead.
				{/if}
			{/snippet}
		</AuthField>

		<AuthField
			name="password"
			label="Password"
			icon="lock"
			type="password"
			autocomplete={isLogin ? 'current-password' : 'new-password'}
			autocapitalize="none"
			spellcheck={false}
			error={errors.password}
			bind:value={password}
			bind:input={passwordInput}
			onedit={() => clearError('password')}
		/>

		<button type="submit" disabled={sending}>{isLogin ? 'Log in' : 'Create account'}</button>
	</form>

	<p class="switch">
		{#if isLogin}
			New here? <a href={resolve('/(auth)/signup')}>Create an account</a>
		{:else}
			Already have an account? <a href={resolve('/(auth)/login')}>Log in</a>
		{/if}
	</p>
</div>

<style>
	.auth {
		display: grid;
		gap: 24px;
		width: 100%;
		max-width: 360px;
	}

	.intro {
		display: grid;
		justify-items: center;
		text-align: center;
	}

	.badge {
		display: grid;
		width: 48px;
		height: 48px;
		margin-bottom: 12px;
		border-radius: 50%;
		background: var(--color-accent-tint);
		place-items: center;
	}

	h1,
	.intro p {
		margin: 0;
	}

	.intro p {
		margin-top: 4px;
		color: var(--color-text-muted);
		font-size: 0.9375rem;
		line-height: 22px;
	}

	form {
		display: grid;
		gap: 16px;
	}

	.form-error {
		margin: 0;
		padding: 10px 14px;
		border-radius: var(--radius-control);
		background: var(--color-danger-tint);
		color: var(--color-danger);
		font-size: 0.875rem;
		font-weight: 500;
		line-height: 20px;
	}

	button {
		min-height: 44px;
		padding: 10px 16px;
		border: 0;
		border-radius: var(--radius-control);
		background: linear-gradient(180deg, var(--color-accent-top), var(--color-accent));
		box-shadow: var(--shadow-button);
		color: #fff;
		font-size: 0.9375rem;
		font-weight: 600;
		line-height: 22px;
		cursor: pointer;
	}

	button:hover {
		background: linear-gradient(180deg, var(--color-accent), var(--color-accent-hover));
	}

	button:disabled {
		opacity: 0.65;
		cursor: progress;
	}

	.switch {
		margin: 0;
		color: var(--color-text-muted);
		font-size: 0.875rem;
		line-height: 20px;
		text-align: center;
	}

	a {
		position: relative;
		font-weight: 500;
		text-decoration: none;
	}

	a:hover,
	.error-link {
		text-decoration: underline;
	}

	/* Makes the links 44px tall to tap without moving the text around them. */
	a::after {
		position: absolute;
		inset: -12px -6px;
		content: '';
	}

	.error-link {
		color: inherit;
		font-weight: 700;
	}

	.error-link::after {
		inset: -6px -6px -20px;
	}

	@media (max-width: 899px) {
		form {
			gap: 20px;
		}
	}
</style>
