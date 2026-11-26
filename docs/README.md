# README — Bot de WhatsApp + Sistema externo

Dos softwares separados que se comunican por API.

- **`plan-bot-pagos-whatsapp-8.md`** — Plan del bot de WhatsApp: flujo de ráfaga, marcas, trust, reparto, escalado y corrección posterior. Incluye además las **directivas para la APP** (Parte 2), los **plugins instalables** (Parte 3) y las **decisiones de proyecto** de la v8 (Parte 4).
- **`System-8.md`** — Plan del sistema externo de facturación y pagos: operaciones, efectivo con serial, tasas por moneda, estado de cuenta en una moneda y saldos de titular. Define los **contratos de endpoints** que la APP consume. Los endpoints están marcados **TBD (por definir)** hasta el plan técnico del sistema.

**Versión vigente: v8** (25 nov 2026). Las anteriores están en `docs/archive/`: `plan-bot-pagos-whatsapp-7.md` y `System-7.md`, más la serie v1–v6 del plan del bot.

## Frontera en una tabla

| Objetivo                                           | APP                  | Plugins del bot             | Sistema                       |
| -------------------------------------------------- | -------------------- | --------------------------- | ----------------------------- |
| Flujo de ráfaga, marcas, trust, escalado, override | Dueño                | —                           | —                             |
| Modo estricto / flexible por campo                 | Dueño                | —                           | —                             |
| Serial de billete en efectivo                      | Consume config       | Dueño (config y extracción) | Almacena e informa duplicados |
| Flujo de caja / efectivo                           | Dispara registro     | —                           | Persiste                      |
| Tasas por moneda desde grupo de WhatsApp           | —                    | Lector / envío              | Guarda última tasa            |
| Estado de cuenta en una moneda                     | —                    | —                           | Dueño                         |
| Saldo del titular (multi-factura, abonos)          | Consulta y reparte   | —                           | Dueño del cálculo             |
| Contratos de endpoints                             | Configura en su JSON | —                           | Dueño del contrato (TBD)      |

## Contrato entre ambos

- La **APP consume endpoints** definidos por el **sistema**, declarados en el JSON configurable de la APP.
- Los **plugins del bot** son los únicos que envían la **tasa por moneda** y el **serial del billete**.
- La **única confirmación válida** para marcar en WhatsApp es el **OK del sistema**.
- La **reversión** es **manual por el jefe** en el sistema externo; la APP no revierte.

## Decisiones de proyecto de la v8

| Tema               | Decisión                                                                        |
| ------------------ | ------------------------------------------------------------------------------- |
| Alcance            | Los dos sistemas los construye el mismo equipo                                   |
| Canal              | WhatsApp con cuenta personal y librería no oficial; el bloqueo del número es riesgo de proyecto |
| Remitentes         | Cualquiera, particular o negocio, en privado o en grupo; nadie es de confianza por defecto |
| Éxito de la v1     | 80 % de las capturas registradas sin intervención del jefe                       |
| Panel del jefe     | Existe; su ubicación (APP o sistema) se decide en arquitectura                   |
| Infraestructura    | Servidor de 4 GB sin GPU, modelos gratuitos y locales                            |
| Configuración      | La edita el goduser, una sola persona para APP y sistema                         |
| Serial duplicado   | Solo se informa; nunca se bloquea por duplicado                                  |

Detalle en `plan-bot-pagos-whatsapp-8.md` §19–§26 y en `System-8.md` §8.

## Qué no se reabre

El plan general del bot (Parte 1 de `plan-bot-pagos-whatsapp-8.md`) está **cerrado**. Las Partes 2, 3 y 4 no modifican las decisiones de flujo, trust, marcas ni escalado.
