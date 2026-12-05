begin;

alter table public.todo_tasks add column sort_order integer check (sort_order > 0);

create function public.todo_clear_task_order() returns trigger
language plpgsql set search_path = '' as $$
begin
    if old.due_date is distinct from new.due_date or old.category_id is distinct from new.category_id then
        new.sort_order := null;
    end if;
    return new;
end;
$$;

create trigger todo_task_scope_changed before update of due_date, category_id on public.todo_tasks
for each row execute function public.todo_clear_task_order();

create or replace function public.todo_snapshot() returns jsonb
language sql stable security invoker set search_path = '' as $$
    select jsonb_build_object(
        'task_layout_version', 1,
        'categories', coalesce((select jsonb_agg(to_jsonb(c) - 'owner_id' - 'sort_order'
            order by sort_order nulls last, (title = '할 일') desc, title, id)
            from public.todo_categories c where owner_id = auth.uid()), '[]'::jsonb),
        'tasks', coalesce((select jsonb_agg(to_jsonb(t) - 'owner_id' - 'previous_id' - 'sort_order' order by sort_order nulls last, created_at, id)
            from public.todo_tasks t where owner_id = auth.uid()), '[]'::jsonb),
        'reminders_imported', exists (select 1 from public.todo_imports
            where owner_id = auth.uid() and source = 'reminders'),
        'routines', coalesce((select jsonb_agg(to_jsonb(r) - 'owner_id' - 'created_at' order by created_at, id)
            from public.todo_routines r where owner_id = auth.uid()), '[]'::jsonb),
        'routine_days', coalesce((select jsonb_agg(to_jsonb(d) - 'owner_id')
            from public.todo_routine_days d where owner_id = auth.uid()), '[]'::jsonb)
    );
$$;

create function public.todo_task_layout_change(kind text, payload jsonb) returns jsonb
language plpgsql security invoker set search_path = '' as $$
declare
    account_id uuid := auth.uid();
    source_day date := (payload->>'source_day')::date;
    target_day date := (payload->>'target_day')::date;
    source_id uuid := (payload->>'id')::uuid;
    anchor_id uuid := (payload->>'anchor_id')::uuid;
    source_category uuid;
    old_order uuid[];
    new_order uuid[];
    anchor_position integer;
    placement text := payload->>'placement';
    include_completed boolean := coalesce((payload->>'include_completed')::boolean, false);
    changed_count integer;
begin
    if account_id is null or not exists (select 1 from public.todo_accounts where owner_id = account_id) then
        raise exception '로그인이 필요해요.' using errcode = '42501';
    end if;

    perform pg_advisory_xact_lock(hashtextextended(account_id::text, 27940));
    case kind
        when 'reorder_task' then
            if source_day is null or source_id is null or anchor_id is null or source_id = anchor_id
                    or placement is null or placement not in ('before', 'after') then
                raise exception '옮길 위치를 다시 선택해 주세요.' using errcode = '22023';
            end if;
            select category_id into source_category from public.todo_tasks
                where owner_id = account_id and id = source_id and due_date = source_day for update;
            if not found then
                raise exception '할 일 위치가 바뀌었어요.' using errcode = '22023';
            end if;
            select array_agg(id order by sort_order nulls last, created_at, id) into old_order
                from (select id, sort_order, created_at from public.todo_tasks
                      where owner_id = account_id and due_date = source_day and category_id = source_category
                      order by id for update) as locked;
            new_order := array_remove(old_order, source_id);
            anchor_position := array_position(new_order, anchor_id);
            if anchor_position is null then
                raise exception '같은 날짜와 카테고리 안에서 순서를 바꿀 수 있어요.' using errcode = '22023';
            end if;
            if placement = 'after' then anchor_position := anchor_position + 1; end if;
            new_order := new_order[1:anchor_position - 1] || array[source_id] || new_order[anchor_position:];
            update public.todo_tasks as task set sort_order = ordered.position::integer
                from unnest(new_order) with ordinality as ordered(id, position)
                where task.owner_id = account_id and task.id = ordered.id;
        when 'move_day' then
            if source_day is null or target_day is null or source_day = target_day then
                raise exception '다른 날짜를 선택해 주세요.' using errcode = '22023';
            end if;
            perform 1 from public.todo_tasks where owner_id = account_id and due_date in (source_day, target_day)
                order by id for update;
            select array_agg(id order by due_date = source_day, sort_order nulls last, created_at, id)
                into new_order from public.todo_tasks
                where owner_id = account_id and (due_date = target_day or
                    (due_date = source_day and (include_completed or not is_complete)));
            update public.todo_tasks set due_date = target_day
                where owner_id = account_id and due_date = source_day and (include_completed or not is_complete);
            get diagnostics changed_count = row_count;
            if changed_count > 0 then
                update public.todo_tasks as task set sort_order = ordered.position::integer
                    from unnest(new_order) with ordinality as ordered(id, position)
                    where task.owner_id = account_id and task.id = ordered.id and task.due_date = target_day;
            end if;
            return jsonb_build_object('moved', changed_count);
        else
            raise exception '지원하지 않는 작업이에요.' using errcode = '22023';
    end case;
    return '{}'::jsonb;
end;
$$;

revoke execute on function public.todo_task_layout_change(text, jsonb) from public, anon, authenticated;
grant execute on function public.todo_task_layout_change(text, jsonb) to authenticated;

commit;
