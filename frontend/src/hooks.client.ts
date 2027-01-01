import type { HandleClientError } from '@sveltejs/kit/hooks';
import { pickErrorPage } from '#lib/errors/error-page.ts';

export const handleError: HandleClientError = (caught) => {
	const page = pickErrorPage(caught, caught.event.route.id, navigator.onLine);
	// For developers only: the error pages never show the error itself.
	if (page === 'unexpected') console.error(caught.error);
	return { page };
};
