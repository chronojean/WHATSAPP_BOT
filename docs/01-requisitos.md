# 01 · Requisitos 🔒

**Fase 1 · Requisitos** — entregable único de las dos partes (convención en `ESTADO.md`).

- **Fuentes:** `plan-bot-pagos-whatsapp-10.md` (Partes 1–6) y `System-10.md` (§1–§10).
- **Fecha:** 2026-11-26 · **Estado:** borrador para la puerta 1 🔒.
- **Prioridades:** **debe** = obligatorio para la v1 · **debería** = se espera en la v1, admite recorte solo con acuerdo · **podría** = solo si hay margen.
- **Regla de prioridades (fase 1, confirmada el 26-nov-2026):** **núcleo y plugin C = debe** · **reportes = debería** · **plugins A y B = podría**.
- Cada RF indica su **fuente** (§) y su **criterio** (CA de la suite o Dado / Cuando / Entonces propio): **sin huecos de trazabilidad**.

## Bot (APP)

### Requisitos funcionales

| ID | Requisito | Fuente | Prioridad | Criterio de aceptación |
|---|---|---|---|---|
| RF-BOT-01 | Evaluación instantánea de cada mensaje: clasifica ruido, hint, detalle o evidencia al llegar | §1 | debe | CA-01, CA-10 |
| RF-BOT-02 | Apertura y cierre de ráfaga: contador de 5 minutos y cierre tras el OK | §2, §8 | debe | CA-08, CA-10, CA-11, CA-12, CA-13 |
| RF-BOT-03 | Espera configurable ante información faltante y pregunta al remitente | §1.4–1.6 | debe | CA-05 |
| RF-BOT-04 | Marcas: ancla, marca menor en relacionados y respuesta con ID **solo tras OK** | §3 | debe | CA-08, CA-09 |
| RF-BOT-05 | Estados de confianza Zero trust / Trust según configuración | §4 | debe | CA-04, CA-06, CA-07 |
| RF-BOT-06 | Reparto multi-factura con nota; una captura puede respaldar dos operaciones | §5 | debe | CA-02, CA-04 |
| RF-BOT-07 | Sobrante sin destino inventado: escala y el jefe decide | §5.2 | debe | CA-03 |
| RF-BOT-08 | Aclaración de pagador antes del OK; la respuesta se asocia a la operación pendiente | §6 | debe | CA-05 |
| RF-BOT-09 | Efectivo: escala en Zero trust, según configuración (límite) en Trust | §7 | debe | CA-06, CA-07 |
| RF-BOT-10 | Trazabilidad propia con ID relacionado entre mensajes, operaciones, evidencias, decisiones y pagos | §8 | debe | CA-08 |
| RF-BOT-11 | Corrección posterior al OK escala con ambas referencias; el bot **no** revierte | §8.5–8.6 | debe | CA-15 |
| RF-BOT-12 | Escalado, cola de pendientes y override registrado (quién y por qué) | §9 | debe | CA-16, CA-17 |
| RF-BOT-13 | Ráfagas con resultados mixtos: lo registrado se marca, lo fallido sigue abierto o escala | §10 | debe | CA-14 |
| RF-BOT-14 | Panel operativo del jefe: cola de pendientes, overrides, sobrantes, escalados y aclaraciones, con contexto de los endpoints del sistema | §32 | debe | Dado un caso escalado, cuando el jefe abre el panel, entonces ve la cola con contexto y su decisión queda registrada |
| RF-BOT-15 | Modo estricto / flexible **por campo** | §14 | debe | CA-19 |
| RF-BOT-16 | Registro de flujo de caja en efectivo enviado al sistema | §15 | debe | Dado un pago en efectivo aceptado, cuando se registra, entonces se envía al sistema con sus campos para el flujo de caja |
| RF-BOT-17 | **Catálogo configurable de medios**: medios personalizados con sus campos por medio (cédula y teléfono opcionales) | §43 | debe | CA-18 |
| RF-BOT-18 | Extracción por método con origen por defecto (transacción ← captura, cuenta destino ← mensaje, teléfono ← contacto de WhatsApp); faltantes: estricto rechaza / flexible pregunta | §41, §43 | debe | CA-19, CA-20 |
| RF-BOT-19 | Plugins A (serial de billete) y B (lector de tasas del grupo) | Parte 3 | podría | Dado el plugin instalado, cuando llega su disparador (efectivo con serial / tasa publicada), entonces extrae y envía al sistema sin decidir reglas de duplicado |
| RF-BOT-20 | **Plugin C:** operación de cambio con **dos piernas y dos partes**, iniciada por el cliente o por el negocio | §38 | debe | CA-26 (inicio por el negocio); el inicio por el cliente se cubre en CA-21–CA-25 |
| RF-BOT-21 | **Plugin C:** monto y **cuenta destino** extraídos del mensaje de compra; Nequi como cuenta separada del contacto | §41 | debe | CA-21 |
| RF-BOT-22 | **Plugin C:** timeout configurable sin cuenta destino → escala al jefe con **lista de cuentas sugeridas** (frecuencia/recencia) | §41 | debe | CA-22 |
| RF-BOT-23 | **Plugin C:** cancelación de la compra antes del registro → ráfaga anulada **sin operación** | §41 | debe | CA-23 |
| RF-BOT-24 | **Plugin C:** en Trust el bot **solicita la factura** y cierra el flujo; en Zero trust escala al jefe | §42 | debe | CA-24, CA-25 |
| RF-BOT-25 | **Plugin C:** **límites de egreso** por operación y por día por moneda; al exceder, no procede y escala al jefe | §44, System §10.9 | debe | CA-28 |
| RF-BOT-26 | **Plugin C:** cliente sin registrar: en Trust el bot **pide los datos faltantes y da de alta al cliente por endpoint antes de registrar**; en Zero trust escala al jefe (autoriza el alta o la registra manualmente) | §42, System §10.1 | debe | CA-27 |

### Requisitos de IA (OCR / LLM)

| ID | Requisito | Cómo se verifica |
|---|---|---|
| RIA-01 | Calidad mínima por tipo de tarea (clasificación, extracción de campos, serial) con conjunto de casos de evaluación | Set de capturas de prueba por medio que debe pasar antes de activar Trust; se mantiene en `07-verificacion.md` |
| RIA-02 | El modelo no inventa cuando no sabe: solo propone; las reglas duras bloquean; el campo faltante se rechaza o se pregunta | CA-19; revisión de que ninguna respuesta del LLM salta una regla dura |
| RIA-03 | Costo y latencia controlados: modelos gratuitos y locales en un servidor de 4 GB; captura en ≤60 s p95 | RNF-02 y RNF-07 medidos en la fase 7; costo por 1.000 peticiones = 0 en infraestructura propia |
| RIA-04 | Entradas del usuario (mensaje o captura) no pueden alterar reglas del sistema ni la configuración (inyección de prompt) | Casos de prompt malicioso en la suite; la configuración solo la edita el goduser |

## System

### Requisitos funcionales

| ID | Requisito | Fuente | Prioridad | Criterio de aceptación |
|---|---|---|---|---|
| RF-SYS-01 | Registro de operaciones con método de pago y campos del medio | System §1–§2 | debe | Dado un registro enviado por la APP, cuando el sistema lo recibe, entonces lo persiste con ID interno y correlación con el ID del bot y responde OK o aviso |
| RF-SYS-02 | Efectivo con **serial**: almacena siempre e **informa duplicados sin bloquear** | System §1, §4, §8.4 | debe | Dado efectivo con serial repetido, cuando se recibe, entonces se persiste y se devuelve el aviso; nunca se bloquea por duplicado |
| RF-SYS-03 | Facturas y abonos expuestos para el reparto de la APP | System §1–§2 | debe | Dado un titular con facturas vigentes y abonos, cuando la APP consulta, entonces recibe cada factura con su saldo |
| RF-SYS-04 | Saldo del titular multi-factura con abonos parciales | System §1 | debe | Dado un titular, cuando se consulta su saldo, entonces devuelve total y saldo por factura |
| RF-SYS-05 | Tasas por moneda: guarda la **última** recibida (compra/venta) y la expone por consulta | System §2–§3 | debe | Dado el plugin B que envía una tasa, cuando llega, entonces queda como vigente en su historial y disponible por `GET /tasas/{moneda}` |
| RF-SYS-06 | Estado de cuenta consolidado en **una moneda** de visualización con las tasas vigentes | System §1, §3 | debe | Dado movimientos en varias monedas, cuando se pide el estado de cuenta, entonces se consolida en la moneda configurada |
| RF-SYS-07 | **Multi-moneda (COP, USD, VES) y multi-medio** (digital y efectivo) en operaciones, facturas y abonos | System §9.3, plan §43 | debe | Dado un movimiento en cualquier moneda o medio habilitado, cuando se registra, entonces se persiste con su moneda y medio y entra a la consolidación |
| RF-SYS-08 | Panel de **reportes**: estado de cuenta, historial, duplicados de serial, tasas, cambios de divisas y cuentas por cobrar | System §9.1, §10.6, §10.10 | debería | Dado el jefe en el panel, cuando lo abre, entonces ve esos reportes con el ID de operación de cada cambio |
| RF-SYS-09 | **Reversión manual** por el jefe, registrada; la API del bot nunca revierte | System §4, §8.6, §9.2 | debe | Dado el jefe que revierte en el sistema, cuando lo ejecuta, entonces queda registrada la reversión; no existe endpoint de reversión para la APP |
| RF-SYS-10 | **Clientes**: WhatsApp, cuentas por moneda, atributo de confianza (lo fija el jefe) y **margen por moneda y lado**; alta desde la APP en Trust o manual por el jefe | System §10.1 | debe | CA-27; Dado un cliente con margen configurado, cuando se consulta su tasa, entonces su margen se aplica por moneda y lado |
| RF-SYS-11 | **Emisión de facturas** por contrato (`POST /facturas`, TBD) a solicitud de la APP en Trust | System §10.3 | debe | CA-24 (con RF-BOT-24) |
| RF-SYS-12 | **Operación de cambio con dos transacciones** enlazadas al mismo ID; se cierra con ambas piernas registradas; la salida queda como gasto o pago de operación | System §10.4–§10.5 | debe | CA-24; Dado un cambio, cuando se registran sus dos piernas, entonces la operación se cierra y ambas aparecen en estados de cuenta y reportes sin contar el valor dos veces |
| RF-SYS-13 | **Gastos** por operación y **cuentas por cobrar** visibles en reportes | System §10.6, §10.10 | debe | Dado un gasto o una factura sin pagar de un cliente con confianza, cuando se consulta el reporte, entonces aparecen con su ID de operación |
| RF-SYS-14 | **Sugerencia de cuentas destino** por moneda, ordenadas por frecuencia o recencia de uso | System §10.7 | debe | CA-22 (con RF-BOT-22) |
| RF-SYS-15 | **Tasa efectiva** por cliente (tasa del grupo ± margen) expuesta junto a la consulta de tasas | System §10.2 | debe | Dado un cliente con margen, cuando se consulta la tasa de una moneda y lado, entonces devuelve la tasa del grupo ± margen (fórmula exacta: pendiente de fase 3) |

## Común

### Requisitos no funcionales

| ID | Categoría | Requisito medible | Prioridad |
|---|---|---|---|
| RNF-01 | volumen | Más de 200 capturas/día (`SUP-01`, estimación del cliente) con pico de 5 capturas/min y margen de crecimiento; se verifica con prueba de carga en la fase 7 | debe |
| RNF-02 | rendimiento | Captura evaluada y registrada en **≤60 s (p95)** de extremo a extremo (mensaje → OK de la API → marca) | debe |
| RNF-03 | disponibilidad | **98 % mensual** del servicio (bot y sistema), sin contar caídas del proveedor no oficial de WhatsApp | debería |
| RNF-04 | privacidad y retención | Trazabilidad completa (captura, mensaje, extracción, decisión e IDs) retenida **1 año**, consultable **solo por el goduser**, borrado automático al vencimiento | debe |
| RNF-05 | seguridad | Secretos fuera del código, sesión de WhatsApp protegida y revisión **OWASP Top 10:2025** en la fase 2 | debe |
| RNF-06 | accesibilidad | Panel del jefe **WCAG 2.2 AA** | debería |
| RNF-07 | costo | Servidor de **4 GB sin GPU** con modelos gratuitos y locales | debe |
| RNF-08 | verificación | WhatsApp y API simulados + **suite automatizada de 28 casos** (17 filas de §11 + CA-18–CA-28) que corre en cada cambio | debe |
| RNF-09 | idioma | Interfaz, mensajes y respuestas del bot en **español** | debe |
| RNF-10 | compatibilidad | Contratos de endpoints **versionados** (borrador v1 → definitivo) con cambios avisados (ADR-004) | debe |

### Criterios de aceptación (suite)

CA-01–CA-17 = las 17 filas de §11 del plan; CA-18–CA-20 = catálogo y campos; CA-21–CA-28 = plugin C (núcleo, Zero trust, inicio por el negocio, alta de cliente y límites). Todos en Dado / Cuando / Entonces y automatizados antes de cerrar cada incremento (ADR-005, §45).

| ID | Dado | Cuando | Entonces |
|---|---|---|---|
| CA-01 | Una ráfaga con dos pagos y una captura | se evalúan | quedan dos operaciones; cada una con su ancla, su marca y su ID |
| CA-02 | Un pago que cubre dos facturas del mismo titular (Trust) | se registra | se reparte, se registra, se deja nota y se marca una sola vez con el resumen |
| CA-03 | Un pago que cubre dos facturas y sobra monto (Trust) | se registra | se registra, se nota el sobrante y se escala al jefe; sin destino inventado hasta que decida |
| CA-04 | Un pago que cubre varias facturas (Zero trust) | llega | se escala con lista y propuesta; solo procede cuando el jefe decide |
| CA-05 | Un pago sin pagador identificado | pasan 5 min sin información | el bot pregunta; no se registra hasta aclarar y la respuesta se asocia a la operación pendiente |
| CA-06 | Efectivo en Zero trust | llega | se escala al jefe |
| CA-07 | Efectivo en Trust | llega | procede según configuración (límite y reglas duras) |
| CA-08 | Un registro con respuesta **OK** de la API | llega el OK | se cierra la ráfaga, se marca el ancla, se marca menor en relacionados y se responde con el ID |
| CA-09 | Un registro con API ambigua o timeout | ocurre | **no se marca nada** y se consulta antes de reintentar |
| CA-10 | Una ráfaga ya cerrada con OK | llega un mensaje nuevo del mismo remitente | abre ráfaga nueva |
| CA-11 | Una ráfaga en curso en chat de grupo | escribe un remitente distinto | ráfaga nueva, en cola |
| CA-12 | El mismo remitente con más de 5 min desde su última ráfaga | vuelve a escribir | ráfaga nueva, en cola |
| CA-13 | El mismo remitente dentro de los 5 min | vuelve a escribir | su mensaje es parte de la ráfaga en curso |
| CA-14 | Una ráfaga donde una operación se registra y otra falla | termina | la registrada se marca; la fallida sigue abierta o se escala |
| CA-15 | El remitente borra la ráfaga marcada y envía la captura correcta | llega la corrección | se escala al jefe con la referencia registrada y la corregida; el jefe decide la reversión **manual** (el bot no revierte) |
| CA-16 | Un caso escalado | se registra | queda fuera del contador de 5 minutos y entra en la lista de pendientes del jefe |
| CA-17 | El jefe ejerce un override | lo ejerce | queda registrado quién y por qué; se procede según la decisión |
| CA-18 | El goduser agrega un medio con sus campos en el catálogo | llega una captura de ese medio | se procesa con esos campos **sin tocar código** |
| CA-19 | Un campo obligatorio faltante o ambiguo | está en modo **estricto** → se rechaza; en **flexible** → se solicita por chat | según el modo configurado por campo |
| CA-20 | Un medio con cédula y teléfono opcionales | llega una captura sin ellos | se registra igual (no bloquean); el teléfono, si falta, sale del contacto de WhatsApp |
| CA-21 | Un cliente pide un cambio y dice "envíenlo a mi nequi X" (distinto de su WhatsApp) | se arma la pierna de salida | se usa la **cuenta del mensaje**; el contacto de WhatsApp se guarda aparte (Nequi = cuenta y contacto separados) |
| CA-22 | Un cambio sin cuenta destino | se pregunta y vence el **timeout configurable** | se escala al jefe con la **lista de cuentas sugeridas** por moneda (frecuencia/recencia) |
| CA-23 | Un cliente anula la compra antes del registro | cancela | la ráfaga se anula **sin operación** y sin marca |
| CA-24 | Un cambio en Trust | el bot solicita la factura y el sistema la crea → envía el detalle al cliente; después llega la captura del pago | la factura queda emitida y el pago se aplica a sus facturas pendientes por §5.1 |
| CA-25 | Un cambio en **Zero trust** | se inicia | se escala al jefe con el resumen (cliente, montos, tasa efectiva); solo procede tras su aprobación |
| CA-26 | **El negocio** pide comprar divisas | inicia el cambio | se arma la operación con las dos partes identificadas y se aplican las mismas reglas de evidencia, límites y facturación |
| CA-27 | Un cliente que **no está en el sistema** pide un cambio | en **Trust**, el bot pide los datos faltantes por chat y da de alta al cliente por endpoint **antes** de registrar; en **Zero trust**, escala al jefe para que autorice el alta o la registre manualmente | nunca se registra la operación con el cliente sin dar de alta |
| CA-28 | Un cambio que **excede el límite** por operación o por día configurado | se evalúa | no procede y se escala al jefe |

### Restricciones (heredadas de `00-idea.md`)

- La única confirmación válida es el **OK del sistema**; nada se marca sin OK (§8.1).
- El LLM solo **propone**; las reglas duras bloquean siempre; el motor valida y ejecuta (§4).
- WhatsApp con **cuenta personal y librería no oficial**: el bloqueo del número es riesgo de proyecto aceptado (§20).
- Servidor de **4 GB sin GPU**, modelos gratuitos y locales (§25).
- **Retención:** trazabilidad completa 1 año, solo goduser, borrado automático (§30).
- **Configuración** (endpoints, umbrales, límites, contador, catálogo de medios, márgenes): la edita el **goduser**, la misma persona para APP y sistema (§23).
- **Frontera:** facturación, saldos y tasas no viven en la APP; el plugin de divisas solo **solicita** la factura por contrato (§16, §42).

### Supuestos

- **`SUP-01`:** más de 200 capturas/día es una estimación del cliente; la base de los RNF de volumen. — se revisará en: fase 2 (riesgos).
- **`SUP-02`:** en un cambio se espera primero la **entrada** del cliente y después la **salida** del negocio; si llega invertido o simultáneo, **se escala al jefe**. — se revisará en: fase 3 (plan técnico).

### Preguntas abiertas

- [ ] **Ninguna bloqueante** para esta puerta.
- [ ] No bloqueantes → fase 3: convención de cotización y fórmula exacta del margen por lado; fórmula de consolidación de las dos piernas sin doble valor; tratamiento contable de la dirección en que el negocio **compra** divisas; catálogo real de bancos y campos por medio; **software de WhatsApp para leer mensajes salientes** (evidencia de la pierna de salida, §44).

### Trazabilidad

- Todo RF apunta a su **fuente** (§ del plan o de `System-10.md`) y a ≥1 **criterio** (CA o Dado / Cuando / Entonces propio): **sin huecos**.
- CA-01–CA-17 trazan a las 17 filas de §11; CA-18–CA-20 a RF-BOT-15/17/18; CA-21–CA-26 a RF-BOT-20–24; CA-27 a RF-BOT-26 y RF-SYS-10; CA-28 a RF-BOT-25; CA-22 y CA-24 trazan además a RF-SYS-14 y RF-SYS-11/12.
- RNF y RIA se verifican en la fase 7 con las pruebas indicadas en su fila.

### Puerta 1 (aprobación humana)

- [ ] Todo requisito es verificable y priorizado
- [ ] Sin preguntas bloqueantes abiertas
- [ ] Hay RNF (no solo RF), incluidos seguridad, privacidad y accesibilidad
- [ ] Si hay IA, existen RIA con forma de verificarlos (no "que responda bien")
- [x] Prioridad del plugin C = **debe** (decidida el 26-nov-2026), reflejada en RF-BOT-20–26 y RF-SYS-10–15
- [ ] Aprobado por: ______________ / fecha: __________
