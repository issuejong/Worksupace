create table public.todo_accounts (
    owner_id uuid primary key references auth.users (id) on delete cascade
);

alter table public.todo_accounts enable row level security;
revoke all on public.todo_accounts from public, anon, authenticated;
grant select on public.todo_accounts to authenticated;

create policy read_own_account on public.todo_accounts for select to authenticated
    using (owner_id = (select auth.uid()));

alter policy own_categories on public.todo_categories to authenticated
    using (owner_id = (select auth.uid()) and exists (select 1 from public.todo_accounts))
    with check (owner_id = (select auth.uid()) and exists (select 1 from public.todo_accounts));

alter policy own_tasks on public.todo_tasks to authenticated
    using (owner_id = (select auth.uid()) and exists (select 1 from public.todo_accounts))
    with check (owner_id = (select auth.uid()) and exists (select 1 from public.todo_accounts));

alter policy own_imports on public.todo_imports to authenticated
    using (owner_id = (select auth.uid()) and exists (select 1 from public.todo_accounts))
    with check (owner_id = (select auth.uid()) and exists (select 1 from public.todo_accounts));
