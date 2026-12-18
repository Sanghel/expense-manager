# Ramas y despliegue

> Cuándo leer esto: antes de crear una rama, abrir un PR o confirmar un despliegue. Paso a paso completo en `rules/github-flow.md` y `rules/deploy-guide.md`.

## Ramas que despliegan (nunca push directo)

- `main` → producción en Vercel (`.github/workflows/deploy.yml`, job Deploy Production).
- `develop` → preview en Vercel. Los PRs a `main` también despliegan preview.

## Rama base de una tarea

- Sale de `origin/develop` actualizado.
- Nombre: `feature/<issue>-<slug>` (también se usan `chore/<issue>-…` para releases y limpieza).

## PRs

- Tarea: PR a `develop` con `Closes #<issue>` y qué se probó (incluida la prueba en local de `docs/pruebas-locales.md`).
- Release: PR `develop → main`. Sanghel revisa y mergea.

## Validar antes de subir

- `pnpm lint`, `pnpm type-check`, `pnpm build`, `pnpm format:check` y los `pnpm test:*` del área tocada.

## Confirmar que un despliegue llegó

- Estado del workflow Deploy to Vercel del commit y el deployment en Vercel.
