import { redirect } from '@sveltejs/kit';
import { resolve } from '$app/paths';

// The home page has no content of its own. #5 will send signed-in users to their lists.
export function load() {
	redirect(307, resolve('/(auth)/login'));
}
