create function public.todo_delete_category(source_id uuid, destination_id uuid) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
    account_id uuid := auth.uid();
begin
    if account_id is null or not exists (select 1 from public.todo_accounts where owner_id = account_id) then
        raise exception '로그인이 필요해요.' using errcode = '28000';
    end if;

    perform id from public.todo_categories
        where owner_id = account_id and id in (source_id, destination_id)
        order by id for update;

    if not exists (select 1 from public.todo_categories where owner_id = account_id and id = source_id) then
        return '{}'::jsonb;
    end if;
    if source_id = destination_id or not exists (
        select 1 from public.todo_categories where owner_id = account_id and id = destination_id
    ) then
        raise exception '옮길 카테고리가 없어요. 목록을 새로고침해 주세요.' using errcode = '22023';
    end if;

    update public.todo_tasks set category_id = destination_id
        where owner_id = account_id and category_id = source_id;
    update public.todo_routines set category_id = destination_id
        where owner_id = account_id and category_id = source_id;
    delete from public.todo_categories where owner_id = account_id and id = source_id;
    return '{}'::jsonb;
end;
$$;

revoke all on function public.todo_delete_category(uuid, uuid) from public, anon;
grant execute on function public.todo_delete_category(uuid, uuid) to authenticated;
