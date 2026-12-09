begin;

create table public.todo_pinned_memos (
    owner_id uuid primary key references public.todo_accounts(owner_id) on delete cascade,
    body text not null check (char_length(body) <= 10000),
    revision bigint not null check (revision > 0)
);

alter table public.todo_pinned_memos enable row level security;
create policy own_pinned_memo on public.todo_pinned_memos to authenticated
    using (owner_id = (select auth.uid())) with check (owner_id = (select auth.uid()));
revoke all on public.todo_pinned_memos from public, anon, authenticated;
grant select, insert, update on public.todo_pinned_memos to authenticated;

create function public.todo_pinned_memo(payload jsonb default '{}'::jsonb) returns jsonb
language plpgsql security invoker set search_path = '' as $$
declare
    account_id uuid := auth.uid();
    expected bigint := (payload->>'revision')::bigint;
    memo_body text;
    memo_revision bigint;
    saved boolean;
begin
    if account_id is null or not exists (select 1 from public.todo_accounts where owner_id = account_id) then
        raise exception '로그인이 필요해요.' using errcode = '42501';
    end if;
    if payload ? 'body' then
        if expected is null or expected < 0 or coalesce(jsonb_typeof(payload->'body'), '') <> 'string' then
            raise exception '메모를 다시 확인해 주세요.' using errcode = '22023';
        end if;
        if expected = 0 then
            insert into public.todo_pinned_memos (owner_id, body, revision)
                values (account_id, payload->>'body', 1) on conflict (owner_id) do nothing
                returning body, revision into memo_body, memo_revision;
        else
            update public.todo_pinned_memos set body = payload->>'body', revision = expected + 1
                where owner_id = account_id and revision = expected
                returning body, revision into memo_body, memo_revision;
        end if;
        saved := found;
    end if;
    if memo_revision is null then
        select body, revision into memo_body, memo_revision from public.todo_pinned_memos where owner_id = account_id;
    end if;
    return jsonb_build_object('body', coalesce(memo_body, ''), 'revision', coalesce(memo_revision, 0), 'saved', saved);
end;
$$;

revoke execute on function public.todo_pinned_memo(jsonb) from public, anon, authenticated;
grant execute on function public.todo_pinned_memo(jsonb) to authenticated;
commit;
