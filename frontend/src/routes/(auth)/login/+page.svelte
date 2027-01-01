<script lang="ts">
	import { pageTitle } from '#lib/brand.ts';
	import AuthForm from '#lib/auth/AuthForm.svelte';
</script>

<svelte:head>
	<title>{pageTitle('Log in')}</title>
</svelte:head>

<AuthForm mode="login" />
