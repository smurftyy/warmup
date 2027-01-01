import { redirect } from '@sveltejs/kit';
import { resolve } from '$app/paths';

// The home page has no content of its own. Signed-out visitors are sent on from the lists to login.
export function load() {
	redirect(307, resolve('/(app)/lists'));
}
