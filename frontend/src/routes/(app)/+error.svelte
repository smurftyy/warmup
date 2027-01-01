<script lang="ts">
	import ErrorState from '#lib/errors/ErrorState.svelte';

	let { error }: { error: App.Error } = $props();
</script>

<ErrorState kind={error.page ?? 'unexpected'} />
