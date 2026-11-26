# Estado del proyecto

- **Proyecto:** Bot de pagos por WhatsApp (dos partes: APP bot y sistema externo)
- **Nivel de rigor:** estándar — motivo: pagos con datos sensibles y dos sistemas; sin STRIDE completo, runbook ni DORA (plan v9 §29)
- **Fase actual:** 1 · Requisitos 🔒 (ambas partes)
- **Incremento actual:** aún no aplica
- **Última actualización:** 2026-11-26

## Estado por parte

| Parte | Documento | Fase | Nota |
|---|---|---|---|
| Bot (APP) | `plan-bot-pagos-whatsapp-10.md` | 1 · Requisitos 🔒 | v10 con Parte 6 (plugin C); requisitos redactados en `01-requisitos.md`, falta aprobación |
| Sistema (System) | `System-10.md` | 1 · Requisitos 🔒 | v10 con §10 (compra/venta de divisas); 9 endpoints TBD: los contratos se cierran en la fase 3, con borrador v1 en paralelo (§34) |

## Convención de documentos (dos partes, un solo docs/)

- Los entregables por fase son **un archivo único** (`01-requisitos.md`, `04-arquitectura.md`, …) con **dos secciones**: `## Bot (APP)` y `## System`.
- Lo exclusivo de una parte va en su sección; lo que comparten (contratos, requisitos comunes) en una sección `## Común` del mismo archivo.
- La tabla "Estado por parte" manda sobre el avance; el archivo por fase recoge las dos.
- Los ADR viven en `docs/adr/` con el formato de `0000-plantilla.md` y se referencian en la lista de decisiones de abajo.

## Puertas

| # | Fase | Estado | Aprobada por / evidencia |
|---|---|---|---|
| 0 | Concepción | superada | 2026-11-25 · `docs/00-idea.md` completo, `SUP-01` registrado, nivel estándar confirmado · **reabierta y reverificada 2026-11-26** por la ampliación de alcance (plugin C, `SUP-02`, monedas COP/USD/VES) |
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

## Decisiones (plan v9/v10 Partes 5–6 y `System-10.md` §9–§10 — 25 y 26-nov-2026)

Registro formal en `docs/adr/`: **ADR-001** estado canónico · **ADR-002** panel en split · **ADR-003** reversión sin enlace · **ADR-004** contratos con borrador v1 en paralelo · **ADR-005** suite §11 automatizada · **ADR-006** nivel estándar.

1. Fuente de estado: `docs/ESTADO.md` es canónico; el tablero HTML es su vista (§27, ADR-001).
2. Un solo tablero con una pista de fase por parte: bot y sistema (§28).
3. Nivel de rigor: estándar (§29).
4. Retención: trazabilidad completa 1 año, solo goduser (§30).
5. Monedas y medios de la v1: **COP, USD y VES** (digital y efectivo) + **catálogo configurable de medios** con campos por medio (§31, concreto en v10 §43).
6. Panel del jefe: operativo en la APP, reportes y reversión en el sistema (§32).
7. Reversión: se decide en la APP, se ejecuta en el sistema, sin enlace entre paneles (§33).
8. Contratos: avance en paralelo con borrador v1 provisional (§34).
9. Arranque en modo sombra: Zero trust puro midiendo coincidencia antes de activar Trust (§35).
10. Tabla §11 = suite de aceptación automatizada; con la v10 son **28 casos** (§36, v10 §45).
11. **Plugin C (v10 §38–§39):** compra/venta de divisas en **dos piernas** — ingreso y gasto **ambos a la contabilidad**, enlazados al mismo ID de operación, visibles en estados de cuenta y reportes; puede iniciarlo el cliente o el negocio.
12. **Tasa efectiva (v10 §40):** tasa del grupo (compra/venta por moneda) **± margen del cliente** por moneda y lado; la casa de cambio compra barato y vende caro; convención exacta → fase técnica.
13. **Cuenta destino y cancelación (v10 §41):** sale del mensaje del cliente (Nequi = cuenta y contacto separados); sin cuenta → espera + pregunta + timeout configurable → escala con lista de cuentas sugeridas; cancelación antes del registro = sin operación; mensajes salientes solo dentro del plugin.
14. **Facturación y confianza (v10 §42):** en Trust el bot **solicita la factura** (contrato nuevo, sistema dueño); en Zero trust escala; el pago posterior entra por §5.1; confianza por cliente decidida por el jefe con reporte de **cuentas por cobrar**.
15. **Principio (v10 Parte 6):** lo propuesto en la concepción es **provisional hasta consolidarse en la parte técnica** (fases 3 y 4).
16. **Prioridades v1 (fase 1, 26-nov-2026):** núcleo y **plugin C = debe**; reportes = debería; plugins A y B = podría.
17. **Límites de egreso (v10 §44):** límite por operación y por día por moneda; al exceder, no procede y escala al jefe (RF-BOT-25, CA-28).
18. **Cliente sin registrar (v10 §42):** Trust → el bot pide los datos faltantes y da de alta al cliente por endpoint **antes** de registrar; Zero trust → escala al jefe, que autoriza el alta o la registra manualmente (RF-BOT-26, CA-27).
19. **Cierre y pagos (v10 §39, §42):** la operación de cambio **se cierra con las dos piernas registradas** (la factura sigue su ciclo por separado); un pago anterior a la factura **siempre escala**.
- `SUP-01`: más de 200 capturas/día, estimación del cliente (§37).
- `SUP-02`: en un cambio, entrada primero y salida después; invertido o simultáneo → escala al jefe (v10 §39).

## Preguntas abiertas

- [ ] **Cero bloqueantes.** Verificadas al redactar `01-requisitos.md`.
- [ ] 4 no bloqueantes → fase 3: convención de cotización y fórmula del margen por lado; fórmula de consolidación de las dos piernas sin doble valor; tratamiento contable de la compra de divisas por el negocio; catálogo real de bancos y campos por medio (más el software para leer mensajes salientes, v10 §44).
- [ ] **17 pendientes técnicos** (plan v10 §12 = 7, `System-10.md` §7 = 10; 4 son del plugin C) → fases 2, 3 y 4.

## Bitácora de cambios hacia atrás

| Fecha | Fase reabierta | Motivo | Documentos corregidos | Puertas reverificadas |
|---|---|---|---|---|
| 2026-11-26 | 0 · Concepción | Ampliación de alcance: plugin C de compra/venta de divisas (dos piernas a la contabilidad), `SUP-02` y monedas/medios concretos (COP/USD/VES + catálogo) | `00-idea.md`, plan v10 (Parte 6), `System-10.md` (§10), `README.md`, tablero | 0 (no es 🔒) — reverificada 2026-11-26; 1 en curso |

## Siguiente paso

**Fase 1: someter la puerta 1 🔒** — `docs/01-requisitos.md` está redactado (RF-BOT-01–26, RF-SYS-01–15, RNF-01–10, RIA-01–04, CA-01–28) con prioridades y trazabilidad sin huecos; el plugin C es **debe** (obligatorio en la v1, decisión del 26-nov-2026). Falta **tu aprobación** para pasar a la fase 2.
