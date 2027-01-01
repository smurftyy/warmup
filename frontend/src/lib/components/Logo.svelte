<script lang="ts">
	interface Props {
		/** Width and height in pixels. */
		size?: number;
	}

	let { size = 28 }: Props = $props();
</script>

<!-- Placeholder mark. The app name always appears in text nearby or in the page title. -->
<span class="logo" style:width="{size}px" style:height="{size}px" aria-hidden="true"></span>

<style>
	.logo {
		display: block;
		flex: none;
		border-radius: var(--radius-small);
		background: rgb(88 104 113 / 0.25);
	}
</style>
