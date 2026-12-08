begin;

alter table public.todo_routines add column manual_add boolean not null default false;
alter table public.todo_routine_days drop constraint todo_routine_days_status_check;
alter table public.todo_routine_days add constraint todo_routine_days_status_check
    check (status in ('added', 'completed', 'skipped'));

create function public.todo_save_routine(kind text, payload jsonb) returns jsonb
language plpgsql security invoker set search_path = '' as $$
begin
    if kind is null or kind not in ('add_routine', 'edit_routine') then
        raise exception '지원하지 않는 작업이에요.' using errcode = '22023';
    end if;
    perform public.todo_planner_change(kind, payload);
    update public.todo_routines set manual_add = coalesce((payload->>'manual_add')::boolean, false)
        where owner_id = auth.uid() and id = (payload->>'id')::uuid;
    return '{}'::jsonb;
end;
$$;

create function public.todo_drop_task_category(payload jsonb) returns jsonb
language plpgsql security invoker set search_path = '' as $$
declare
    account_id uuid := auth.uid();
    task_id uuid := (payload->>'id')::uuid;
    source_day date := (payload->>'source_day')::date;
    source_category uuid := (payload->>'source_category')::uuid;
    target_category uuid := (payload->>'target_category')::uuid;
begin
    if account_id is null or not exists (select 1 from public.todo_accounts where owner_id = account_id) then
        raise exception '로그인이 필요해요.' using errcode = '42501';
    end if;
    perform pg_advisory_xact_lock(hashtextextended(account_id::text, 27940));
    if source_category is not distinct from target_category or not exists
        (select 1 from public.todo_categories where owner_id = account_id and id = target_category) then
        raise exception '옮길 카테고리를 다시 선택해 주세요.' using errcode = '22023';
    end if;
    update public.todo_tasks set category_id = target_category
      where owner_id = account_id and id = task_id and due_date = source_day and category_id = source_category;
    if not found then
        raise exception '할 일 위치가 바뀌었어요. 새로고침한 뒤 다시 옮겨 주세요.' using errcode = '22023';
    end if;
    if payload->>'anchor_id' is not null then
        perform public.todo_task_layout_change('reorder_task', payload);
    end if;
    return '{}'::jsonb;
end;
$$;

revoke execute on function public.todo_save_routine(text, jsonb), public.todo_drop_task_category(jsonb)
    from public, anon, authenticated;
grant execute on function public.todo_save_routine(text, jsonb), public.todo_drop_task_category(jsonb) to authenticated;

commit;
