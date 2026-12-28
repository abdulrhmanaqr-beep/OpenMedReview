-- OpenMedReview multi-user database setup
-- Run this entire file in Supabase Dashboard > SQL Editor > New query.
create extension if not exists pgcrypto;

create table if not exists public.projects (
  id uuid primary key default gen_random_uuid(),
  name text not null check (char_length(trim(name)) between 2 and 120),
  owner_id uuid not null references auth.users(id) on delete cascade,
  invite_code text not null unique,
  created_at timestamptz not null default now()
);

create table if not exists public.project_members (
  project_id uuid not null references public.projects(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  role text not null default 'reviewer' check (role in ('owner','reviewer')),
  joined_at timestamptz not null default now(),
  primary key (project_id, user_id)
);

create table if not exists public.studies (
  id uuid primary key default gen_random_uuid(),
  project_id uuid not null references public.projects(id) on delete cascade,
  title text not null,
  authors text not null default '',
  year text not null default '',
  doi text not null default '',
  abstract text not null default '',
  reviewer_1_decision text not null default 'Not screened'
    check (reviewer_1_decision in ('Not screened','Include','Exclude','Maybe')),
  reviewer_1_reason text not null default '',
  reviewer_2_decision text not null default 'Not screened'
    check (reviewer_2_decision in ('Not screened','Include','Exclude','Maybe')),
  reviewer_2_reason text not null default '',
  created_at timestamptz not null default now()
);

create index if not exists studies_project_id_idx on public.studies(project_id);
create index if not exists project_members_user_id_idx on public.project_members(user_id);

create or replace function public.is_project_member(target_project uuid)
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select exists (
    select 1 from public.project_members
    where project_id = target_project and user_id = (select auth.uid())
  );
$$;

create or replace function public.is_project_owner(target_project uuid)
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select exists (
    select 1 from public.projects
    where id = target_project and owner_id = (select auth.uid())
  );
$$;

alter table public.projects enable row level security;
alter table public.project_members enable row level security;
alter table public.studies enable row level security;

drop policy if exists "Members can view projects" on public.projects;
create policy "Members can view projects" on public.projects
for select to authenticated using (public.is_project_member(id));

drop policy if exists "Authenticated users create owned projects" on public.projects;
create policy "Authenticated users create owned projects" on public.projects
for insert to authenticated with check (owner_id = (select auth.uid()));

drop policy if exists "Owners update projects" on public.projects;
create policy "Owners update projects" on public.projects
for update to authenticated using (owner_id = (select auth.uid()))
with check (owner_id = (select auth.uid()));

drop policy if exists "Members can view membership" on public.project_members;
create policy "Members can view membership" on public.project_members
for select to authenticated using (public.is_project_member(project_id));

drop policy if exists "Users can join themselves" on public.project_members;
create policy "Users can join themselves" on public.project_members
for insert to authenticated with check (
  user_id = (select auth.uid())
  and (role = 'reviewer' or public.is_project_owner(project_id))
);

drop policy if exists "Owners remove members" on public.project_members;
create policy "Owners remove members" on public.project_members
for delete to authenticated using (public.is_project_owner(project_id));

drop policy if exists "Members read studies" on public.studies;
create policy "Members read studies" on public.studies
for select to authenticated using (public.is_project_member(project_id));

drop policy if exists "Members add studies" on public.studies;
create policy "Members add studies" on public.studies
for insert to authenticated with check (public.is_project_member(project_id));

drop policy if exists "Members update studies" on public.studies;
create policy "Members update studies" on public.studies
for update to authenticated using (public.is_project_member(project_id))
with check (public.is_project_member(project_id));

drop policy if exists "Owners delete studies" on public.studies;
create policy "Owners delete studies" on public.studies
for delete to authenticated using (public.is_project_owner(project_id));

create or replace function public.join_project_by_code(code text)
returns uuid
language plpgsql
security definer
set search_path = public
as $$
declare
  target_id uuid;
begin
  if auth.uid() is null then
    raise exception 'You must sign in first.';
  end if;

  select id into target_id from public.projects where invite_code = code;
  if target_id is null then
    raise exception 'Invalid invitation code.';
  end if;

  insert into public.project_members(project_id, user_id, role)
  values (target_id, auth.uid(), 'reviewer')
  on conflict (project_id, user_id) do nothing;

  return target_id;
end;
$$;

grant execute on function public.join_project_by_code(text) to authenticated;
grant select, insert, update, delete on public.projects to authenticated;
grant select, insert, delete on public.project_members to authenticated;
grant select, insert, update, delete on public.studies to authenticated;
