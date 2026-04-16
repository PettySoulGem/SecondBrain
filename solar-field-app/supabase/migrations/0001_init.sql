-- Solar Field MVP — Phase 1 schema
-- Scope: single-rep data, scoped by auth.uid(). Team features land in Phase 4.

create extension if not exists "pgcrypto";

-- ---------- enums ----------
create type lead_disposition as enum (
  'unvisited',
  'no_answer',
  'contacted',
  'appointment_set',
  'not_interested',
  'bad_fit'
);

create type homeowner_status as enum ('owner', 'renter', 'unknown');

create type interest_level as enum ('cold', 'warm', 'hot');

create type activity_type as enum (
  'note',
  'disposition_change',
  'photo_added',
  'task_created',
  'call',
  'knock'
);

create type task_status as enum ('open', 'done', 'cancelled');

create type photo_category as enum ('roof', 'shade', 'utility_bill', 'other');

-- ---------- leads ----------
create table public.leads (
  id uuid primary key default gen_random_uuid(),
  assigned_user_id uuid not null references auth.users(id) on delete cascade,
  first_name text,
  last_name text,
  address text not null,
  lat double precision not null,
  lng double precision not null,
  phone text,
  email text,
  homeowner_status homeowner_status default 'unknown',
  utility_company text,
  disposition lead_disposition not null default 'unvisited',
  interest_level interest_level,
  appointment_at timestamptz,
  notes text,
  shade_notes text,
  last_contact_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create index leads_assigned_user_id_idx on public.leads(assigned_user_id);
create index leads_disposition_idx on public.leads(disposition);
create index leads_geo_idx on public.leads(lat, lng);

-- ---------- lead_activities ----------
create table public.lead_activities (
  id uuid primary key default gen_random_uuid(),
  lead_id uuid not null references public.leads(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  type activity_type not null,
  text text,
  gps_lat double precision,
  gps_lng double precision,
  created_at timestamptz not null default now()
);

create index lead_activities_lead_id_idx on public.lead_activities(lead_id);

-- ---------- tasks ----------
create table public.tasks (
  id uuid primary key default gen_random_uuid(),
  lead_id uuid references public.leads(id) on delete cascade,
  assigned_user_id uuid not null references auth.users(id) on delete cascade,
  title text not null,
  due_at timestamptz,
  status task_status not null default 'open',
  created_at timestamptz not null default now()
);

create index tasks_assigned_user_id_idx on public.tasks(assigned_user_id);
create index tasks_lead_id_idx on public.tasks(lead_id);

-- ---------- photos ----------
create table public.photos (
  id uuid primary key default gen_random_uuid(),
  lead_id uuid not null references public.leads(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  file_path text not null,
  category photo_category not null default 'other',
  created_at timestamptz not null default now()
);

create index photos_lead_id_idx on public.photos(lead_id);

-- ---------- phase 2/3 placeholders (not wired in app yet) ----------
create table public.audio_records (
  id uuid primary key default gen_random_uuid(),
  lead_id uuid not null references public.leads(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  file_path text not null,
  recording_type text not null check (recording_type in ('voice_note', 'conversation')),
  duration_seconds integer,
  transcript text,
  ai_summary jsonb,
  consent_status jsonb,
  created_at timestamptz not null default now()
);

create table public.property_sun_data (
  id uuid primary key default gen_random_uuid(),
  lead_id uuid not null references public.leads(id) on delete cascade,
  date date not null,
  sunrise_time timestamptz,
  sunset_time timestamptz,
  solar_noon timestamptz,
  sun_path_json jsonb,
  source text,
  created_at timestamptz not null default now(),
  unique (lead_id, date)
);

-- ---------- updated_at trigger ----------
create or replace function public.tg_set_updated_at()
returns trigger language plpgsql as $$
begin
  new.updated_at = now();
  return new;
end;
$$;

create trigger leads_set_updated_at
  before update on public.leads
  for each row execute function public.tg_set_updated_at();

-- ---------- RLS ----------
alter table public.leads enable row level security;
alter table public.lead_activities enable row level security;
alter table public.tasks enable row level security;
alter table public.photos enable row level security;
alter table public.audio_records enable row level security;
alter table public.property_sun_data enable row level security;

create policy "leads_owner" on public.leads
  for all using (assigned_user_id = auth.uid())
  with check (assigned_user_id = auth.uid());

create policy "activities_owner" on public.lead_activities
  for all using (user_id = auth.uid())
  with check (user_id = auth.uid());

create policy "tasks_owner" on public.tasks
  for all using (assigned_user_id = auth.uid())
  with check (assigned_user_id = auth.uid());

create policy "photos_owner" on public.photos
  for all using (user_id = auth.uid())
  with check (user_id = auth.uid());

create policy "audio_owner" on public.audio_records
  for all using (user_id = auth.uid())
  with check (user_id = auth.uid());

create policy "sun_via_lead" on public.property_sun_data
  for all using (
    exists (select 1 from public.leads l where l.id = lead_id and l.assigned_user_id = auth.uid())
  )
  with check (
    exists (select 1 from public.leads l where l.id = lead_id and l.assigned_user_id = auth.uid())
  );

-- ---------- storage buckets ----------
-- Run separately via Supabase dashboard or CLI:
-- insert into storage.buckets (id, name, public) values ('lead-photos', 'lead-photos', false);
-- insert into storage.buckets (id, name, public) values ('lead-audio',  'lead-audio',  false);
