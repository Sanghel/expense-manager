import { createClient } from '@supabase/supabase-js'

if (!process.env.SUPABASE_URL) {
  throw new Error('Missing env.SUPABASE_URL')
}
if (!process.env.SUPABASE_SECRET_KEY) {
  throw new Error('Missing env.SUPABASE_SECRET_KEY')
}

/**
 * Cliente Supabase de servidor con la secret key (o service_role).
 * Se salta RLS: todas las tablas tienen RLS sin políticas, así que es el único
 * acceso posible. Solo servidor: nunca importar desde un componente cliente.
 */
// supabase-js agrega /rest/v1 por su cuenta: se acepta la URL del proyecto con o sin esa ruta.
const supabaseUrl = process.env.SUPABASE_URL.trim()
  .replace(/\/+$/, '')
  .replace(/\/rest\/v1$/, '')

export const supabaseAdmin = createClient(
  supabaseUrl,
  process.env.SUPABASE_SECRET_KEY,
  {
    auth: { persistSession: false, autoRefreshToken: false },
  }
)
