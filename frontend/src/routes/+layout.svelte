<script lang="ts">
	import { onMount } from 'svelte';
	import '../app.css';
	import type { LayoutProps } from './$types';

	let { children }: LayoutProps = $props();

	// From app.html.
	onMount(() => document.getElementById('loading')?.remove());
</script>

{@render children()}
