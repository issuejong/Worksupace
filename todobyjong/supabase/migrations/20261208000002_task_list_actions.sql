begin;

create function public.todo_list_action(kind text, payload jsonb) returns jsonb
language plpgsql security invoker set search_path = '' as $$
declare
    account_id uuid := auth.uid();
    source_day date := (payload->>'source_day')::date;
    target_day date := (payload->>'target_day')::date;
    category uuid := (payload->>'category_id')::uuid;
    ids uuid[];
    matched integer;
begin
    if account_id is null or not exists (select 1 from public.todo_accounts where owner_id = account_id) then
        raise exception '로그인이 필요해요.' using errcode = '42501';
    end if;
    select array_agg(id::uuid order by position) into ids
        from jsonb_array_elements_text(payload->'ids') with ordinality as requested(id, position);
    if source_day is null or cardinality(coalesce(ids, '{}'::uuid[])) = 0 then
        raise exception '할 일을 선택해 주세요.' using errcode = '22023';
    end if;
    if kind in ('move', 'copy') and (target_day is null or target_day = source_day) then
        raise exception '다른 날짜를 선택해 주세요.' using errcode = '22023';
    end if;
    perform pg_advisory_xact_lock(hashtextextended(account_id::text, 27940));
    if kind = 'sort' then
        select count(*) into matched from (select id from public.todo_tasks
            where owner_id = account_id and due_date = source_day and category_id = category order by id for update) locked;
        if matched <> cardinality(ids) then
            raise exception '할 일 목록을 갱신해 주세요.' using errcode = '22023';
        end if;
    end if;
    select count(*) into matched from (select id from public.todo_tasks
        where owner_id = account_id and due_date = source_day and id = any(ids)
        and (kind <> 'sort' or category_id = category) order by id for update) locked;
    if matched <> cardinality(ids) then
        raise exception '할 일 목록을 갱신해 주세요.' using errcode = '22023';
    end if;
    case kind
        when 'move' then
            update public.todo_tasks set due_date = target_day
                where owner_id = account_id and due_date = source_day and id = any(ids);
        when 'copy' then
            insert into public.todo_tasks (owner_id, category_id, title, notes, due_date, repeat_rule, is_complete)
                select account_id, task.category_id, task.title, task.notes, target_day, 'never', false
                from unnest(ids) with ordinality as ordered(id, position)
                join public.todo_tasks task on task.owner_id = account_id and task.id = ordered.id
                order by ordered.position;
        when 'delete' then
            delete from public.todo_tasks where owner_id = account_id and due_date = source_day and id = any(ids);
        when 'sort' then
            update public.todo_tasks as task set sort_order = ordered.position::integer
                from unnest(ids) with ordinality as ordered(id, position)
                where task.owner_id = account_id and task.id = ordered.id;
        else raise exception '지원하지 않는 작업이에요.' using errcode = '22023';
    end case;
    return jsonb_build_object('changed', matched);
end;
$$;

revoke execute on function public.todo_list_action(text, jsonb) from public, anon, authenticated;
grant execute on function public.todo_list_action(text, jsonb) to authenticated;

commit;
