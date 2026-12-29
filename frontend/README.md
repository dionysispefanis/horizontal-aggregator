# Frontend

React user interface of the Horizontal Aggregator (Vite, React, TypeScript).
It only talks to the REST API in `../api`.

## Run it locally

You need Node.js 22.12 or newer. The API must be running (see `../api/README.md`).

```
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

Other commands:

| Command | Purpose |
|---|---|
| `npm run build` | Type-check and build for production (`dist/`) |
| `npm run lint` | Run ESLint |

## Settings

The API address is `http://127.0.0.1:8000`. To use another one, create
`frontend/.env` with:

```
VITE_API_URL=http://127.0.0.1:8000
```

The API only accepts requests from `localhost:5173` and `127.0.0.1:5173`.

## Pages

| Address | Page |
|---|---|
| `/` | Search: search box, filters, sorting, results list, pagination |
| `/profiles/:id` | Profile details, similar profiles, potential partners (coming) |
| `/analytics` | Number of profiles per source, type, industry and region |

Everything the user chooses on the search page (text, filters, sorting, page)
is kept in the address, so the Back button and shared links show the same results.

## Code layout

| File | Role |
|---|---|
| `src/api.ts` | Calls to the API |
| `src/types.ts` | TypeScript types of the API responses |
| `src/pages/` | The three pages |
| `src/App.tsx` | Menu and the mapping of addresses to pages |
| `src/index.css` | All styles (plain CSS) |