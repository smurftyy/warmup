export type Theme = 'light' | 'dark';

/** Also read by the scripts in app.html and error.html, which run before this file has loaded. */
const STORAGE_KEY = 'theme';

/** The theme on the screen. Follows the device until the user picks one. */
class ThemeSetting {
	current = $state<Theme>('light');
	/** Kept here too, because the browser can refuse to store it. */
	#chosen = savedTheme();

	constructor() {
		const device = matchMedia('(prefers-color-scheme: dark)');
		const follow = () => this.#show(this.#chosen ?? (device.matches ? 'dark' : 'light'));
		follow();
		device.addEventListener('change', follow);
	}

	toggle(): void {
		this.#chosen = this.current === 'dark' ? 'light' : 'dark';
		this.#show(this.#chosen);
		try {
			localStorage.setItem(STORAGE_KEY, this.#chosen);
		} catch {
			// Storage is blocked or full, so the choice lasts until the page is closed.
		}
	}

	/** Returns the version of something, such as an image, for the current theme. */
	pick<T>(light: T, dark: T): T {
		return this.current === 'dark' ? dark : light;
	}

	#show(theme: Theme): void {
		this.current = theme;
		document.documentElement.dataset.theme = theme;
		// The browser's own bars. Both colours are on the tag in app.html.
		const bars = document.querySelector<HTMLMetaElement>('meta[name="theme-color"]');
		if (bars) bars.content = bars.dataset[theme] ?? bars.content;
	}
}

function savedTheme(): Theme | undefined {
	try {
		const saved = localStorage.getItem(STORAGE_KEY);
		return saved === 'light' || saved === 'dark' ? saved : undefined;
	} catch {
		return undefined;
	}
}

export const theme = new ThemeSetting();
