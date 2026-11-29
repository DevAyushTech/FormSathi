-- Ensure PostgREST roles have SQL privileges in addition to the existing RLS policies.
-- Policies alone do not grant table privileges. This migration is safe to reapply.

grant usage on schema public to authenticated;
grant select, insert, update, delete on table
  public.profiles,
  public.documents,
  public.document_analyses,
  public.chat_sessions,
  public.chat_messages
to authenticated;

grant usage, select on all sequences in schema public to authenticated;

-- Keep future tables usable by authenticated requests while RLS remains mandatory.
alter default privileges in schema public
  grant select, insert, update, delete on tables to authenticated;
alter default privileges in schema public
  grant usage, select on sequences to authenticated;
