import { redirect } from '@sveltejs/kit';
import { resolve } from '$app/paths';
import { currentUser } from '#lib/auth/session.ts';

/** Signed-in users have no use for the login and sign-up pages. */
export async function load() {
	if (await currentUser()) redirect(307, resolve('/(app)/lists'));
}
