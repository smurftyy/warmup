import type { ClientCaughtError } from '@sveltejs/kit/hooks';
import { ApiError } from '#lib/api/client.ts';

export type ErrorPage = 'page-not-found' | 'unexpected' | 'unreachable' | 'list-not-found';

const LIST_ROUTE = '/(app)/lists/[id]';

/** Picks the page to show for an error that stopped a route from loading or rendering. */
export function pickErrorPage(
	caught: ClientCaughtError,
	routeId: string | null,
	online: boolean
): ErrorPage {
	if (caught.kind !== 'unknown') {
		return caught.error.status === 404 ? 'page-not-found' : 'unexpected';
	}

	if (caught.error instanceof ApiError) {
		if (caught.error.status === 0) return 'unreachable';
		if (caught.error.status === 404 && routeId === LIST_ROUTE) return 'list-not-found';
		return 'unexpected';
	}

	// Offline, the code for a page that has not been opened yet cannot be downloaded either.
	return online ? 'unexpected' : 'unreachable';
}
