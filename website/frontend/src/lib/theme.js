// Light/dark theme. By default the site follows the system setting; the header's toggle
// overrides it and the choice is remembered in this browser. tokens.css reads the
// data-theme attribute this sets on <html>.

const STORAGE_KEY = "theme";
const darkQuery = window.matchMedia("(prefers-color-scheme: dark)");

// localStorage can throw (private windows, blocked storage); the theme then just isn't remembered.
function readStoredTheme() {
  try {
    return localStorage.getItem(STORAGE_KEY);
  } catch {
    return null;
  }
}

/** The theme in use right now: "light" or "dark". */
export function currentTheme() {
  return readStoredTheme() ?? (darkQuery.matches ? "dark" : "light");
}

export function applyTheme(theme) {
  document.documentElement.dataset.theme = theme;
  try {
    localStorage.setItem(STORAGE_KEY, theme);
  } catch {
    // Not remembered; it still applies to this visit.
  }
}

/** Apply a remembered choice when the page loads (if there is one). */
export function restoreTheme() {
  const stored = readStoredTheme();
  if (stored) document.documentElement.dataset.theme = stored;
}
