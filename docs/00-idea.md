# 00 · Idea (Concepción)

## Problema

Los pagos que llegan por WhatsApp —capturas de transferencia, comprobantes de efectivo, mensajes en grupo— se registran hoy a mano: alguien abre la captura, identifica al pagador, busca sus facturas y anota el pago. Es lento, se presta a error y no deja trazabilidad verificable. El jefe no puede revisar cada captura, así que los pagos se pierden, se anotan mal o se atoran esperando aclaraciones.

## Usuarios

- **Remitentes:** cualquiera, particular o negocio, en chat privado o de grupo. Envían capturas y reciben la marca y el ID de la operación. Nadie es de confianza por defecto (plan v9 §21).
- **Jefe:** decide pendientes, overrides, sobrantes, aclaraciones post-OK y correcciones; ejecuta la reversión manualmente en el sistema (§8.6, §32–§33).
- **Goduser:** una sola persona que configura APP y sistema (§23).
- **Sistema externo:** dueño de facturación, saldos, tasas, estado de cuenta, reportes y contratos de endpoints (`System-10.md` §1–§2).

## Valor y éxito

Registrar pagos desde capturas sin trabajo manual. **Éxito de la v1: el 80 % de las capturas se registran sin intervención del jefe** (§22). Es una meta de arranque, revisable cuando haya datos reales.

## Alcance

**Dentro:**

- Flujo de ráfaga, marcas en el chat, estados de confianza (Zero trust / Trust), reparto multi-factura y sobrante, aclaración de pagador, escalado y override — todo en la APP (Parte 1).
- Registro de operaciones y efectivo con serial, tasas por moneda, estado de cuenta en una moneda, saldos de titular y reportes — todo en el sistema (`System-10.md` §1).
- **Compra/venta de divisas (Plugin C):** cambio en **dos piernas** (entrada y salida) que **entran ambas a la contabilidad** —ingreso y gasto enlazados al mismo ID de operación— para estados de cuenta y reportes; con **tasa efectiva** (tasa del grupo ± margen por cliente, moneda y lado), **factura emitida por el sistema** a solicitud de la APP en Trust, **confianza por cliente** y **cuentas por cobrar**. **Obligatorio en la v1** (prioridad **debe**; sigue siendo un plugin instalable) (plan v10 §38–§45).
- **Monedas COP, USD y VES** (digital y efectivo) y **catálogo configurable de medios de pago** con campos por medio, ampliable sin tocar código (plan v10 §43).
- Panel operativo del jefe en la APP; panel de reportes y reversión manual en el sistema (§32–§33).
- Endpoints consumidos por la APP, con contrato provisional v1 en paralelo hasta el plan técnico del sistema (§34).
- Plugins: A (serial de billete) y B (lector de tasas del grupo) — **opcionales** (podría); **C (compra/venta de divisas) — obligatorio en la v1** (debe) (Parte 3 y Parte 6 §38).

**Fuera (versión 1):**

- Reversión automática: es manual por el jefe en el sistema (§8.6).
- Bloqueo por serial duplicado: solo se informa, nunca se bloquea (§23).
- Conciliación bancaria: no se espera para marcar (§8.2).
- Confianza en el remitente: nada se registra por confianza en quien escribe (§21).
- Otras plataformas de mensajería: el canal es WhatsApp (§20).
- Roles múltiples: un solo goduser (§23).
- Lógica cruzada: ráfaga, marcas, trust y escalado no viven en el sistema (`System-10.md` §6); facturación, saldos y tasas no viven en la APP (`System-10.md` §1) — el plugin de divisas solo **solicita** la factura por contrato.

## Principios y restricciones no negociables

- **La única confirmación válida es el OK del sistema**; nada se marca sin OK de la API (§8.1).
- El LLM solo propone; las reglas duras bloquean siempre; el motor valida y ejecuta (§4).
- WhatsApp con **cuenta personal y librería no oficial**: el bloqueo del número es riesgo de proyecto aceptado; su mitigación se decide en la fase 2 (§20).
- **Servidor de 4 GB sin GPU**, modelos gratuitos y locales; la comparación con OCR/Classify de RunOnWeb se resuelve con evidencia en el plan técnico (§25).
- **Retención:** trazabilidad completa de capturas **1 año**, consultable **solo por el goduser**, con borrado automático al vencimiento (§30).
- **Volumen:** `SUP-01` — más de 200 capturas/día es una *estimación* del cliente (el número exacto lo reserva el cliente; el flujo es alto y puede ser mayor). Es la base de los RNF de volumen de la fase 1 (§37).
- **`SUP-02` — orden de las piernas de un cambio:** se espera primero la **entrada** del cliente y después la **salida** del negocio; si llega invertido o simultáneo, **se escala al jefe** (plan v10 §39). Se revisará en la fase 3.
- La configuración (endpoints, umbrales, límites, contador) la edita el goduser, la misma persona para APP y sistema (§23).
- **Lo propuesto en la concepción es provisional hasta consolidarse en la parte técnica** (fases 3 y 4): fórmulas, software de WhatsApp y contratos se cierran allí (plan v10, preámbulo de la Parte 6).

## Nivel de rigor

estándar — motivo: pagos con datos sensibles y dos sistemas; se descarta Completo (STRIDE completo, runbook, DORA) por esfuerzo, manteniendo amenazas y pruebas en versión breve. La suite §11 con WhatsApp y API simulados es exigencia propia del proyecto (§36), no del nivel.

## Preguntas abiertas

- [ ] Ninguna bloqueante para la puerta 1. Cerradas el 25-nov-2026: retención → 1 año, solo goduser (§30); monedas y medios → varias monedas y todos los medios (§31); panel del jefe → split APP operativo / SYSTEM reportes (§32). Cerradas el 26-nov-2026: monedas concretas → **COP/USD/VES digital y efectivo + catálogo configurable de medios** (plan v10 §43); alcance del cambio de divisas → **plugin C con dos piernas en la contabilidad** (plan v10 §38–§42).
- [ ] Los **17 pendientes técnicos** (plan v10 §12 = 7, `System-10.md` §7 = 10, incluidos los 4 nuevos del plugin C) se resuelven en las fases 2, 3 y 4; no bloquean esta puerta.

## Puerta 0

- [x] Una persona ajena entiende qué se construye y para quién
- [x] El alcance ampliado (plugin C de compra/venta de divisas, `SUP-02`, monedas COP/USD/VES) se entiende y queda **marcado como provisional hasta la fase técnica** (reverificada 2026-11-26)
