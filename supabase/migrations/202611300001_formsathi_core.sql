-- FormSathi Supabase foundation: private user-owned metadata and document storage.
-- Apply in Supabase SQL Editor or through the Supabase CLI migrations.

create extension if not exists pgcrypto;

create table if not exists public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  display_name text,
  preferred_language text not null default 'en',
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.documents (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references auth.users(id) on delete cascade,
  original_filename text not null,
  mime_type text not null,
  file_size bigint not null check (file_size > 0),
  storage_path text not null unique,
  processing_status text not null default 'uploaded'
    check (processing_status in ('uploaded','processing','completed','partial','failed')),
  extracted_text text,
  extraction_metadata jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.document_analyses (
  id uuid primary key default gen_random_uuid(),
  document_id uuid not null references public.documents(id) on delete cascade,
  owner_id uuid not null references auth.users(id) on delete cascade,
  status text not null check (status in ('processing','completed','partial','failed')),
  provider text,
  model text,
  result jsonb,
  warnings jsonb not null default '[]'::jsonb,
  error_message text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.chat_sessions (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references auth.users(id) on delete cascade,
  title text not null default 'New conversation',
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.chat_messages (
  id uuid primary key default gen_random_uuid(),
  session_id uuid not null references public.chat_sessions(id) on delete cascade,
  owner_id uuid not null references auth.users(id) on delete cascade,
  role text not null check (role in ('user','assistant')),
  content text not null check (length(content) between 1 and 12000),
  created_at timestamptz not null default now()
);

create index if not exists documents_owner_created_idx on public.documents(owner_id, created_at desc);
create index if not exists analyses_owner_created_idx on public.document_analyses(owner_id, created_at desc);
create index if not exists chat_sessions_owner_updated_idx on public.chat_sessions(owner_id, updated_at desc);
create index if not exists chat_messages_session_created_idx on public.chat_messages(session_id, created_at);

alter table public.profiles enable row level security;
alter table public.documents enable row level security;
alter table public.document_analyses enable row level security;
alter table public.chat_sessions enable row level security;
alter table public.chat_messages enable row level security;

drop policy if exists "profiles own row" on public.profiles;
create policy "profiles own row" on public.profiles for all using (auth.uid() = id) with check (auth.uid() = id);

drop policy if exists "documents own rows" on public.documents;
create policy "documents own rows" on public.documents for all using (auth.uid() = owner_id) with check (auth.uid() = owner_id);

drop policy if exists "analyses own rows" on public.document_analyses;
create policy "analyses own rows" on public.document_analyses for all using (auth.uid() = owner_id) with check (auth.uid() = owner_id);

drop policy if exists "chat sessions own rows" on public.chat_sessions;
create policy "chat sessions own rows" on public.chat_sessions for all using (auth.uid() = owner_id) with check (auth.uid() = owner_id);

drop policy if exists "chat messages own rows" on public.chat_messages;
create policy "chat messages own rows" on public.chat_messages for all using (auth.uid() = owner_id) with check (auth.uid() = owner_id);

-- Private bucket; user paths must begin with their auth UID.
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('user-documents', 'user-documents', false, 10485760, array['application/pdf','image/jpeg','image/png'])
on conflict (id) do update set public=false, file_size_limit=10485760,
  allowed_mime_types=array['application/pdf','image/jpeg','image/png'];

drop policy if exists "user can access own document objects" on storage.objects;
create policy "user can access own document objects" on storage.objects
for all to authenticated
using (bucket_id='user-documents' and (storage.foldername(name))[1]=auth.uid()::text)
with check (bucket_id='user-documents' and (storage.foldername(name))[1]=auth.uid()::text);

-- Create a profile automatically on signup.
create or replace function public.handle_new_user()
returns trigger language plpgsql security definer set search_path=public
as $$
begin
  insert into public.profiles(id, display_name)
  values (new.id, coalesce(new.raw_user_meta_data->>'display_name', new.raw_user_meta_data->>'full_name'))
  on conflict (id) do nothing;
  return new;
end;
$$;

drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created after insert on auth.users
for each row execute procedure public.handle_new_user();
