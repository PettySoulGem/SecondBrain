import * as SQLite from "expo-sqlite";

let dbPromise: Promise<SQLite.SQLiteDatabase> | null = null;

export function getDb(): Promise<SQLite.SQLiteDatabase> {
  if (!dbPromise) {
    dbPromise = SQLite.openDatabaseAsync("solar-field.db").then(async (db) => {
      await db.execAsync("PRAGMA journal_mode = WAL;");
      await db.execAsync(SCHEMA_SQL);
      return db;
    });
  }
  return dbPromise;
}

const SCHEMA_SQL = `
create table if not exists leads (
  id text primary key,
  assigned_user_id text not null,
  first_name text,
  last_name text,
  address text not null,
  lat real not null,
  lng real not null,
  phone text,
  email text,
  homeowner_status text default 'unknown',
  utility_company text,
  disposition text not null default 'unvisited',
  interest_level text,
  appointment_at text,
  notes text,
  shade_notes text,
  last_contact_at text,
  created_at text not null,
  updated_at text not null,
  dirty integer not null default 0
);

create table if not exists lead_activities (
  id text primary key,
  lead_id text not null,
  user_id text not null,
  type text not null,
  text text,
  gps_lat real,
  gps_lng real,
  created_at text not null,
  dirty integer not null default 0
);

create table if not exists tasks (
  id text primary key,
  lead_id text,
  assigned_user_id text not null,
  title text not null,
  due_at text,
  status text not null default 'open',
  created_at text not null,
  dirty integer not null default 0
);

create table if not exists photos (
  id text primary key,
  lead_id text not null,
  user_id text not null,
  local_uri text,
  file_path text,
  category text not null default 'other',
  created_at text not null,
  dirty integer not null default 0
);

create table if not exists outbox (
  id integer primary key autoincrement,
  entity text not null,
  entity_id text not null,
  op text not null,
  payload text not null,
  attempts integer not null default 0,
  last_error text,
  created_at text not null default (datetime('now'))
);
`;
