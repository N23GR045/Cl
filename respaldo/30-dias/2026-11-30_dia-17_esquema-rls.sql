-- Reparto de Deudas · esquema de EJEMPLO con RLS (datos ficticios). Día 17.
-- En Supabase, auth.uid() ya existe; aquí se emula para probar en local.
create schema if not exists auth;
create or replace function auth.uid() returns uuid language sql stable as
$$ select nullif(current_setting('request.jwt.claim.sub', true), '')::uuid $$;
do $$ begin create role authenticated nologin; exception when duplicate_object then null; end $$;
grant usage on schema public, auth to authenticated;

create table public.grupos (
  id uuid primary key default gen_random_uuid(),
  nombre text not null check (char_length(nombre) between 1 and 60),
  creado_por uuid not null default auth.uid()
);
create table public.miembros (
  grupo_id uuid references public.grupos(id) on delete cascade,
  usuario_id uuid not null,
  primary key (grupo_id, usuario_id)
);
create table public.gastos (
  id uuid primary key default gen_random_uuid(),
  grupo_id uuid not null references public.grupos(id) on delete cascade,
  pagado_por uuid not null,
  importe_cent integer not null check (importe_cent > 0 and importe_cent <= 10000000),
  concepto text not null check (char_length(concepto) between 1 and 80),
  creado_por uuid not null default auth.uid(),
  creado_en timestamptz not null default now()  -- hora del servidor (Repudio)
);
-- Registro de auditoría: solo se añade, nunca se cambia ni se borra.
create table public.auditoria (
  id bigint generated always as identity primary key,
  usuario_id uuid not null default auth.uid(),
  accion text not null, gasto_id uuid, en timestamptz not null default now()
);

-- Función auxiliar fuera de la API pública para evitar recursión de RLS.
create schema if not exists privado;
create or replace function privado.es_miembro(g uuid) returns boolean
language sql stable security definer set search_path = '' as
$$ select exists (select 1 from public.miembros m where m.grupo_id = g and m.usuario_id = (select auth.uid())) $$;
grant usage on schema privado to authenticated;

alter table public.grupos enable row level security;
alter table public.miembros enable row level security;
alter table public.gastos enable row level security;
alter table public.auditoria enable row level security;

create policy ver_grupos on public.grupos for select to authenticated using (privado.es_miembro(id));
create policy crear_grupo on public.grupos for insert to authenticated with check (creado_por = (select auth.uid()));
create policy ver_miembros on public.miembros for select to authenticated using (privado.es_miembro(grupo_id));
create policy ver_gastos on public.gastos for select to authenticated using (privado.es_miembro(grupo_id));
create policy crear_gasto on public.gastos for insert to authenticated
  with check (privado.es_miembro(grupo_id) and creado_por = (select auth.uid()));
create policy borrar_gasto_propio on public.gastos for delete to authenticated
  using (creado_por = (select auth.uid()));
create policy ver_auditoria on public.auditoria for select to authenticated using (usuario_id = (select auth.uid()));
-- auditoria: sin políticas de insert/update/delete para clientes; la escribe un trigger.

create or replace function privado.auditar() returns trigger language plpgsql security definer set search_path = '' as $$
begin
  insert into public.auditoria(usuario_id, accion, gasto_id)
  values (coalesce((select auth.uid()), new.creado_por, old.creado_por), tg_op, coalesce(new.id, old.id));
  return coalesce(new, old);
end $$;
create trigger t_auditar after insert or delete on public.gastos for each row execute function privado.auditar();

grant select, insert, delete on public.gastos to authenticated;
grant select, insert on public.grupos to authenticated;
grant select on public.miembros, public.auditoria to authenticated;
