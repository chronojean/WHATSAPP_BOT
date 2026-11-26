# ADR-005: Tabla §11 como suite de aceptación automatizada

- **Estado:** aceptado
- **Fecha:** 2026-11-25
- **Requisitos que lo motivan:** previo a la fase 1; formaliza §36 del plan v9 y usa las 17 filas de §11 como criterios de aceptación.

## Contexto

La tabla §11 lista 17 situaciones con su resultado esperado. Verificarlas a mano exige mandar capturas reales, esperar los 5 minutos y mirar reacciones cada vez que el código cambia: lento, propenso a saltos y sin protección de regresiones. Construir sin quemar el número de WhatsApp ya exige simuladores de WhatsApp y de API.

## Decisión

Las **17 filas se convierten en casos Dado / Cuando / Entonces ejecutables** con WhatsApp y API simulados. **Regla:** cada fila implementada queda automatizada antes de dar un incremento por terminado; al final, las 17 corren solas en cada cambio y su salida es la evidencia de la fase 7 (§36).

## Alternativas descartadas

- **Verificación manual con evidencia escrita** — descartado: sin protección de regresiones y coste alto por incremento.
- **Automatizar solo los casos críticos (API, marcas, ráfaga)** — descartado: deja a mano justo las decisiones del jefe (override, sobrante, escalado, borrado), que son las más delicadas de verificar.

## Consecuencias

**Positivas:** regresiones detectadas en segundos; evidencia de verificación automática y fechada; los simuladores sirven además para construir sin WhatsApp real.
**Negativ / costos:** hay que diseñar el bot con puntos de inyección (drivers falsos) desde el incremento 1; mantenimiento continuo de la suite.
**Cómo se revierte:** pasar a verificación manual es posible, pero se pierde la protección de regresiones (alto si se abandona tarde).

