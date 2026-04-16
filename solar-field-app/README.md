# Solar Field — MVP (Phase 1)

Mobile-first field tool for door-to-door solar reps. Phase 1 focuses on the canvassing loop:
map → lead → disposition → notes → follow-up, with offline-first storage and a clean service
layer so Phase 2 (voice + AI) and Phase 3 (Sun View) can drop in without UI rewrites.

## Stack

- React Native + Expo SDK 52 (Expo Router, typed routes)
- TypeScript strict
- Mapbox via `@rnmapbox/maps`
- Supabase (Auth + Postgres + Storage) behind a service module
- `expo-sqlite` local cache + mutation outbox for offline writes
- Zustand for state, NativeWind for styling, `react-hook-form` + `zod` for forms
- `suncalc` for Phase 3 Sun View math

## Folder layout

```
app/                   # Expo Router screens
  (auth)/login.tsx
  (tabs)/map.tsx, leads.tsx, tasks.tsx, settings.tsx
  lead/[id]/index.tsx  # lead detail
  lead/[id]/sun.tsx    # Phase 3 stub
  lead/[id]/record.tsx # Phase 2 stub
src/
  components/          # Screen, Button, DispositionPill
  features/            # leads/, map/, auth/, tasks/
  services/            # supabase, maps, sun, transcription, storage
  db/                  # local SQLite schema, outbox, sync
  stores/              # zustand stores (auth, leads, tasks)
  types/               # Lead, Task, Activity
  data/                # mock seed data for demo mode
supabase/
  migrations/0001_init.sql
  seed.sql
```

## Setup

1. Install deps:
   ```bash
   cd solar-field-app
   npm install
   ```

2. Create a Supabase project, then:
   ```bash
   cp .env.example .env
   # fill in EXPO_PUBLIC_SUPABASE_URL and EXPO_PUBLIC_SUPABASE_ANON_KEY
   ```

3. Apply the schema:
   ```bash
   # Either via the Supabase SQL editor:
   #   paste supabase/migrations/0001_init.sql
   # Or via the CLI:
   supabase db reset
   ```

4. Create two private storage buckets in the Supabase dashboard: `lead-photos` and
   `lead-audio`.

5. Get a Mapbox account and put the public token in `.env` as
   `EXPO_PUBLIC_MAPBOX_ACCESS_TOKEN`. Put the secret download token in
   `MAPBOX_DOWNLOAD_TOKEN` and copy it into `app.json` under the `@rnmapbox/maps`
   plugin config when building.

6. Run:
   ```bash
   npm start
   ```

### Demo mode (no backend)

If `EXPO_PUBLIC_SUPABASE_URL` is unset, the login screen bypasses auth and the app
renders with mock leads from `src/data/mockLeads.ts`. Handy for poking at the UI before
the backend is wired.

## What's in Phase 1

- Auth via Supabase email + password (with demo-mode bypass)
- Map tab with color-coded lead pins
- Leads tab: scrollable list with disposition pills
- Lead detail: notes, disposition bottom sheet, quick 24h follow-up
- Tasks tab: follow-ups with mark-done
- Settings tab: session info, backend status, sign out
- Offline SQLite schema + outbox queue (wired, ready for Phase 1.5 repository refactor)
- Sun View stub showing sunrise/sunset/solar-noon/azimuth for the lead's coordinates

## Deferred

- **Phase 2** — Audio capture, transcription (Deepgram or Whisper), AI conversation summary,
  per-lead consent flow.
- **Phase 3** — Full Sun View (compass dial, sun-path arc, shade capture).
- **Phase 4** — Team features, lead assignment, manager analytics.

## Verification

- `npm run typecheck` passes.
- `npm start` launches; iOS simulator and Android emulator both render the map with seeded
  leads.
- Tapping a pin opens the lead detail screen; changing disposition updates the pin color
  when you return to the map.
- Creating a 24h follow-up adds it to the Tasks tab.
- With Supabase configured, apply `supabase/migrations/0001_init.sql`, seed with
  `supabase/seed.sql`, and verify rows appear in the Supabase table editor.

## Compliance note

Phase 1 ships zero recording surface — only text notes. When Phase 2 lands, live conversation
recording will be opt-in per lead with timestamped consent metadata stored on
`audio_records.consent_status`. The default Phase 2 workflow is **post-conversation voice
notes**, not live recording.
