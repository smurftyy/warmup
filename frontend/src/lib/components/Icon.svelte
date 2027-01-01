<script lang="ts">
	interface Props {
		name: 'mail' | 'lock' | 'eye' | 'eye-off' | 'log-out';
	}

	let { name }: Props = $props();
</script>

<svg
	width="16"
	height="16"
	viewBox="0 0 24 24"
	fill="none"
	stroke="currentColor"
	stroke-width="1.7"
	stroke-linecap="round"
	stroke-linejoin="round"
	aria-hidden="true"
>
	{#if name === 'mail'}
		<rect x="3" y="5" width="18" height="14" rx="3" fill="currentColor" fill-opacity="0.12" />
		<path d="M4 7l8 6 8-6" />
	{:else if name === 'lock'}
		<rect x="5" y="11" width="14" height="9" rx="2.5" fill="currentColor" fill-opacity="0.12" />
		<path d="M8 11V7.5a4 4 0 0 1 8 0V11" />
	{:else if name === 'log-out'}
		<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
		<path d="M16 17l5-5-5-5M21 12H9" />
	{:else}
		<path
			d="M2 12s3.8-6 10-6 10 6 10 6-3.8 6-10 6-10-6-10-6z"
			fill="currentColor"
			fill-opacity="0.12"
		/>
		<circle cx="12" cy="12" r="3" />
		{#if name === 'eye-off'}
			<path d="M4 20L20 4" />
		{/if}
	{/if}
</svg>

<style>
	svg {
		display: block;
		flex: none;
	}
</style>
