<script lang="ts" module>
	export type IconName =
		| 'mail'
		| 'lock'
		| 'eye'
		| 'eye-off'
		| 'log-out'
		| 'lists'
		| 'bag'
		| 'book'
		| 'bolt'
		| 'house'
		| 'plus'
		| 'more'
		| 'pencil'
		| 'trash'
		| 'add'
		| 'check'
		| 'back'
		| 'down'
		| 'moon'
		| 'sun';
</script>

<script lang="ts">
	interface Props {
		name: IconName;
		/** Width and height in pixels. */
		size?: number;
	}

	let { name, size = 16 }: Props = $props();
</script>

<svg
	width={size}
	height={size}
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
	{:else if name === 'lists'}
		<rect x="4" y="4" width="16" height="16" rx="3" fill="currentColor" fill-opacity="0.14" />
		<path d="M8 9h8M8 13h8M8 17h5" />
	{:else if name === 'bag'}
		<path d="M6 7h12l-1 12H7L6 7z" fill="currentColor" fill-opacity="0.16" />
		<path d="M9 7V5a3 3 0 0 1 6 0v2" />
	{:else if name === 'book'}
		<path
			d="M4 6.5A2.5 2.5 0 0 1 6.5 4H12v16H6.5A2.5 2.5 0 0 1 4 17.5v-11z"
			fill="currentColor"
			fill-opacity="0.16"
		/>
		<path d="M20 6.5A2.5 2.5 0 0 0 17.5 4H12v16h5.5a2.5 2.5 0 0 0 2.5-2.5v-11z" />
	{:else if name === 'bolt'}
		<path d="M13 3L5 14h6l-1 7 9-11h-6l0-7z" fill="currentColor" fill-opacity="0.16" />
	{:else if name === 'house'}
		<path
			d="M4 11l8-7 8 7v8a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 4 19v-8z"
			fill="currentColor"
			fill-opacity="0.16"
		/>
		<path d="M9.5 20.5v-6h5v6" />
	{:else if name === 'plus'}
		<path d="M12 5v14M5 12h14" />
	{:else if name === 'more'}
		<circle cx="12" cy="5" r="1" fill="currentColor" />
		<circle cx="12" cy="12" r="1" fill="currentColor" />
		<circle cx="12" cy="19" r="1" fill="currentColor" />
	{:else if name === 'pencil'}
		<path
			d="M4 20l1-4.5L16 4.5a2.1 2.1 0 0 1 3 0l.5.5a2.1 2.1 0 0 1 0 3L8.5 19z"
			fill="currentColor"
			fill-opacity="0.14"
		/>
		<path d="M14 6.5l3.5 3.5" />
	{:else if name === 'trash'}
		<path d="M4 7h16M10 11v6M14 11v6" />
		<path
			d="M6 7l1 12a2 2 0 0 0 2 2h6a2 2 0 0 0 2-2l1-12"
			fill="currentColor"
			fill-opacity="0.12"
		/>
		<path d="M9 7V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v3" />
	{:else if name === 'add'}
		<circle cx="12" cy="12" r="9" fill="currentColor" fill-opacity="0.1" />
		<path d="M12 8v8M8 12h8" />
	{:else if name === 'check'}
		<path d="M6 12.5l4 4 8-9" stroke-width="3" />
	{:else if name === 'back'}
		<path d="M15 18l-6-6 6-6" stroke-width="2" />
	{:else if name === 'down'}
		<path d="M6 9l6 6 6-6" stroke-width="2" />
	{:else if name === 'moon'}
		<path
			d="M20 14.5A8.5 8.5 0 1 1 9.5 4a9 9 0 0 0 10.5 10.5z"
			fill="currentColor"
			fill-opacity="0.14"
		/>
	{:else if name === 'sun'}
		<circle cx="12" cy="12" r="4" fill="currentColor" fill-opacity="0.14" />
		<path
			d="M12 2.5v2M12 19.5v2M2.5 12h2M19.5 12h2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M5.3 18.7l1.4-1.4M17.3 6.7l1.4-1.4"
		/>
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
