#!/usr/bin/env python3
"""
Convierte un backup de InsForge (pg_dump en SQL plano, opcionalmente .gz) en un
SQL listo para restaurar en Supabase.

Conserva del esquema `public`: tablas, datos, secuencias, funciones, triggers,
índices, constraints y RLS habilitado.
Descarta: esquemas internos de InsForge (ai, auth, cron, functions, realtime,
schedules, storage, system), extensiones, ACLs/grants, event triggers y TODAS
las políticas RLS (dependen de roles de InsForge — project_admin, anon,
authenticated — y de su auth.uid(); además había políticas anon con acceso total).

Resultado: RLS activo sin políticas en todas las tablas de public = acceso
denegado a anon/authenticated. La app accede solo desde el servidor con la
service_role key, que se salta RLS.

Uso:
  python3 -I scripts/migrate/insforge-dump-to-supabase.py <backup.gz|backup.sql> <salida.sql>
"""
import gzip
import re
import sys

KEEP_TYPES = {
    "TABLE",
    "TABLE DATA",
    "SEQUENCE",
    "SEQUENCE OWNED BY",
    "SEQUENCE SET",
    "DEFAULT",
    "FUNCTION",
    "TRIGGER",
    "INDEX",
    "CONSTRAINT",
    "FK CONSTRAINT",
    "ROW SECURITY",
    "VIEW",
    "MATERIALIZED VIEW",
    "TYPE",
    "DOMAIN",
    "COMMENT",
}

HEADER_RE = re.compile(r"^-- (?:Data for )?Name: (.*?); Type: (.*?); Schema: (.*?);")

# Funciones de esquemas de InsForge que usan objetos de public -> se recrean en public.
PRELUDE = """
-- Reemplazo de la función update_updated_at del esquema system de InsForge.
CREATE OR REPLACE FUNCTION public.update_updated_at() RETURNS trigger
    LANGUAGE plpgsql
    SET search_path = ''
    AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$;
"""


GRANTS_SERVICE_ROLE = """
-- Permisos de la secret key (rol service_role) sobre public, hoy y para objetos futuros.
GRANT USAGE ON SCHEMA public TO service_role;
GRANT ALL ON ALL TABLES IN SCHEMA public TO service_role;
GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO service_role;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO service_role;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO service_role;

-- Que la API (PostgREST) vea las tablas y funciones nuevas.
NOTIFY pgrst, 'reload schema';
"""


def open_dump(path):
    if path.endswith(".gz"):
        return gzip.open(path, "rt", encoding="utf-8")
    return open(path, "r", encoding="utf-8")


def split_sections(lines):
    """Devuelve (header_lines, [(type, schema, name, lines)])."""
    header, sections = [], []
    current = None
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        m = HEADER_RE.match(line)
        # Cada sección de pg_dump empieza con "--\n-- Name: ...\n--\n"
        if m and i > 0 and lines[i - 1].strip() == "--":
            if current is None:
                header.pop()  # el "--" previo pertenece a la sección
            else:
                current[3].pop()
            current = (m.group(2), m.group(3), m.group(1), ["--\n"])
            sections.append(current)
        if current is None:
            header.append(line)
        else:
            current[3].append(line)
        i += 1
    return header, sections


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    src, dst = sys.argv[1], sys.argv[2]
    with open_dump(src) as f:
        lines = f.readlines()

    header, sections = split_sections(lines)

    # Cabecera: solo los SET de pg_dump; fuera \restrict y el preludio de roles.
    clean_header = [
        l
        for l in header
        if (l.startswith("SET ") or l.startswith("SELECT pg_catalog.set_config"))
        and "transaction_timeout" not in l  # solo existe en Postgres 17+
    ]

    out = ["-- Generado por scripts/migrate/insforge-dump-to-supabase.py\n"]
    out += clean_header
    out.append(PRELUDE)

    kept, skipped = {}, {}
    rls_tables = set()
    tables = []
    functions = ["update_updated_at()"]
    for typ, schema, name, body in sections:
        keep = schema == "public" and typ in KEEP_TYPES
        if typ == "COMMENT" and schema != "public":
            keep = False
        text = "".join(body)
        # Las funciones de la extensión http viven en public pero no las creamos.
        if keep and typ == "FUNCTION" and re.search(r"^http|^urlencode|^bytea_to_text|^text_to_bytea", name):
            keep = False
        if keep and typ == "TABLE":
            tables.append(name)
        if keep and typ == "FUNCTION":
            functions.append(name)
        if keep and typ == "ROW SECURITY":
            rls_tables.add(name)
        bucket = kept if keep else skipped
        bucket[f"{typ} | {schema}"] = bucket.get(f"{typ} | {schema}", 0) + 1
        if not keep:
            continue
        text = text.replace("system.update_updated_at()", "public.update_updated_at()")
        out.append(text)

    # RLS en todas las tablas (también las que no lo tenían en InsForge).
    out.append("\n-- RLS activo en todas las tablas; sin políticas = solo service_role accede.\n")
    for t in tables:
        out.append(f"ALTER TABLE public.{t} ENABLE ROW LEVEL SECURITY;\n")

    # service_role (secret key) necesita permisos explícitos: hay proyectos de Supabase que no
    # conceden nada por defecto a las tablas nuevas.
    out.append(GRANTS_SERVICE_ROLE)

    # Supabase da EXECUTE a anon/authenticated en funciones nuevas: solo service_role.
    out.append("\n-- Funciones: search_path fijo y ejecución solo para service_role.\n")
    for sig in functions:
        out.append(f"ALTER FUNCTION public.{sig} SET search_path = public;\n")
        out.append(f"REVOKE EXECUTE ON FUNCTION public.{sig} FROM PUBLIC, anon, authenticated;\n")
        out.append(f"GRANT EXECUTE ON FUNCTION public.{sig} TO service_role;\n")

    leftover = [
        l.strip()
        for l in out
        if re.search(r"\b(system|realtime|storage|schedules|functions|ai)\.[a-z_]+\(", l)
        or "project_admin" in l
        or "\\restrict" in l
    ]

    with open(dst, "w", encoding="utf-8") as f:
        f.writelines(out)

    print(f"Escrito: {dst}")
    print(f"Tablas ({len(tables)}): {', '.join(sorted(tables))}")
    print(f"Tablas que ya tenían RLS: {len(rls_tables)}; RLS activado en todas.")
    print("Conservado:", ", ".join(f"{k}={v}" for k, v in sorted(kept.items())))
    print("Descartado:", ", ".join(f"{k}={v}" for k, v in sorted(skipped.items())))
    if leftover:
        print("\nAVISO: referencias a esquemas de InsForge que quedaron en la salida:")
        for l in leftover[:20]:
            print("  ", l[:160])
        sys.exit(2)


if __name__ == "__main__":
    main()
