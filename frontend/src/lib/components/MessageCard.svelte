<script lang="ts">
	import type { Snippet } from 'svelte';

	interface Props {
		image: string;
		title: string;
		text: string;
		/** What to do next, such as a button. */
		children?: Snippet;
	}

	let { image, title, text, children }: Props = $props();
</script>

<div class="card message">
	<img src={image} alt="" />
	<h2>{title}</h2>
	<p>{text}</p>
	{@render children?.()}
</div>

<style>
	.message {
		display: grid;
		padding: 56px 20px;
		justify-items: center;
		text-align: center;
	}

	img {
		height: 170px;
		margin-bottom: 22px;
	}

	h2 {
		margin: 0 0 6px;
		font-size: 1.5rem;
		font-weight: 700;
		line-height: 32px;
		letter-spacing: -0.3px;
	}

	p {
		max-width: 340px;
		margin-bottom: 22px;
		color: var(--color-text-muted);
		font-size: 0.9375rem;
		line-height: 22px;
	}

	p:last-child {
		margin-bottom: 6px;
	}
</style>
