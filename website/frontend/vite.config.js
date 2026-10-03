// Vite builds the website straight into backend/static/, where FastAPI serves it at "/"
// (see backend/api/main.py). backend/ is what gets deployed, so the build ships with it.
import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";

// Where the Function App runs locally (npm start in backend/).
const LOCAL_BACKEND_URL = "http://localhost:7071";

export default defineConfig({
  plugins: [vue()],
  build: {
    outDir: "../backend/static",
    // The folder is outside frontend/, so Vite only clears out the old build when told to.
    emptyOutDir: true,
  },
  server: {
    // During `npm run dev` the page and the API are on different ports. Forwarding /api to the
    // backend keeps them on one origin, the same as in production, so no CORS setup is needed.
    proxy: { "/api": LOCAL_BACKEND_URL },
  },
});
