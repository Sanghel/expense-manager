<!-- BEGIN:nextjs-agent-rules -->

# This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` before writing any code. Heed deprecation notices.

<!-- END:nextjs-agent-rules -->

# Expense Manager — guía del proyecto

App de finanzas personales (Next.js 16 + Chakra UI v3 + Supabase; antes InsForge, migrado en #622).
Principios no negociables: `~/Documents/Obsidian Vault/expense-manager/docs/constitution.md`
(**por verificar**: esa ruta no existe en esta Mac a 2026-12-18; preguntar a Sanghel dónde está el vault).

## Flujo de trabajo

### Clasifica cada mensaje antes de actuar

Empieza **cada respuesta** con una línea `**Tipo:** <categoría>` y actúa según ella:

| Categoría       | Qué es                                                    | Qué hacer                                                         |
| --------------- | --------------------------------------------------------- | ----------------------------------------------------------------- |
| `consulta`      | Pregunta, análisis, revisión, explicación                 | Responder. Sin cambios en código ni en el vault.                  |
| `modificación`  | Cambiar una funcionalidad ya implementada (incluye fixes) | Issue → rama → PR (`docs/ramas-y-despliegue.md`).                 |
| `feature nueva` | Funcionalidad nueva                                       | Plan corto con aprobación de Sanghel y después issue → rama → PR. |

Si el mensaje encaja en más de una, o no está claro, di cuál interpretas y pregunta antes de tocar nada.

### Feature nueva: plan, después issue → rama → PR

1. Plan corto (alcance, archivos, tests). **Parar** y esperar la aprobación explícita de Sanghel.
2. Aprobado → crear las issues (`rules/github-flow.md`).
3. Rama `feature/<issue>-<slug>` desde `develop`, con tests, y PR hacia `develop`.
4. **Cada PR (o lote de PRs de un plan) se prueba en local con Sanghel** antes de pedir el merge: levantar el servidor,
   esperar a que inicie sesión y recorrer los cambios (`docs/pruebas-locales.md`).
5. El trabajo llega a `main` con el PR `develop → main` (aprobado y mergeado por Sanghel).

## Reglas que siempre aplican

- **Sanghel revisa y mergea los PRs.** Nunca push directo a `develop` ni `main` (los dos despliegan en Vercel), ni
  `gh pr merge` salvo que Sanghel lo pida para ese PR.
- **Secretos:** no leer, mostrar ni commitear `.env*` ni claves; variables nuevas en `.env.example`.
- **El local usa el Supabase de producción** (único ambiente): en las pruebas solo se navega; crear, editar o borrar
  datos requiere el sí de Sanghel.
- **Validar antes de terminar:** `pnpm lint`, `pnpm type-check`, `pnpm build` y los `pnpm test:*` que toque el cambio.
- **Cambios acotados:** sin refactors ni formateos masivos que no se pidieron. Sin dependencias nuevas sin preguntar.
- **Toda tarea tiene ficha** en `docs/tareas/<issue>.md`, actualizada con cada commit, PR, prueba o despliegue.

## Documentación (ábrela solo cuando la necesites)

- `docs/ramas-y-despliegue.md` — antes de crear una rama, abrir un PR o confirmar un despliegue
- `docs/pruebas-locales.md` — al terminar un PR o un lote de PRs, para probarlo en local con Sanghel
- `docs/tablero.md` — al tomar, retomar o comentar una issue
- `docs/tareas/README.md` — para saber qué se hizo, cuándo y en qué quedó una tarea
- `docs/migracion-supabase.md` — al tocar acceso a datos o algo que venía de InsForge
- `docs/specs/` y `docs/plans/` — antes de implementar una feature que ya tiene diseño o plan
- `rules/github-flow.md` y `rules/deploy-guide.md` — paso a paso completo de git y de despliegue

## Mantener este archivo pequeño

Aquí solo van reglas que, si se rompen, hacen daño, y el índice. Todo lo demás va a un doc de `docs/` con su línea
en el índice (qué es y **cuándo** leerlo). Los docs se enlazan con ruta normal, nunca con `@`.
