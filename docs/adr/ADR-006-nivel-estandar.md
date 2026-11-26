# ADR-006: Nivel de rigor estándar

- **Estado:** aceptado
- **Fecha:** 2026-11-25
- **Requisitos que lo motivan:** previo a la fase 1; fija el nivel de la fase 0 (§29 del plan v9).

## Contexto

La skill define tres niveles. El criterio de "Completo" apunta a pagos, datos sensibles y múltiples integraciones —caso de este proyecto—, pero conlleva matriz de amenazas STRIDE completa, runbook y métricas DORA. El usuario eligió estándar tras evaluar el esfuerzo.

## Decisión

Nivel **estándar**: un documento por fase con amenazas y pruebas en versión breve. Sin matriz STRIDE completa, sin runbook formal ni métricas DORA. La suite §11 y los simuladores (ADR-005) son **exigencia propia del proyecto**, no del nivel (§29).

## Alternativas descartadas

- **Completo** — descartado por esfuerzo: añade matriz-amenazas, runbook y DORA como entregables obligatorios.
- **Mini** — descartado: un solo `PROYECTO.md` no encaja con pagos, datos sensibles y dos sistemas.

## Consecuencias

**Positivas:** menos documentos que mantener; foco en los entregables que deciden arquitectura.
**Negativ / costos:** sin runbook formal ni métricas DORA; los riesgos se documentan en versión breve en `02-riesgos.md`.
**Cómo se revierte:** subir a Completo en cualquier momento es válido (bajo: añadir los tres documentos); bajar de nivel no, según la regla de la skill.

