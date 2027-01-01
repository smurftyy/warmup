<script lang="ts">
	import { pageTitle } from '#lib/brand.ts';
	import AuthForm from '#lib/auth/AuthForm.svelte';
</script>

<svelte:head>
	<title>{pageTitle('Create your account')}</title>
</svelte:head>

<AuthForm mode="signup" />
