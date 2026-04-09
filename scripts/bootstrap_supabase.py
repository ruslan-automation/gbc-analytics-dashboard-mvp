from __future__ import annotations

import textwrap

from common import supabase_execute_sql


QUERY = textwrap.dedent(
    """
    create table if not exists public.orders (
      id bigserial primary key,
      retailcrm_order_id bigint unique not null,
      order_number text,
      customer_name text,
      phone text,
      email text,
      status text,
      order_method text,
      order_type text,
      site text,
      city text,
      address text,
      utm_source text,
      items_count integer,
      total_summ numeric(12,2),
      created_at timestamptz,
      updated_at timestamptz,
      telegram_alert_sent boolean default false,
      telegram_alert_sent_at timestamptz,
      raw jsonb
    );

    create index if not exists idx_orders_created_at on public.orders(created_at);
    create index if not exists idx_orders_total_summ on public.orders(total_summ);
    create index if not exists idx_orders_status on public.orders(status);

    alter table public.orders enable row level security;

    do $$
    begin
      create policy "Public can read orders dashboard"
      on public.orders
      for select
      using (true);
    exception when duplicate_object then null;
    end $$;
    """
)


if __name__ == "__main__":
    print(supabase_execute_sql(QUERY))
