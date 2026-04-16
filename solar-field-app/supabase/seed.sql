-- Seed a handful of leads for local dev.
-- Replace :user_id with your auth user's uuid before running.
-- Example: psql "$DB_URL" -v user_id="'00000000-0000-0000-0000-000000000000'" -f seed.sql

insert into public.leads (assigned_user_id, first_name, last_name, address, lat, lng, disposition, homeowner_status)
values
  (:user_id, 'Jane',  'Rivera',   '410 Maple St, Austin, TX',    30.2711, -97.7437, 'unvisited',       'owner'),
  (:user_id, 'Marcus','Okafor',   '1820 E 6th St, Austin, TX',   30.2631, -97.7278, 'no_answer',       'owner'),
  (:user_id, 'Priya', 'Shah',     '2100 Guadalupe, Austin, TX',  30.2849, -97.7407, 'contacted',       'renter'),
  (:user_id, 'Sam',   'Bell',     '905 W 12th St, Austin, TX',   30.2767, -97.7533, 'appointment_set', 'owner'),
  (:user_id, 'Dana',  'Chen',     '55 Rainey St, Austin, TX',    30.2605, -97.7396, 'not_interested',  'owner');
