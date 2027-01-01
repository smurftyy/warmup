import type { HandleClientError } from '@sveltejs/kit/hooks';
import { goto } from '$app/navigation';
import { resolve } from '$app/paths';
import { onSessionExpired } from '#lib/api/client.ts';
import { setCurrentUser } from '#lib/auth/session.ts';
import { pickErrorPage } from '#lib/errors/error-page.ts';

onSessionExpired(async () => {
	setCurrentUser(null);
	await goto(resolve('/(auth)/login'));
});

export const handleError: HandleClientError = (caught) => {
	const page = pickErrorPage(caught, caught.event.route.id, navigator.onLine);
	// For developers only: the error pages never show the error itself.
	if (page === 'unexpected') console.error(caught.error);
	return { page };
};
