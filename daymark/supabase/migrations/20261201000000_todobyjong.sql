create table public.todo_categories (
    owner_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
    id uuid not null default gen_random_uuid(),
    title text not null check (char_length(trim(title)) between 1 and 80),
    color text not null check (color in ('pine', 'clay', 'ink', 'gold', 'plum')),
    primary key (owner_id, id)
);

create unique index todo_category_name on public.todo_categories (owner_id, lower(title));

create table public.todo_tasks (
    owner_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
    id uuid not null default gen_random_uuid(),
    category_id uuid not null,
    title text not null check (char_length(trim(title)) > 0),
    notes text not null default '',
    due_date date,
    is_complete boolean not null default false,
    repeat_rule text not null default 'never'
        check (repeat_rule in ('never', 'daily', 'weekly', 'monthly', 'yearly')),
    created_at timestamptz not null default now(),
    previous_id uuid,
    primary key (owner_id, id),
    foreign key (owner_id, category_id) references public.todo_categories (owner_id, id),
    unique (owner_id, previous_id),
    check (due_date is not null or repeat_rule = 'never')
);

create index todo_task_date on public.todo_tasks (owner_id, due_date, created_at);

create table public.todo_imports (
    owner_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
    source text not null,
    primary key (owner_id, source)
);

alter table public.todo_categories enable row level security;
alter table public.todo_tasks enable row level security;
alter table public.todo_imports enable row level security;

create policy own_categories on public.todo_categories to authenticated
    using (owner_id = (select auth.uid())) with check (owner_id = (select auth.uid()));
create policy own_tasks on public.todo_tasks to authenticated
    using (owner_id = (select auth.uid())) with check (owner_id = (select auth.uid()));
create policy own_imports on public.todo_imports to authenticated
    using (owner_id = (select auth.uid())) with check (owner_id = (select auth.uid()));

revoke all on public.todo_categories, public.todo_tasks, public.todo_imports from anon, authenticated;
grant select, insert, update on public.todo_categories to authenticated;
grant select, insert, update, delete on public.todo_tasks to authenticated;
grant select, insert on public.todo_imports to authenticated;

create function public.todo_snapshot() returns jsonb
language sql stable security invoker set search_path = '' as $$
    select jsonb_build_object(
        'categories', coalesce((select jsonb_agg(to_jsonb(c) - 'owner_id' order by (title = '할 일') desc, title)
            from public.todo_categories c where owner_id = auth.uid()), '[]'::jsonb),
        'tasks', coalesce((select jsonb_agg(to_jsonb(t) - 'owner_id' - 'previous_id' order by created_at, id)
            from public.todo_tasks t where owner_id = auth.uid()), '[]'::jsonb),
        'reminders_imported', exists (select 1 from public.todo_imports
            where owner_id = auth.uid() and source = 'reminders')
    );
$$;

create function public.todo_change(kind text, payload jsonb) returns jsonb
language plpgsql security invoker set search_path = '' as $$
declare
    account_id uuid := auth.uid();
    item_id uuid := (payload->>'id')::uuid;
    category uuid := (payload->>'category_id')::uuid;
    task_date date := (payload->>'due_date')::date;
    task_title text := trim(payload->>'title');
    task_notes text := coalesce(payload->>'notes', '');
    task_repeat text := case when task_date is null then 'never' else coalesce(payload->>'repeat_rule', 'never') end;
    completed boolean := (payload->>'is_complete')::boolean;
    changed_task public.todo_tasks;
    next_date date;
begin
    if account_id is null then
        raise exception '로그인이 필요해요.' using errcode = '28000';
    end if;
    case kind
        when 'bootstrap' then
            if not exists (select 1 from public.todo_categories where owner_id = account_id) then
                insert into public.todo_categories (title, color) values ('할 일', 'pine') on conflict do nothing;
            end if;
        when 'add_category' then
            insert into public.todo_categories (id, title, color) values (item_id, task_title, payload->>'color')
                on conflict (owner_id, id) do nothing;
        when 'edit_category' then
            update public.todo_categories set title = task_title, color = payload->>'color'
                where owner_id = account_id and id = item_id;
        when 'add_task' then
            insert into public.todo_tasks (id, category_id, title, notes, due_date, repeat_rule)
                values (item_id, category, task_title, task_notes, task_date, task_repeat)
                on conflict (owner_id, id) do nothing;
        when 'edit_task' then
            update public.todo_tasks set category_id = category, title = task_title, notes = task_notes,
                due_date = task_date, repeat_rule = task_repeat where owner_id = account_id and id = item_id;
        when 'move_task' then
            update public.todo_tasks set due_date = task_date,
                repeat_rule = case when task_date is null then 'never' else repeat_rule end
                where owner_id = account_id and id = item_id;
        when 'delete_task' then
            delete from public.todo_tasks where owner_id = account_id and id = item_id;
        when 'complete_task' then
            update public.todo_tasks set is_complete = completed
                where owner_id = account_id and id = item_id and is_complete <> completed
                returning * into changed_task;
            if found and completed then
                next_date := case changed_task.repeat_rule
                    when 'daily' then changed_task.due_date + 1
                    when 'weekly' then changed_task.due_date + 7
                    when 'monthly' then (changed_task.due_date + interval '1 month')::date
                    when 'yearly' then (changed_task.due_date + interval '1 year')::date
                    else null end;
                if next_date is not null then
                    insert into public.todo_tasks (category_id, title, notes, due_date, repeat_rule, previous_id)
                        values (changed_task.category_id, changed_task.title, changed_task.notes, next_date,
                            changed_task.repeat_rule, changed_task.id)
                        on conflict (owner_id, previous_id) do nothing;
                end if;
            end if;
        else raise exception '지원하지 않는 작업이에요.' using errcode = '22023';
    end case;
    return '{}'::jsonb;
exception when unique_violation then
    raise exception '같은 이름의 카테고리가 있어요.' using errcode = '23505';
end;
$$;

create function public.todo_import(payload jsonb, source text default 'file') returns jsonb
language plpgsql security invoker set search_path = '' as $$
declare
    account_id uuid := auth.uid();
    added integer := 0;
    item_count integer := jsonb_array_length(coalesce(payload->'tasks', '[]'::jsonb));
begin
    if account_id is null then
        raise exception '로그인이 필요해요.' using errcode = '28000';
    end if;
    if source not in ('file', 'reminders') then
        raise exception '지원하지 않는 가져오기 방식이에요.' using errcode = '22023';
    end if;
    perform pg_advisory_xact_lock(hashtextextended(account_id::text, 0));
    if source = 'reminders' then
        insert into public.todo_imports (source) values ('reminders') on conflict do nothing;
        if not found then
            return jsonb_build_object('added', 0, 'skipped', item_count);
        end if;
    end if;

    insert into public.todo_categories (title, color)
        select distinct on (lower(trim(items.title))) trim(items.title), coalesce(items.color, 'pine')
        from (
            select c.title, c.color, 0 as priority
            from jsonb_to_recordset(coalesce(payload->'categories', '[]')) as c(title text, color text)
            union all
            select t.category, 'pine', 1
            from jsonb_to_recordset(coalesce(payload->'tasks', '[]')) as t(category text)
        ) items
        order by lower(trim(items.title)), items.priority, items.title, items.color
        on conflict do nothing;

    with existing as (
        select category_id, title, notes, due_date, is_complete, count(*) as quantity
        from public.todo_tasks where owner_id = account_id
        group by category_id, title, notes, due_date, is_complete
    ), incoming as (
        select c.id as category_id, trim(t.title) as title, coalesce(t.notes, '') as notes, t.due_date,
            coalesce(t.is_complete, false) as is_complete,
            case when t.due_date is null then 'never' else coalesce(t.repeat_rule, 'never') end as repeat_rule,
            coalesce(t.created_at, now()) as created_at,
            row_number() over (partition by c.id, trim(t.title), coalesce(t.notes, ''), t.due_date,
                coalesce(t.is_complete, false) order by t.created_at nulls last) as occurrence
        from jsonb_to_recordset(coalesce(payload->'tasks', '[]')) as t(
            category text, title text, notes text, due_date date, is_complete boolean, repeat_rule text, created_at timestamptz
        ) join public.todo_categories c on c.owner_id = account_id and lower(c.title) = lower(trim(t.category))
    )
    insert into public.todo_tasks (category_id, title, notes, due_date, is_complete, repeat_rule, created_at)
        select i.category_id, i.title, i.notes, i.due_date, i.is_complete, i.repeat_rule, i.created_at
        from incoming i left join existing e on i.category_id = e.category_id and i.title = e.title and
            i.notes = e.notes and i.due_date is not distinct from e.due_date and i.is_complete = e.is_complete
        where i.occurrence > coalesce(e.quantity, 0);
    get diagnostics added = row_count;
    return jsonb_build_object('added', added, 'skipped', item_count - added);
end;
$$;

revoke execute on function public.todo_snapshot(), public.todo_change(text, jsonb), public.todo_import(jsonb, text)
    from public, anon;
grant execute on function public.todo_snapshot(), public.todo_change(text, jsonb), public.todo_import(jsonb, text)
    to authenticated;
