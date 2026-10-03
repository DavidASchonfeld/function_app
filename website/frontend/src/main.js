// Starts the website: loads fonts and styles, applies the saved theme, then mounts App.vue.
// Fonts are bundled (not loaded from a CDN) so the site works offline and leaks nothing.
import "@fontsource/source-serif-4/400.css";
import "@fontsource/source-serif-4/600.css";
import "@fontsource/ibm-plex-sans/400.css";
import "@fontsource/ibm-plex-sans/400-italic.css";
import "@fontsource/ibm-plex-sans/600.css";
import "@fontsource/ibm-plex-mono/400.css";

import "./styles/tokens.css";
import "./styles/base.css";
import "./styles/layout.css";
import "./styles/components.css";

import { createApp } from "vue";
import App from "./App.vue";
import { restoreTheme } from "./lib/theme.js";

restoreTheme();
createApp(App).mount("#app");
