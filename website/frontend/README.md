# frontend

The website: a chat with one agent at a time (the Fossils Genie Agent today; more Genie Agents and
Microsoft Foundry agents later). Vue 3 + Vite, plain JavaScript.

## Run it

Usually from `website/` (one level up), which runs the backend too. See the main README:

```bash
npm run dev     # backend + this dev server: http://localhost:5173, reloads on save
npm start       # build, then the Function App serves the site: http://localhost:7071
```

On its own, from this folder: `npm run dev` (dev server only) or `npm run build`. The build goes straight
into `../backend/static/`, where FastAPI serves it at `/` (locally and in Azure).

If the backend can't be reached, the site switches to **demo mode** and shows saved answers from
`src/lib/demo.js`, so the design can be shown without Databricks.

## How it's organized

New to Vue? [docs/vue-basics.md](../../docs/vue-basics.md) explains how to read the `.vue` files.

The code is split so Vue could be swapped back to plain HTML/CSS/JS by rewriting only the components:

```
src/lib/          framework-free logic (never imports Vue)
  api.js            calls /api/agents; passes on ?code= (the Azure function key)
  conversations.js  one conversation per agent: questions, answers, errors, retry
  demo.js           saved sample conversation for demo mode
  richtext.js       reads the bit of Markdown agents write (paragraphs, lists, bold), safely
  format.js         numbers and column names for people
  config.js         site name, labels per kind of agent
  agents.js, theme.js
src/styles/       plain CSS: tokens.css (all colors and fonts, shared sizes, light and dark), then
                  base, layout and components (one block per component)
src/components/   .vue files that only render and pass events to src/lib/
src/App.vue       the page: loads agents (or demo mode) and wires everything together
```

## UI rules

- Easy to use and to understand: plain words, every state visible (empty, waiting, answered, error).
- Accessible (WCAG 2.2 AA): keyboard-only use, visible focus, 4.5:1 text contrast in light and dark
  mode, labelled controls, new answers announced to screen readers, reduced motion respected.
- Very easy to read: 17px body text, lines of about 70 characters, numbers formatted (41,212).
- The look is a natural-history archive: warm paper tones, serif headings, one ochre accent.
- **To change the look (colors, fonts, sizes), edit `src/styles/tokens.css`**, not the component styles.
  See [docs/vue-basics.md](../../docs/vue-basics.md), "Changing the look".
