begin;

create table public.todo_profiles (
    owner_id uuid primary key references public.todo_accounts(owner_id) on delete cascade,
    handle text not null unique check (handle ~ '^[a-z0-9_]{3,24}$'),
    display_name text not null check (char_length(btrim(display_name)) between 1 and 40)
);

create table public.todo_friendships (
    requester uuid not null references public.todo_profiles(owner_id) on delete cascade,
    recipient uuid not null references public.todo_profiles(owner_id) on delete cascade,
    accepted boolean not null default false,
    check (requester <> recipient),
    primary key (requester, recipient)
);

create unique index todo_friendships_pair on public.todo_friendships
    (least(requester, recipient), greatest(requester, recipient));
create index todo_friendships_recipient on public.todo_friendships(recipient);

create table public.todo_posts (
    id uuid primary key default gen_random_uuid(),
    author_id uuid not null references public.todo_profiles(owner_id) on delete cascade,
    body text not null check (char_length(btrim(body)) between 1 and 1000),
    created_at timestamptz not null default now()
);

create table public.todo_messages (
    id uuid primary key default gen_random_uuid(),
    sender uuid not null references public.todo_profiles(owner_id) on delete cascade,
    recipient uuid not null references public.todo_profiles(owner_id) on delete cascade,
    body text not null check (char_length(btrim(body)) between 1 and 1000),
    created_at timestamptz not null default now()
);

create index todo_posts_recent on public.todo_posts(created_at desc, id);
create index todo_messages_sender on public.todo_messages(sender, recipient, created_at desc);
create index todo_messages_recipient on public.todo_messages(recipient, sender, created_at desc);

alter table public.todo_profiles enable row level security;
alter table public.todo_friendships enable row level security;
alter table public.todo_posts enable row level security;
alter table public.todo_messages enable row level security;

revoke all on public.todo_profiles, public.todo_friendships, public.todo_posts, public.todo_messages
    from public, anon, authenticated;
grant select on public.todo_profiles, public.todo_friendships, public.todo_posts, public.todo_messages to authenticated;
grant insert (owner_id, handle, display_name), update (handle, display_name), delete on public.todo_profiles to authenticated;
grant insert (requester, recipient), update (accepted), delete on public.todo_friendships to authenticated;
grant insert (author_id, body), delete on public.todo_posts to authenticated;
grant insert (sender, recipient, body) on public.todo_messages to authenticated;

create policy members_read_profiles on public.todo_profiles for select to authenticated
    using (exists (select 1 from public.todo_accounts));
create policy owners_insert_profile on public.todo_profiles for insert to authenticated
    with check (owner_id = (select auth.uid()));
create policy owners_edit_profile on public.todo_profiles for update to authenticated
    using (owner_id = (select auth.uid())) with check (owner_id = (select auth.uid()));
create policy owners_delete_profile on public.todo_profiles for delete to authenticated
    using (owner_id = (select auth.uid()));

create policy participants_read_friendships on public.todo_friendships for select to authenticated
    using ((select auth.uid()) in (requester, recipient));
create policy request_own_friendship on public.todo_friendships for insert to authenticated
    with check (requester = (select auth.uid()) and not accepted);
create policy recipient_accepts_friendship on public.todo_friendships for update to authenticated
    using (recipient = (select auth.uid()) and not accepted)
    with check (recipient = (select auth.uid()) and accepted);
create policy participant_removes_friendship on public.todo_friendships for delete to authenticated
    using ((select auth.uid()) in (requester, recipient));

create policy members_read_feed on public.todo_posts for select to authenticated
    using (exists (select 1 from public.todo_accounts));
create policy owners_publish_post on public.todo_posts for insert to authenticated
    with check (author_id = (select auth.uid()));
create policy owners_delete_post on public.todo_posts for delete to authenticated
    using (author_id = (select auth.uid()));

create policy participants_read_messages on public.todo_messages for select to authenticated
    using ((select auth.uid()) in (sender, recipient));
create policy friends_send_messages on public.todo_messages for insert to authenticated
    with check (
        sender = (select auth.uid())
        and exists (
            select 1 from public.todo_friendships f
            where f.accepted and
                ((f.requester = sender and f.recipient = todo_messages.recipient)
                  or (f.recipient = sender and f.requester = todo_messages.recipient))
        )
    );

commit;
