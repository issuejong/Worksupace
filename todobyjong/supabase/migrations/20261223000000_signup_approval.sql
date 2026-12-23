begin;

create table public.todo_signup_admins (
    owner_id uuid primary key references public.todo_accounts (owner_id) on delete cascade
);
create table public.todo_signup_requests (
    owner_id uuid primary key references auth.users (id) on delete cascade,
    identifier text not null,
    requested_at timestamptz not null default now()
);
alter table public.todo_signup_admins enable row level security;
alter table public.todo_signup_requests enable row level security;
revoke all on public.todo_signup_admins, public.todo_signup_requests from public, anon, authenticated;

create function public.todo_queue_signup() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
    if new.email ~ '^[a-z0-9_]{3,64}@accounts[.]todobyjong[.]invalid$' then
        insert into public.todo_signup_requests (owner_id, identifier)
        values (new.id, split_part(new.email, '@', 1));
    end if;
    return new;
end;
$$;
revoke all on function public.todo_queue_signup() from public, anon, authenticated;
create trigger todo_queue_signup after insert on auth.users
for each row execute function public.todo_queue_signup();

create function public.todo_signup_requests_for_admin() returns jsonb
language plpgsql stable security definer set search_path = '' as $$
begin
    if not exists (select 1 from public.todo_signup_admins where owner_id = auth.uid()) then
        return jsonb_build_object('admin', false);
    end if;
    return jsonb_build_object('admin', true, 'requests',
        coalesce((select jsonb_agg(jsonb_build_object('id', owner_id, 'identifier', identifier)
            order by requested_at, owner_id) from public.todo_signup_requests), '[]'::jsonb));
end;
$$;

create function public.todo_approve_signup(request_id uuid) returns jsonb
language plpgsql security definer set search_path = '' as $$
begin
    if not exists (select 1 from public.todo_signup_admins where owner_id = auth.uid()) then
        raise exception '승인 권한이 없어요.' using errcode = '42501';
    end if;
    with approved as (
        delete from public.todo_signup_requests where owner_id = request_id returning owner_id
    )
    insert into public.todo_accounts (owner_id) select owner_id from approved on conflict do nothing;
    return '{}'::jsonb;
end;
$$;

revoke all on function public.todo_signup_requests_for_admin(), public.todo_approve_signup(uuid) from public, anon;
grant execute on function public.todo_signup_requests_for_admin(), public.todo_approve_signup(uuid) to authenticated;

-- Pending Auth accounts must not participate in social features via direct API calls.
create policy approved_members_only on public.todo_profiles as restrictive for all to authenticated
    using (exists (select 1 from public.todo_accounts)) with check (exists (select 1 from public.todo_accounts));
create policy approved_members_only on public.todo_friendships as restrictive for all to authenticated
    using (exists (select 1 from public.todo_accounts)) with check (exists (select 1 from public.todo_accounts));
create policy approved_members_only on public.todo_posts as restrictive for all to authenticated
    using (exists (select 1 from public.todo_accounts)) with check (exists (select 1 from public.todo_accounts));
create policy approved_members_only on public.todo_messages as restrictive for all to authenticated
    using (exists (select 1 from public.todo_accounts)) with check (exists (select 1 from public.todo_accounts));

commit;
