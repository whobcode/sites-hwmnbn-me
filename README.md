# sites.hwmnbn.me

Cloudflare Worker for `sites.hwmnbn.me`.

## Setup

```sh
npm install
npm run dev      # local dev at http://localhost:8787
```

## Deploy

The custom-domain route for `sites.hwmnbn.me` is commented out in
`wrangler.jsonc`. Uncomment it when you're ready, then:

```sh
npm run deploy
```

## Layout

- `src/index.js` – Worker entry (`/health` returns `{ ok: true }`)
- `wrangler.jsonc` – Worker config
