alter table public.todo_categories add column sort_order integer check (sort_order > 0);

create table public.todo_routines (
    owner_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
    id uuid not null default gen_random_uuid(),
    category_id uuid not null,
    title text not null check (char_length(trim(title)) between 1 and 200),
    notes text not null default '',
    start_on date not null,
    end_on date,
    time_of_day time(0),
    frequency text not null check (frequency in ('daily', 'weekly', 'monthly')),
    every integer not null default 1 check (every between 1 and 52),
    weekdays integer not null default 0,
    month_day integer,
    created_at timestamptz not null default now(),
    primary key (owner_id, id),
    foreign key (owner_id, category_id) references public.todo_categories (owner_id, id),
    check (end_on is null or end_on >= start_on),
    check ((frequency = 'weekly' and weekdays between 1 and 127) or (frequency <> 'weekly' and weekdays = 0)),
    check ((frequency = 'monthly' and coalesce(month_day, 0) between 1 and 31)
        or (frequency <> 'monthly' and month_day is null))
);

create table public.todo_routine_days (
    owner_id uuid not null default auth.uid(),
    routine_id uuid not null,
    scheduled_on date not null,
    status text not null check (status in ('completed', 'skipped')),
    primary key (owner_id, routine_id, scheduled_on),
    foreign key (owner_id, routine_id) references public.todo_routines (owner_id, id) on delete cascade
);

alter table public.todo_routines enable row level security;
alter table public.todo_routine_days enable row level security;

create policy own_routines on public.todo_routines to authenticated
    using (owner_id = (select auth.uid()) and exists (select 1 from public.todo_accounts))
    with check (owner_id = (select auth.uid()) and exists (select 1 from public.todo_accounts));
create policy own_routine_days on public.todo_routine_days to authenticated
    using (owner_id = (select auth.uid()) and exists (select 1 from public.todo_accounts))
    with check (owner_id = (select auth.uid()) and exists (select 1 from public.todo_accounts));

revoke all on public.todo_routines, public.todo_routine_days from public, anon, authenticated;
grant select, insert, update, delete on public.todo_routines, public.todo_routine_days to authenticated;

create or replace function public.todo_snapshot() returns jsonb
language sql stable security invoker set search_path = '' as $$
    select jsonb_build_object(
        'categories', coalesce((select jsonb_agg(to_jsonb(c) - 'owner_id' - 'sort_order'
            order by sort_order nulls last, (title = '할 일') desc, title, id)
            from public.todo_categories c where owner_id = auth.uid()), '[]'::jsonb),
        'tasks', coalesce((select jsonb_agg(to_jsonb(t) - 'owner_id' - 'previous_id' order by created_at, id)
            from public.todo_tasks t where owner_id = auth.uid()), '[]'::jsonb),
        'reminders_imported', exists (select 1 from public.todo_imports
            where owner_id = auth.uid() and source = 'reminders'),
        'routines', coalesce((select jsonb_agg(to_jsonb(r) - 'owner_id' - 'created_at' order by created_at, id)
            from public.todo_routines r where owner_id = auth.uid()), '[]'::jsonb),
        'routine_days', coalesce((select jsonb_agg(to_jsonb(d) - 'owner_id')
            from public.todo_routine_days d where owner_id = auth.uid()), '[]'::jsonb)
    );
$$;

create function public.todo_routine_matches(routine public.todo_routines, target date) returns boolean
language sql immutable strict security invoker set search_path = '' as $$
    select target >= routine.start_on and (routine.end_on is null or target <= routine.end_on)
        and case routine.frequency
            when 'daily' then (target - routine.start_on) % routine.every = 0
            when 'weekly' then
                ((target - extract(isodow from target)::integer)
                    - (routine.start_on - extract(isodow from routine.start_on)::integer)) / 7 % routine.every = 0
                and (routine.weekdays & (1 << (extract(isodow from target)::integer - 1))) <> 0
            when 'monthly' then
                ((extract(year from target)::integer - extract(year from routine.start_on)::integer) * 12
                    + extract(month from target)::integer - extract(month from routine.start_on)::integer) % routine.every = 0
                and extract(day from target)::integer = routine.month_day
            else false end;
$$;

create function public.todo_planner_change(kind text, payload jsonb) returns jsonb
language plpgsql security invoker set search_path = '' as $$
declare
    account_id uuid := auth.uid();
    item_id uuid := (payload->>'id')::uuid;
    target_date date := (payload->>'scheduled_on')::date;
    day_status text := payload->>'status';
    current_routine public.todo_routines;
    category_ids uuid[];
begin
    if account_id is null then
        raise exception '로그인이 필요해요.' using errcode = '28000';
    end if;
    if not exists (select 1 from public.todo_accounts where owner_id = account_id) then
        raise exception '이 계정에서 할 수 없는 작업이에요.' using errcode = '42501';
    end if;

    case kind
        when 'reorder_categories' then
            perform pg_advisory_xact_lock(hashtextextended(account_id::text, 1));
            select array_agg(id::uuid order by position) into category_ids
            from jsonb_array_elements_text(payload->'ids') with ordinality as ordered(id, position);
            if category_ids is null or cardinality(category_ids) <> (
                select count(*) from public.todo_categories where owner_id = account_id
            ) or cardinality(category_ids) <> (
                select count(*) from public.todo_categories where owner_id = account_id and id = any(category_ids)
            ) then
                raise exception '카테고리 목록이 바뀌었어요. 새로고침 후 다시 순서를 바꿔 주세요.' using errcode = '22023';
            end if;
            update public.todo_categories as c set sort_order = ordered.position::integer
            from unnest(category_ids) with ordinality as ordered(id, position)
            where c.owner_id = account_id and c.id = ordered.id;

        when 'add_routine', 'edit_routine' then
            if kind = 'add_routine' then
                insert into public.todo_routines (id, category_id, title, notes, start_on, end_on,
                    time_of_day, frequency, every, weekdays, month_day)
                values (item_id, (payload->>'category_id')::uuid, trim(payload->>'title'), coalesce(payload->>'notes', ''),
                    (payload->>'start_on')::date, (payload->>'end_on')::date, (payload->>'time_of_day')::time,
                    payload->>'frequency', (payload->>'every')::integer, (payload->>'weekdays')::integer,
                    (payload->>'month_day')::integer) on conflict (owner_id, id) do nothing;
            else
                update public.todo_routines set
                    category_id = (payload->>'category_id')::uuid, title = trim(payload->>'title'),
                    notes = coalesce(payload->>'notes', ''), start_on = (payload->>'start_on')::date,
                    end_on = (payload->>'end_on')::date, time_of_day = (payload->>'time_of_day')::time,
                    frequency = payload->>'frequency', every = (payload->>'every')::integer,
                    weekdays = (payload->>'weekdays')::integer, month_day = (payload->>'month_day')::integer
                where owner_id = account_id and id = item_id;
                if not found then raise exception '고정 일정을 찾지 못했어요.' using errcode = '22023'; end if;
            end if;

        when 'delete_routine' then
            delete from public.todo_routines where owner_id = account_id and id = item_id;

        when 'set_routine_day' then
            select * into current_routine from public.todo_routines
                where owner_id = account_id and id = item_id for update;
            if not found or target_date is null then
                raise exception '고정 일정이나 날짜를 찾지 못했어요.' using errcode = '22023';
            end if;
            if day_status is null then
                delete from public.todo_routine_days
                where owner_id = account_id and routine_id = item_id and scheduled_on = target_date;
            else
                if not public.todo_routine_matches(current_routine, target_date) then
                    raise exception '고정 일정이 등록된 날짜를 선택해 주세요.' using errcode = '22023';
                end if;
                insert into public.todo_routine_days (routine_id, scheduled_on, status)
                values (item_id, target_date, day_status)
                on conflict (owner_id, routine_id, scheduled_on) do update set status = excluded.status;
            end if;

        else raise exception '지원하지 않는 작업이에요.' using errcode = '22023';
    end case;
    return '{}'::jsonb;
end;
$$;

revoke execute on function public.todo_routine_matches(public.todo_routines, date), public.todo_planner_change(text, jsonb)
    from public, anon, authenticated;
grant execute on function public.todo_routine_matches(public.todo_routines, date), public.todo_planner_change(text, jsonb)
    to authenticated;
