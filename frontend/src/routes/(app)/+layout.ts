import { redirect } from '@sveltejs/kit';
import { resolve } from '$app/paths';
import { currentUser } from '#lib/auth/session.ts';

/** Signed-in users only. Nothing in this group shows until the server has answered. */
export async function load() {
	const user = await currentUser();
	if (!user) redirect(307, resolve('/(auth)/login'));
	return { user };
}
