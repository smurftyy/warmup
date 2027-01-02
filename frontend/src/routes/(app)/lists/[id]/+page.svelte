<script lang="ts">
	import ListPage from '#lib/lists/ListPage.svelte';
	import type { PageProps } from './$types';

	let { params }: PageProps = $props();
</script>

<!-- Going from one list to another keeps this page, so start again for each list. -->
{#key params.id}
	<ListPage id={params.id} />
{/key}
