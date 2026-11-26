# ADR-004: Contratos en paralelo con borrador v1 provisional

- **Estado:** aceptado
- **Fecha:** 2026-11-25
- **Requisitos que lo motivan:** previo a la fase 1; deriva de §16 del plan v9 (los contratos son del sistema; la APP solo los declara y consume) y de System-9 §2 y §7 (los endpoints están TBD hasta el plan técnico del sistema).

## Contexto

Los 5 endpoints del sistema están TBD, y §16 impide que la APP defina sus propios contratos. Esperar a que el plan técnico del sistema cierre los contratos serializa el trabajo: el bot no puede avanzar. Hacerlo al revés (bot definiendo la API) invertiría la regla de la frontera.

## Decisión

Bot y sistema avanzan en **paralelo** con un **borrador provisional v1** de contratos (rutas, payloads, auth, timeouts, códigos) tratado como no definitivo; el plan técnico del sistema los cierra después. La APP construye contra una **API simulada** que implementa ese borrador (§34).

## Alternativas descartadas

- **Sistema primero** — descartado: serializa las fases y retrasa todo el bot hasta cerrar contratos.
- **Bot primero con API simulada propia** — descartado: invierte §16; el sistema tendría que adaptarse a lo que el bot inventó.

## Consecuencias

**Positivas:** las dos piezas corren a la vez; el simulador que nace del borrador es además la base de la suite §11 (ADR-005).
**Negativ / costos:** riesgo de rehacer el JSON de la APP si el contrato definitivo cambia (mitigación: aislar la capa de contrato en un solo módulo y versionar el borrador como provisional).
**Cómo se revierte:** el borrador se reemplaza por el contrato definitivo cuando el plan técnico del sistema lo cierre; el coste depende de cuánto se haya aislado la capa (medio-bajo si está aislada).

