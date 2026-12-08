# Migración de InsForge a Supabase

InsForge cerró su servicio hospedado (diciembre 2026). El backup se exportó como `pg_dump` en SQL plano
(`expense_manager_backup.gz`) y se restaura en Supabase siguiendo estos pasos.

## Qué se migra

- Esquema `public`: 19 tablas con sus datos, índices, constraints, las RPC `increment_account_balance` /
  `decrement_account_balance` y el trigger `updated_at` de `recurring_transactions`.
- **No** se migran los esquemas internos de InsForge (`auth`, `storage`, `realtime`, `functions`, `system`,
  `ai`, `schedules`, `cron`): la app no los usa (el login es NextAuth + Google).
- **No** se migran las políticas RLS: dependían de los roles de InsForge y algunas daban acceso total a `anon`.
  Todas las tablas quedan con RLS activo y sin políticas → solo la secret key (servidor) accede.

## 1. Crear el proyecto en Supabase

1. https://supabase.com/dashboard → **New project**.
2. Nombre `expense-manager`, región cercana (p. ej. `East US`), guarda la contraseña de la base de datos.
3. Cuando termine de crearse, anota:
   - **Project URL**: Project Settings → Data API (`https://<project-ref>.supabase.co`) → `SUPABASE_URL`.
     Solo el dominio, **sin** `/rest/v1` al final (el código lo tolera, pero es la forma correcta).
   - **Secret key**: Project Settings → API Keys → _Secret keys_ (`sb_secret_...`) → `SUPABASE_SECRET_KEY`.
     Si solo ves las legacy, usa la `service_role`.
   - **Connection string**: botón **Connect** (arriba) → **Session pooler** (funciona con IPv4) → URI.
4. Project Settings → Data API → **Max rows**: súbelo a `100000` (por defecto 1000; hay más de 800
   transacciones y los reportes/exportaciones leen todas).

## 2. Generar el SQL limpio

```bash
python3 -I scripts/migrate/insforge-dump-to-supabase.py \
  ~/Downloads/expense_manager_backup.gz /tmp/expense_manager_supabase.sql
```

Debe terminar sin avisos e indicar 19 tablas.

## 3. Restaurar

Requiere `psql` (`brew install postgresql@17`; el binario queda en `/opt/homebrew/opt/postgresql@17/bin/psql`).

```bash
/opt/homebrew/opt/postgresql@17/bin/psql "<URI del Session pooler>" \
  -v ON_ERROR_STOP=1 -f /tmp/expense_manager_supabase.sql
```

Verifica en el SQL Editor de Supabase:

```sql
select 'transactions', count(*) from transactions
union all select 'users', count(*) from users
union all select 'accounts', count(*) from accounts;
-- Esperado según el backup del 2026-12-08: 808 / 5 / 12
```

### Si restauraste con la versión anterior del script

Hasta el fix de #625 el script no daba permisos explícitos a `service_role`. Si la app responde
`permission denied for table …` (en el login se ve como "Email not in whitelist"), ejecuta en el SQL Editor:

```sql
GRANT USAGE ON SCHEMA public TO service_role;
GRANT ALL ON ALL TABLES IN SCHEMA public TO service_role;
GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO service_role;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO service_role;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO service_role;
NOTIFY pgrst, 'reload schema';
```

## 4. Variables de entorno

- Si un valor tiene `$` (p. ej. `GMAIL_TOKEN_ENCRYPTION_KEY`), escríbelo como `\$` en `.env.local`: Next expande
  `$NOMBRE` como variable y el valor queda distinto al de Vercel.
- Local: en `.env.local` borra `NEXT_PUBLIC_INSFORGE_URL`, `NEXT_PUBLIC_INSFORGE_ANON_KEY` e
  `INSFORGE_API_KEY`; agrega `SUPABASE_URL` y `SUPABASE_SECRET_KEY`.
- Vercel (Settings → Environment Variables): lo mismo en Production y Preview; marca la secret como _Sensitive_.

## 5. Probar y desplegar

`pnpm dev` → login con Google, dashboard, crear/editar/borrar una transacción, transferencia entre cuentas
(usa las RPC), presupuestos, exportar Excel. Después, el flujo normal `develop → main`.
