# README — Bot de WhatsApp + Sistema externo

Dos softwares separados que se comunican por API.

- **`plan-bot-pagos-whatsapp-10.md`** — Plan de la APP (bot de WhatsApp): flujo de ráfaga, marcas, trust, reparto, escalado y corrección posterior. Incluye además las **directivas para la APP** (Parte 2), los **plugins instalables** (Parte 3), las **decisiones de proyecto** de la v8 (Parte 4, §19–§26), las **decisiones de la segunda ronda** de la v9 (Parte 5, §27–§37) y la **compra/venta de divisas (Plugin C)** de la v10 (Parte 6, §38–§45).
- **`System-10.md`** — Plan del sistema externo de facturación y pagos: operaciones, efectivo con serial, tasas por moneda, estado de cuenta en una moneda, saldos de titular y **compra/venta de divisas (§10)**. Define los **contratos de endpoints** que la APP consume —marcados **TBD** hasta su plan técnico— y sus decisiones (§8–§10).
- **`ESTADO.md`** — **Fuente canónica del estado**: fase por parte (bot y sistema), puertas, decisiones y siguiente paso. Se lee antes de trabajar en cualquier sesión.
- **`../tablero-flujo-bot-pagos-whatsapp.html`** — vista del estado en el navegador: fases por parte, puertas, preguntas y bitácora. Se refleja desde `ESTADO.md`; no es una fuente independiente.
- **`../AGENTS.md`** — punto de entrada de los agentes: apunta a `docs/ESTADO.md`.

**Versión vigente: v10** (26 nov 2026). Las anteriores están en `docs/archive/`: `plan-bot-pagos-whatsapp-9.md`, `System-9.md`, `plan-bot-pagos-whatsapp-8.md`, `System-8.md`, la serie v1–v7 del plan del bot y `System-7.md`.

## Frontera en una tabla

| Objetivo                                           | APP                  | Plugins del bot             | Sistema                       |
| -------------------------------------------------- | -------------------- | --------------------------- | ----------------------------- |
| Flujo de ráfaga, marcas, trust, escalado, override | Dueño                | —                           | —                             |
| Modo estricto / flexible por campo                 | Dueño                | —                           | —                             |
| Panel del jefe                                     | Operativo: pendientes, overrides, sobrantes, escalados | — | Reportes y reversión manual |
| Serial de billete en efectivo                      | Consume config       | Dueño (config y extracción) | Almacena e informa duplicados |
| Flujo de caja / efectivo                           | Dispara registro     | —                           | Persiste                      |
| Tasas por moneda desde grupo de WhatsApp           | —                    | Lector / envío              | Guarda última tasa            |
| Estado de cuenta en una moneda                     | —                    | —                           | Dueño                         |
| Saldo del titular (multi-factura, abonos)          | Consulta y reparte   | —                           | Dueño del cálculo             |
| Compra/venta de divisas                            | Opera el flujo y solicita la factura | Dueño (Plugin C: par de piernas, tasa efectiva, timeout y cancelación) — **obligatorio en v1** | Dueño de clientes, márgenes, facturación, gastos, cuentas por cobrar y reportes |
| Contratos de endpoints                             | Configura en su JSON | —                           | Dueño del contrato (TBD)      |

## Contrato entre ambos

- La **APP consume endpoints** definidos por el **sistema**, declarados en el JSON configurable de la APP; avanzan con **borrador provisional v1** hasta el plan técnico del sistema (§34).
- Los **plugins del bot** son los únicos que envían la **tasa por moneda** y el **serial del billete**.
- La **única confirmación válida** para marcar en WhatsApp es el **OK del sistema**.
- El **plugin de divisas** solo **solicita** la emisión de facturas por contrato (`POST /facturas`, TBD); la facturación sigue siendo del sistema (§42). Sus **dos piernas** (ingreso y gasto) entran **ambas** a estados de cuenta y reportes, enlazadas al mismo ID de operación (§39).
- La **reversión** se **decide en la APP** (queda registrada con quién y por qué) y se **ejecuta manualmente en el sistema**, sin enlace entre paneles (§33); la API del bot no revierte (§8.6).

## Decisiones de proyecto (v9–v10)

| Tema               | Decisión                                                                        |
| ------------------ | ------------------------------------------------------------------------------- |
| Alcance            | Los dos sistemas los construye el mismo equipo (§19)                            |
| Canal              | WhatsApp con cuenta personal y librería no oficial; el bloqueo del número es riesgo de proyecto (§20) |
| Remitentes         | Cualquiera, particular o negocio, en privado o en grupo; nadie es de confianza por defecto (§21) |
| Éxito de la v1     | 80 % de las capturas registradas sin intervención del jefe (§22)                |
| Panel del jefe     | Split: operativo en la APP, reportes y reversión en el sistema (§32)            |
| Reversión          | Se decide en la APP, se ejecuta en el sistema, sin enlace (§33)                 |
| Retención          | Trazabilidad completa 1 año, solo goduser, con borrado automático (§30)         |
| Monedas y medios   | COP, USD y VES (digital y efectivo) + catálogo configurable de medios desde la v1 (§31, concreto en §43) |
| Infraestructura    | Servidor de 4 GB sin GPU, modelos gratuitos y locales (§25)                     |
| Configuración      | La edita el goduser, una sola persona para APP y sistema (§23)                 |
| Serial duplicado   | Solo se informa; nunca se bloquea por duplicado (§23)                           |
| Nivel de rigor     | Estándar (§29)                                                                  |
| Estado             | `docs/ESTADO.md` canónico; el tablero HTML es la vista (§27–§28)                |
| Arranque           | Modo sombra: Zero trust puro midiendo coincidencia antes de activar Trust (§35) |
| Aceptación         | Suite automatizada: 17 escenarios de §11 + CA-18–CA-28 = 28 (§36, §45)          |
| Contratos          | Avance en paralelo con borrador v1 provisional (§34)                            |
| Volumen            | `SUP-01`: más de 200 capturas/día, estimación del cliente (§37)                 |
| Plugin C           | Compra/venta de divisas: dos piernas en la contabilidad, tasa efectiva y confianza por cliente (§38–§42) |
| Prioridades        | Núcleo y plugin C = debe; reportes = debería; plugins A y B = podría (26-nov-2026) |
| Orden de piernas   | `SUP-02`: entrada primero, salida después; invertido → escala al jefe (§39)     |
| Provisional        | Lo de la concepción es provisional hasta consolidarse en la parte técnica (Parte 6) |

Detalle en `plan-bot-pagos-whatsapp-10.md` §19–§45 y en `System-10.md` §8–§10.

## Qué no se reabre

El plan general del bot (Parte 1 de `plan-bot-pagos-whatsapp-10.md`) está **cerrado**. Las Partes 2–6 no modifican las decisiones de flujo, trust, marcas ni escalado; si algo pareciera contradecir la Parte 1, gana la Parte 1. La **Parte 6** añade alcance (plugin C) y su contenido es **provisional hasta la fase técnica** (fases 3 y 4).
