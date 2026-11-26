# ADR-003: Reversión decidida en la APP, ejecutada en el sistema, sin enlace

- **Estado:** aceptado
- **Fecha:** 2026-11-25
- **Requisitos que lo motivan:** previo a la fase 1; deriva de §8.5–§8.6 del plan v9 (corrección posterior al OK: escala al jefe; la reversión es manual en el sistema y la API del bot no revierte).

## Contexto

Cuando el jefe decide revertir desde el panel operativo de la APP (ADR-002), esa decisión tiene que llegar a la ejecución, que ocurre en el sistema. Hace falta un mecanismo de traspaso, pero §8.6 prohíbe que la API del bot realice reversiones, y los contratos de la APP son de solo lectura + registro de operaciones.

## Decisión

El panel de la APP **registra la decisión** de revertir con quién, por qué y las referencias (transacción registrada y evidencia corregida), y deja la operación marcada. La **ejecución es manual en el sistema**, sin endpoint de reversión para la APP y sin enlace automático entre paneles: el jefe abre el sistema por su cuenta (§33).

## Alternativas descartadas

- **Enlace directo APP → panel del sistema** — descartado: acoplamiento entre paneles y superficie de contrato nueva sin necesidad; el jefe ya usa ambos.
- **Endpoint de reversión consumido por la APP** — descartado: viola §8.6 de forma explícita.

## Consecuencias

**Positivas:** contrato mínimo; §8.6 intacto; queda constancia en la APP de que la reversión fue decidida y quién la decidió.
**Negativ / costos:** dos saltos manuales para el jefe; riesgo de que una decisión registrada quede sin ejecutarse (mitigación: la operación queda marcada como "reversión decidida, pendiente de ejecución" hasta que el jefe la confirme en el sistema).
**Cómo se revierte:** añadir después un enlace con contexto o un endpoint con autorización explícita del jefe (medio).

