begin;

alter function public.todo_snapshot() rename to todo_snapshot_v2;

create function public.todo_snapshot() returns jsonb
language sql stable security invoker set search_path = '' as $$
    select jsonb_set(snapshot, '{routine_days}', coalesce((
        select jsonb_agg(day order by position)
        from jsonb_array_elements(snapshot->'routine_days') with ordinality as days(day, position)
        where day->>'status' in ('completed', 'skipped')
    ), '[]'::jsonb))
    from (select public.todo_snapshot_v2() as snapshot) as current_snapshot;
$$;

revoke execute on function public.todo_snapshot() from public, anon, authenticated;
grant execute on function public.todo_snapshot() to authenticated;

commit;
