# Tablero de tareas

> Cuándo leer esto: al tomar, retomar o comentar una tarea, o al cambiarle el estado.

## Dónde están las tareas

- **Herramienta:** GitHub Issues
- **Repo:** `Sanghel/expense-manager`
- **Formato de la clave:** `#123` (número de issue). Las fichas del historial se llaman `docs/tareas/123.md`.
- **Cómo la lee el agente:** `gh issue view <n> -R Sanghel/expense-manager --comments`

## Qué mirar de cada tarea

- Objetivo, alcance y criterios de aceptación.
- Comentarios recientes y issues enlazadas.
- Adjuntos: se nombran, no se descargan sin permiso.

## Estados

Abierta → PR abierto (`Closes #n`) → cerrada al mergear Sanghel el PR.

## Comentarios y cambios en el tablero

- Crear issues es parte del flujo (`modificación` y `feature nueva` aprobada).
- Comentar, cerrar o reetiquetar otras issues solo cuando Sanghel lo pida.
