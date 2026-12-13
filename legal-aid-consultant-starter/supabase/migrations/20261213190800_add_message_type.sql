alter table public.messages
    add column message_type text not null default 'answer';

alter table public.messages
    add constraint messages_type_check
    check (message_type in ('answer', 'clarification'));
