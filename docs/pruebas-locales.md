# Pruebas en local con Sanghel

> Cuándo leer esto: al terminar cada PR, o cada lote de PRs de un plan, antes de dar el trabajo por terminado o pedir el merge.

Cada cambio se enseña funcionando en local antes de que Sanghel lo revise. El agente levanta el servidor, espera a que Sanghel inicie sesión y recorre con él las pantallas que cambiaron.

## Ambiente

- **El front local apunta al Supabase de producción** (`.env.local`): es el único ambiente que hay (decisión de Sanghel, 2026-12-18).
- Por eso, en la prueba:
  - Mirar y navegar es libre.
  - **Crear, editar o anular datos solo con un sí explícito de Sanghel** para esa acción. Si hay que probar una escritura, usar registros marcados `PRUEBA` y borrarlos o revertirlos al terminar.
  - Nunca aplicar migraciones ni correr scripts que escriban en la base como parte de la prueba sin un sí.

## Pasos

1. Rama de la tarea (o la que integra el lote) en el working tree; `pnpm lint`, `pnpm type-check` y `pnpm build` en verde.
2. **Levantar el servidor** con el navegador del app de Claude: `preview_start` con el nombre `expense-manager` (`.claude/launch.json` → `pnpm dev` en `http://localhost:3000`). No usar Bash para el servidor. Tiene que ser el puerto 3000 (callback de Google): `autoPort: false` hace que falle en vez de moverse. Si está ocupado (boccatta u otro proyecto), decirle a Sanghel qué proceso lo tiene y pedirle que lo libere; no matar procesos ajenos.
3. Abrir `http://localhost:3000/login` y **pedir a Sanghel que inicie sesión con Google**. El agente nunca escribe credenciales: espera a que Sanghel diga "listo".
4. Recorrer cada pantalla que cambió el PR (o cada PR del lote, en orden): navegar, revisar consola y red, captura de pantalla, en móvil y escritorio si la vista aplica a ambos.
5. Resumir a Sanghel qué se vio, con las capturas y cualquier error. Anotarlo en el PR (sección de pruebas) y en la ficha `docs/tareas/<n>.md`.
6. Dejar el servidor corriendo mientras Sanghel revisa; detenerlo (`preview_stop`) cuando lo diga.

## Lote de PRs de un plan

Si un plan genera varios PRs, la prueba se hace una vez al final del lote: se levanta el servidor una sola vez, Sanghel inicia sesión una vez y se recorre PR por PR (cambiando de rama entre uno y otro, o con la rama que los integra).
