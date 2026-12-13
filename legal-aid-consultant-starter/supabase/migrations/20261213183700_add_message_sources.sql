alter table public.messages
    add column sources jsonb not null default '[]'::jsonb;

alter table public.messages
    add constraint messages_sources_array_check
    check (jsonb_typeof(sources) = 'array');
