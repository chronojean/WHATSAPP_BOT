# Estado del proyecto

- **Proyecto:** Bot de pagos por WhatsApp (dos partes: APP bot y sistema externo)
- **Nivel de rigor:** estándar — motivo: pagos con datos sensibles y dos sistemas; sin STRIDE completo, runbook ni DORA (plan v9 §29)
- **Fase actual:** 1 · Requisitos 🔒 (ambas partes)
- **Incremento actual:** aún no aplica
- **Última actualización:** 2026-11-25

## Estado por parte

| Parte | Documento | Fase | Nota |
|---|---|---|---|
| Bot (APP) | `plan-bot-pagos-whatsapp-9.md` | 1 · Requisitos 🔒 | Plan general cerrado (Parte 1); faltan RF/RNF y criterios de aceptación |
| Sistema (System) | `System-9.md` | 1 · Requisitos 🔒 | Endpoints TBD: los contratos se cierran en la fase 3, con borrador v1 en paralelo (§34) |

## Convención de documentos (dos partes, un solo docs/)

- Los entregables por fase son **un archivo único** (`01-requisitos.md`, `04-arquitectura.md`, …) con **dos secciones**: `## Bot (APP)` y `## System`.
- Lo exclusivo de una parte va en su sección; lo que comparten (contratos, requisitos comunes) en una sección `## Común` del mismo archivo.
- La tabla "Estado por parte" manda sobre el avance; el archivo por fase recoge las dos.
- Los ADR viven en `docs/adr/` con el formato de `0000-plantilla.md` y se referencian en la lista de decisiones de abajo.

## Puertas

| # | Fase | Estado | Aprobada por / evidencia |
|---|---|---|---|
| 0 | Concepción | superada | 2026-11-25 · `docs/00-idea.md` completo, `SUP-01` registrado, nivel estándar confirmado |
| 1 | Requisitos 🔒 | en curso | — |
| 2 | Riesgos y viabilidad | pendiente | |
| 3 | Plan técnico 🔒 | pendiente | |
| 4 | Arquitectura y diseño 🔒 | pendiente | |
| 5 | Plan de entrega | pendiente | |
| 6 | Construcción (por incremento) | pendiente | |
| 7 | Verificación (por incremento) | pendiente | |
| 8 | Despliegue 🔒 (por incremento) | pendiente | |
| 9 | Operación (por incremento) | pendiente | |
| 10 | Mantenimiento y retiro | pendiente | |

Estados: pendiente · en curso · superada · reabierta.
Las fases 6–9 se reabren en cada incremento; la fila resume el incremento actual y la evidencia vive en `07-verificacion.md`.
La fase 0 no es 🔒 y se cerró el 2026-11-25; la puerta 1 exige aprobación humana antes de pasar a la fase 2.

## Decisiones (plan v9 Parte 5 y `System-9.md` §9 — 25-nov-2026)

Registro formal en `docs/adr/`: **ADR-001** estado canónico · **ADR-002** panel en split · **ADR-003** reversión sin enlace · **ADR-004** contratos con borrador v1 en paralelo · **ADR-005** suite §11 automatizada · **ADR-006** nivel estándar.

1. Fuente de estado: `docs/ESTADO.md` es canónico; el tablero HTML es su vista (§27, ADR-001).
2. Un solo tablero con una pista de fase por parte: bot y sistema (§28).
3. Nivel de rigor: estándar (§29).
4. Retención: trazabilidad completa 1 año, solo goduser (§30).
5. Monedas y medios de la v1: varias monedas y todos los medios (§31).
6. Panel del jefe: operativo en la APP, reportes y reversión en el sistema (§32).
7. Reversión: se decide en la APP, se ejecuta en el sistema, sin enlace entre paneles (§33).
8. Contratos: avance en paralelo con borrador v1 provisional (§34).
9. Arranque en modo sombra: Zero trust puro midiendo coincidencia antes de activar Trust (§35).
10. Tabla §11 = suite de aceptación automatizada de 17 escenarios (§36).
- `SUP-01`: más de 200 capturas/día, estimación del cliente (§37).

## Preguntas abiertas

- [ ] Ninguna bloqueante. Verificar al redactar `01-requisitos.md` que no aparezcan nuevas.
- [ ] 13 pendientes técnicos (plan v9 §12 = 7, `System-9.md` §7 = 6) → fases 2, 3 y 4.

## Bitácora de cambios hacia atrás

| Fecha | Fase reabierta | Motivo | Documentos corregidos | Puertas reverificadas |
|---|---|---|---|---|

## Siguiente paso

**Fase 1 en curso — redactar `docs/01-requisitos.md`**, con dos secciones (`## Bot (APP)` y `## System`, según la convención de arriba):

- **Bot (APP):** RF de ráfaga (§1–§2), marcas (§3), trust (§4), reparto y sobrante (§5), aclaración de pagador (§6), efectivo (§7), trazabilidad (§8), escalado y override (§9), resultados mixtos (§10), panel operativo (§32), estricto/flexible por campo (§14) y flujo de caja (§15). Cada RF con criterio Dado / Cuando / Entonces apoyado en su fila de §11.
- **System:** RF de operaciones, efectivo con serial, tasas, estado de cuenta, saldo del titular, consulta de facturas, reportes y reversión (`System-9.md` §1–§2 y §9).
- **Común:** RNF de retención 1 año solo goduser (§30), volumen con `SUP-01`, tiempos del contador de 5 minutos, costo en servidor de 4 GB (§25) y respaldo del sistema.
- Priorizar (debe / debería / podría), cero preguntas bloqueantes y **someter la puerta 🔒 a aprobación** antes de la fase 2.
