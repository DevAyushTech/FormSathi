alter table public.documents
  add column if not exists document_payload jsonb not null default '{}'::jsonb;
alter table public.documents
  add column if not exists storage_path text;
create index if not exists documents_owner_id_idx on public.documents(owner_id,id);
