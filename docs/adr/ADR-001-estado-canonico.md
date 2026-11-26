# ADR-001: Estado canónico en docs/ESTADO.md

- **Estado:** aceptado
- **Fecha:** 2026-11-25
- **Requisitos que lo motivan:** previo a la fase 1 (sin IDs de requisito); sostiene la regla 2 de la skill `flujo-proyecto` (estado persistente) y la regla 10 (varios agentes, un solo estado).

## Contexto

El estado del proyecto había quedado en el tablero HTML (bloque `E`), mientras la skill que gobierna el flujo exige `docs/ESTADO.md` en texto plano. Dos fuentes posibles significa estados divergentes entre sesiones y agentes: el tablero dice una cosa y el `.md` otra, y no hay forma de saber cuál manda.

## Decisión

`docs/ESTADO.md` es la **única fuente de verdad** del estado (fase por parte, puertas, decisiones, siguiente paso), en texto plano y sin dependencias. El tablero `tablero-flujo-bot-pagos-whatsapp.html` es **una vista** que se refleja desde `ESTADO.md` al cerrar cada fase; su guía de actualización remite a `ESTADO.md` (§27).

## Alternativas descartadas

- **Solo el tablero HTML** — descartado: exige editar un bloque JS, cualquier herramienta o persona no puede leerlo ni escribirlo cómodamente, y rompe la regla 2 de la skill.
- **Dos fuentes paralelas (HTML + `.md`)** — descartado: divergen con el tiempo; alguien actualizará una y no la otra.

## Consecuencias

**Positivas:** cualquier agente, editor o persona retoma el trabajo leyendo un `.md`; sin dependencias; compatible con la skill y con `AGENTS.md`.
**Negativ / costos:** al cerrar una fase hay que reflejar el cambio en el tablero (costo bajo: su guía apunta a editar solo el bloque `E`).
**Cómo se revierte:** mover el estado de vuelta al HTML y eliminar `ESTADO.md` (bajo, pero rompe la skill).

