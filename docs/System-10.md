# SYSTEM — Sistema externo de facturación y pagos

Documento de planificación del **software externo**. Es un software separado de la APP (bot de WhatsApp). Aquí se ubican los endpoints, la persistencia y las reglas propias del sistema.

- **Alcance:** facturación, saldos del titular, tasas por moneda, estado de cuenta consolidado, registro de operaciones (incluido efectivo con serial) y **compra/venta de divisas (plugin C)**.
- **Fuera de alcance:** la lógica de ráfaga, marcas en chat, trust, escalado y override del bot. Eso vive en la APP (ver `plan-bot-pagos-whatsapp-10.md`).

---

## 1. Responsabilidades del sistema

| Área                       | Responsabilidad                                                                                       |
| -------------------------- | ----------------------------------------------------------------------------------------------------- |
| **Operaciones**            | Recibe y persiste operaciones enviadas por la APP.                                                    |
| **Efectivo**               | Persiste operaciones en efectivo, incluido el **serial del billete**.                                 |
| **Serial**                 | **Solo almacena e informa duplicados.** No define obligatoriedad por moneda.                          |
| **Tasas por moneda**       | Guarda la **última tasa enviada por el grupo** (compra / venta).                                      |
| **Estado de cuenta**       | Consolida el estado de cuenta en **una única moneda** de visualización, aplicando las tasas vigentes. |
| **Saldo del titular**      | Administra saldos con **multi-factura** y **abonos parciales**.                                       |
| **Consulta de facturas**   | Expone facturas y abonos para que la APP realice el reparto.                                          |
| **Clientes**               | Guarda por cliente: WhatsApp, **cuentas por moneda**, **confianza** y **margen por moneda y lado** (compra / venta). |
| **Emisión de facturas**    | Crea facturas cuando la APP lo solicita dentro del plugin de divisas (Trust).                        |
| **Compra/venta de divisas**| Persiste la **operación de cambio con sus dos transacciones** enlazadas al ID (entrada y salida).     |
| **Gastos**                 | Registra los **egresos** de una operación (la moneda entregada) para caja, estados de cuenta y reportes. |
| **Cuentas por cobrar**     | Informa qué clientes deben y cuánto (facturas sin pagar de clientes con confianza).                  |
| **Sugerencia de cuentas**  | Sugiere cuentas destino **por moneda**, ordenadas por **frecuencia o recencia** de uso.              |
| **Contratos de endpoints** | Define rutas, métodos, payloads, autenticación, timeouts y semántica de respuesta.                    |

---

## 2. Endpoints (contratos definidos por el sistema)

Los contratos son propiedad del sistema. La APP los declara y consume desde su JSON configurable.

> **Estado:** todos los endpoints están **TBD (por definir)**. La tabla fija la **intención funcional**; rutas, payloads, auth y códigos exactos se cierran en el plan técnico del sistema.

| Endpoint                    | Estado  | Uso                                                           | Notas                                                                                                        |
| --------------------------- | ------- | ------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| `POST /operaciones`         | **TBD** | Registro de operación.                                        | Incluye serial de efectivo cuando aplique. Debe responder OK/ID y **aviso de duplicado** cuando corresponda. |
| `GET /facturas`             | **TBD** | Consulta de facturas para reparto.                            | Devuelve facturas vigentes y abonos.                                                                         |
| `GET /titulares/{id}/saldo` | **TBD** | Consulta de saldo del titular.                                | Multi-factura y abonos.                                                                                      |
| `PUT /tasas/{moneda}`       | **TBD** | Recibe la **última tasa** (compra / venta) del plugin lector. | El sistema guarda la última enviada.                                                                         |
| `GET /tasas/{moneda}`       | **TBD** | Consulta de tasa vigente.                                     | Opcional; para mostrar tasa al bot si se requiere. Añade la **tasa efectiva por cliente** (grupo ± margen) cuando aplique (§10).  |
| `POST /facturas`            | **TBD** | **Emisión de factura** a solicitud de la APP (plugin de divisas, modo Trust). | Contrato nuevo de la v10 (§10); el sistema es dueño de la facturación.              |
| `GET /clientes`             | **TBD** | Consulta/actualización de clientes: WhatsApp, cuentas por moneda, confianza y márgenes. | Soporta confianza por cliente y tasa efectiva (§10).                          |
| `POST /clientes`            | **TBD** | **Alta de cliente** solicitada por la APP (plugin de divisas, modo Trust). | En Zero trust el jefe lo registra manualmente (§10.1).                        |
| `GET /cuentas-sugeridas`    | **TBD** | Lista de **cuentas destino sugeridas** por moneda.           | Ordenadas por frecuencia o recencia de uso; la usa el bot al escalar por cuenta faltante (§10). |

**Notas de contrato:**

- Los paths, payloads y auth exactos se definen en el plan técnico del sistema.
- La semántica de **OK** y de **aviso de duplicado** es la que consume la APP; el bot no reinterpreta: si no hay OK, no marca (según `plan-bot-pagos-whatsapp-10.md` §8).

---

## 3. Persistencia

- **Operaciones:** todas las operaciones recibidas de la APP, con ID interno del sistema y correlación con el ID del bot cuando aplique.
- **Efectivo:** operación + pagador + monto + **serial**. El serial se almacena siempre; el aviso de duplicado se devuelve cuando se detecta.
- **Tasas por moneda:** historial de tasas recibidas del plugin; la **última** es la vigente.
- **Facturas y abonos:** por titular, con saldo por factura y saldo total.
- **Clientes:** WhatsApp, cuentas por moneda, atributo de confianza y margen por moneda y lado (compra / venta).
- **Cambios de divisas:** la operación con sus **dos transacciones** enlazadas al mismo ID; la salida queda además como **gasto** de la operación.
- **Gastos:** egresos por operación, visibles en estados de cuenta y reportes.
- **Estado de cuenta:** vista consolidada en la moneda configurada, calculada con las tasas vigentes.

---

## 4. Reglas del sistema

- El sistema **no decide** obligatoriedad del serial ni por moneda ni por tipo de operación. Esa decisión vive en el plugin del bot.
- El sistema **sí informa** duplicados de serial al recibir una operación.
- El sistema **no revierte** operaciones por decisión propia. La reversión es **manual por el jefe** desde el propio sistema externo (coherente con `plan-bot-pagos-whatsapp-10.md` §8).
- El sistema **guarda la última tasa** enviada por el grupo de WhatsApp; no decide la fuente ni el momento.
- El sistema **no** implementa trust, marcas, escalado ni override: eso es de la APP.

---

## 5. Relación con la APP y sus plugins

| Consumidor                   | Interacción                                                                               |
| ---------------------------- | ----------------------------------------------------------------------------------------- |
| **APP (base)**               | Consulta facturas y saldos; envía operaciones; consume endpoints configurados en su JSON. |
| **Plugin serial de billete** | Envía la operación de efectivo con serial; recibe aviso de duplicado.                     |
| **Plugin lector de tasas**   | Envía la **última tasa** por moneda.                                                      |
| **Plugin C (divisas)**       | Envía las **dos transacciones** de un cambio, **solicita la factura** (Trust) y consulta tasa efectiva, clientes y cuentas sugeridas. |
| **Jefe (manual)**            | Revierte operaciones directamente en el sistema externo cuando corresponde.               |

---

## 6. Fuera de alcance del sistema

- Marcas en el chat y respuestas en WhatsApp.
- Ráfaga, contador de 5 minutos, escalado, override.
- Trust / Zero trust.
- Detección de corrección posterior a un OK (es de la APP; el sistema solo guarda trazas y recibe la operación).

---

## 7. Pendientes del plan técnico del sistema

1. Contratos definitivos de los endpoints (rutas, métodos, payloads, auth, timeouts, retry, códigos de respuesta).
2. Formato del ID interno del sistema y correlación con el ID del bot.
3. Estructura del aviso de duplicado de serial (campos, severidad, si aplica solo a efectivo o a todos los medios).
4. Modelo de datos de facturas, abonos y saldos por titular.
5. Reglas de consolidación a la moneda de visualización (qué tasa se aplica a cada movimiento).
6. Historial y vigencia de tasas por moneda.
7. **Convención de cotización por moneda y fórmula exacta del margen por lado** (compra / venta) de la tasa efectiva (plan v10 §40).
8. **Consolidación de las dos piernas de un cambio** en el estado de cuenta: fórmula que muestre ambos movimientos **sin contar el valor dos veces** (plan v10 §39).
9. **Tratamiento contable de la dirección en que el negocio compra divisas** (qué documento lo respalda además de las dos transacciones) (plan v10 §39).
10. **Catálogo real de bancos y campos por medio** (llega del cliente; el catálogo configurable lo absorbe) (plan v10 §43).

---

## 8. Decisiones de proyecto que afectan al sistema (25-nov-2026)

1. **Mismo equipo:** la APP y el sistema son nuestros. El contrato se trata igual como si fuera externo: versión, compatibilidad y cambios avisados.
2. **Recursos compartidos:** si convive con el bot en el mismo servidor de 4 GB, el sistema compite con el OCR del bot. Debe funcionar en el peor caso, no en el ideal.
3. **Panel del jefe:** es el candidato natural a vivir aquí, porque §4 ya sitúa la reversión manual en el sistema. Se decide en arquitectura.
4. **Serial duplicado:** solo se informa (§4). Un billete puede volver legítimamente al negocio; nunca se bloquea por duplicado.
5. **Configuración:** la gobierna el goduser, la misma persona para APP y sistema.
6. **Métrica de éxito:** el 80 % se mide en la APP (capturas registradas sin intervención); el sistema solo aporta los datos para medirla.

---

## 9. Decisiones de la segunda ronda (25-nov-2026)

Complementan §8; no reabren el plan de la APP (plan v10, Parte 1). Detalle en plan v10 Parte 5.

1. **Panel del jefe (plan v10 §32):** el sistema expone el **panel de reportes** —estado de cuenta, historial de operaciones, duplicados de serial y tasas— y la **reversión manual**; el panel operativo (pendientes, overrides, sobrantes, escalados) vive en la APP.
2. **Reversión sin enlace (plan v10 §33):** la APP registra la decisión del jefe (quién, por qué y referencias); la ejecución es manual en el sistema, sin endpoint de reversión para la APP.
3. **Multi-moneda y todos los medios desde la v1 (plan v10 §31, concreto en §43: COP/USD/VES digital y efectivo, catálogo configurable de medios):** facturas, abonos, operaciones y consolidación multi-moneda y multi-medio. La moneda de visualización sigue siendo **una sola**, elegida por configuración.
4. **Retención (plan v10 §30):** las operaciones y su trazabilidad se conservan **1 año**, son consultables **solo por el goduser** y se borran automáticamente al vencimiento; coherente con la retención de capturas de la APP.
5. **Borrador de contratos v1 en paralelo (plan v10 §34):** los contratos de §2 avanzan como borrador provisional mientras el bot construye con API simulada; el plan técnico del sistema los cierra definitivamente.
6. **Volumen:** `SUP-01` (más de 200 capturas/día, estimación del cliente) se tiene en cuenta al dimensionar persistencia y respaldos, junto con la competencia de recursos del §8.2.
7. **Estado y rigor:** el estado vive en `docs/ESTADO.md`, con pista de fase propia para el sistema (plan v10 §27–§28); nivel de rigor estándar (§29).

---

## 10. Compra/venta de divisas (plugin C) — tercera ronda (26-nov-2026)

Decisiones que afectan al sistema por el alcance nuevo del plugin C (plan v10 Parte 6). **No reabren** las decisiones de §8–§9; si algo parece contradecirlas, manda la Parte 1 del plan de la APP. **Provisionales hasta la fase técnica** (plan v10, preámbulo de la Parte 6).

1. **Clientes:** el sistema guarda por cliente su **WhatsApp**, sus **cuentas por moneda** (destinos que ya ha usado), su **atributo de confianza** (lo fija el jefe, configurable) y su **margen por moneda y lado** (compra / venta). Expone `GET /clientes` y `POST /clientes` (TBD). En **Trust** la APP da de alta al cliente con `POST /clientes` **antes** de registrar una operación si falta; en **Zero trust** lo registra manualmente el jefe (RF-BOT-26).
2. **Tasa efectiva:** tasa más reciente del grupo **± margen del cliente** por moneda y lado; la casa de cambio **compra barato y vende caro**. La convención exacta por lado y la fórmula son **pendiente técnico** (§7.7); el sistema la expone junto a `GET /tasas/{moneda}` (TBD).
3. **Emisión de facturas:** contrato nuevo `POST /facturas` (TBD): en **Trust** el bot la solicita y el sistema la crea; en **Zero trust** el cambio se escala al jefe antes. La facturación **sigue siendo del sistema** (§1). Si llega un **pago sin factura emitida**, la APP escala al jefe: el sistema **no aplica pagos a ciegas**.
4. **Operación de cambio con dos transacciones:** el sistema persiste la operación con **entrada y salida** enlazadas al **mismo ID**; la salida queda registrada como **gasto** o **pago de operación** (configurable) de la operación. La operación **se cierra con ambas piernas registradas**; la factura sigue su ciclo por separado.
5. **Las dos piernas entran a estados de cuenta y reportes:** el ingreso y el egreso son movimientos reales, cada uno en su moneda. La **consolidación a la moneda de visualización** los muestra **sin contar el valor dos veces**; la fórmula es **pendiente técnico** (§7.8). `SUP-02`: si el orden llega invertido, la APP escala al jefe.
6. **Cuentas por cobrar:** reporte de facturas sin pagar de clientes con confianza, visible en el panel de reportes.
7. **Sugerencia de cuentas destino:** `GET /cuentas-sugeridas` (TBD), por moneda, ordenadas por **frecuencia o recencia** de uso; la consume el bot cuando falta la cuenta destino y escala al jefe.
8. **Tratamiento contable de la compra de divisas** (dirección en que el negocio compra): **pendiente técnico** (§7.9).
9. **Límites:** el sistema soporta **límites por operación y por día por moneda** para contener egresos (los define y controla la configuración del goduser; su evaluación es de la APP — RF-BOT-25: al exceder, escala al jefe).
10. **Reportes:** el panel de reportes añade las **operaciones de cambio** con sus dos piernas, el gasto asociado y su **ID de operación**.
