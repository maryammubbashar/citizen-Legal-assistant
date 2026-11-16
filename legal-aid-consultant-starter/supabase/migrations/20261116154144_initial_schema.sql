create table public.legal_categories (
    slug text primary key check (slug ~ '^[a-z0-9-]+$'),
    labels jsonb not null
        check (
            jsonb_typeof(labels) = 'object'
            and labels ? 'en'
            and jsonb_typeof(labels->'en') = 'string'
            and char_length(labels->>'en') between 1 and 100
        ),
    sort_order smallint not null unique check (sort_order >= 0),
    is_active boolean not null default true,
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

create table public.profiles (
    id uuid primary key references auth.users (id) on delete cascade,
    preferred_language text not null default 'en'
        check (preferred_language in ('en', 'ur', 'ur-Latn', 'pa')),
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

create table public.conversations (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null references auth.users (id) on delete cascade,
    category_slug text references public.legal_categories (slug) on delete set null,
    category_confidence numeric(4, 3) not null default 0
        check (category_confidence between 0 and 1),
    category_source text not null default 'ai'
        check (category_source in ('ai', 'user')),
    language text not null default 'en'
        check (language in ('en', 'ur', 'ur-Latn', 'pa')),
    title text not null default 'New consultation'
        check (char_length(title) between 1 and 160),
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

create table public.messages (
    id uuid primary key default gen_random_uuid(),
    conversation_id uuid not null references public.conversations (id) on delete cascade,
    role text not null check (role in ('user', 'assistant')),
    content text not null check (char_length(content) between 1 and 20000),
    created_at timestamptz not null default now()
);

create table public.feedback (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null references auth.users (id) on delete cascade,
    message_id uuid not null references public.messages (id) on delete cascade,
    helpful boolean not null,
    comment text check (comment is null or char_length(comment) <= 500),
    created_at timestamptz not null default now()
);

create index legal_categories_active_order_idx
    on public.legal_categories (sort_order, slug)
    where is_active;

create index conversations_owner_updated_idx
    on public.conversations (user_id, updated_at desc, id desc);

create index conversations_category_slug_idx
    on public.conversations (category_slug)
    where category_slug is not null;

create index messages_conversation_created_idx
    on public.messages (conversation_id, created_at, id);

create index feedback_owner_created_idx
    on public.feedback (user_id, created_at desc, id desc);

create index feedback_message_id_idx
    on public.feedback (message_id);

create function public.set_updated_at()
returns trigger
language plpgsql
set search_path = pg_catalog, public
as $$
begin
    new.updated_at = now();
    return new;
end;
$$;

create trigger legal_categories_set_updated_at
    before update on public.legal_categories
    for each row execute function public.set_updated_at();

create trigger profiles_set_updated_at
    before update on public.profiles
    for each row execute function public.set_updated_at();

create trigger conversations_set_updated_at
    before update on public.conversations
    for each row execute function public.set_updated_at();

insert into public.legal_categories
    (slug, labels, sort_order)
values
    (
        'tenant-property',
        '{"en": "Tenant & Property Law", "ur": "کرایہ داری اور جائیداد کا قانون", "ur-Latn": "Kirayedari aur jaidad ka qanoon", "pa": "کرایہ تے جائیداد دا قانون"}'::jsonb,
        1
    ),
    (
        'family',
        '{"en": "Family Law", "ur": "خاندانی قانون", "ur-Latn": "Khandani qanoon", "pa": "خاندانی قانون"}'::jsonb,
        2
    ),
    (
        'employer-labour',
        '{"en": "Employer & Labour Law", "ur": "آجر اور مزدوروں سے متعلق قانون", "ur-Latn": "Aajir aur mazdooron se mutaliq qanoon", "pa": "مالک تے مزدوراں نال متعلق قانون"}'::jsonb,
        3
    );

alter table public.legal_categories enable row level security;
alter table public.profiles enable row level security;
alter table public.conversations enable row level security;
alter table public.messages enable row level security;
alter table public.feedback enable row level security;

alter table public.legal_categories force row level security;
alter table public.profiles force row level security;
alter table public.conversations force row level security;
alter table public.messages force row level security;
alter table public.feedback force row level security;

grant select on public.legal_categories to anon, authenticated;
grant usage on schema public to anon, authenticated;
grant select, insert, update on public.profiles to authenticated;
grant select, insert, update on public.conversations to authenticated;
grant select, insert on public.messages to authenticated;
grant select, insert on public.feedback to authenticated;

create policy legal_categories_read_active
    on public.legal_categories
    for select
    to anon, authenticated
    using (is_active);

create policy profiles_read_own
    on public.profiles
    for select
    to authenticated
    using (id = (select auth.uid()));

create policy profiles_insert_own
    on public.profiles
    for insert
    to authenticated
    with check (id = (select auth.uid()));

create policy profiles_update_own
    on public.profiles
    for update
    to authenticated
    using (id = (select auth.uid()))
    with check (id = (select auth.uid()));

create policy conversations_owner_all
    on public.conversations
    for all
    to authenticated
    using (user_id = (select auth.uid()))
    with check (user_id = (select auth.uid()));

create policy messages_conversation_owner_all
    on public.messages
    for all
    to authenticated
    using (
        exists (
            select 1
            from public.conversations
            where conversations.id = messages.conversation_id
              and conversations.user_id = (select auth.uid())
        )
    )
    with check (
        exists (
            select 1
            from public.conversations
            where conversations.id = messages.conversation_id
              and conversations.user_id = (select auth.uid())
        )
    );

create policy feedback_owner_all
    on public.feedback
    for all
    to authenticated
    using (user_id = (select auth.uid()))
    with check (
        user_id = (select auth.uid())
        and exists (
            select 1
            from public.messages
            join public.conversations
              on conversations.id = messages.conversation_id
            where messages.id = feedback.message_id
              and messages.role = 'assistant'
              and conversations.user_id = (select auth.uid())
        )
    );
