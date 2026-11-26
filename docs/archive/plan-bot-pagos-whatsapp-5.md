## Plan general — cierre consolidado

Con estas respuestas, el plan general queda cerrado. Lo que sigue es solo lo que corresponde a este nivel; los detalles operativos van al plan técnico.

---

## 1. Flujo de la ráfaga (consolidado)

1. **Cada mensaje se evalúa al instante**: ruido, hint, detalle o evidencia.
2. **No se responde al remitente de inmediato.**
3. **Solo se consulta al remitente cuando falta información.** Si la operación ya tiene pagador, monto y medio, se procede.
4. **Si falta información**, se espera **5 minutos** (configurable) para ver si el remitente la completa solo.
5. **Si la completa antes**, se procede sin esperar.
6. **Si tras los 5 minutos sigue faltando**, se pregunta al remitente.
7. **La ráfaga se cierra cuando una operación se registra con OK de la API.**
8. **Todo mensaje nuevo después de ese OK** se trata como ráfaga nueva o mensaje nuevo.
9. **Las operaciones escaladas quedan fuera del contador de 5 minutos.**

---

## 2. Reglas de apertura de ráfaga

| Caso                                                                                           | Comportamiento                                                             |
| ---------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------- |
| **Remitente distinto** (chat de grupo)                                                         | Se trata como **ráfaga nueva** y se pone en cola.                          |
| **Mismo remitente**, misma conversación o grupo, **más de 5 minutos** desde la ráfaga anterior | Se trata como **ráfaga nueva** y se pone en cola.                          |
| **Mismo remitente**, **dentro de los 5 minutos** de la ráfaga anterior                         | Se considera **parte de la ráfaga en curso**.                              |
| **Ráfaga ya cerrada por OK**                                                                   | Cualquier mensaje posterior abre **ráfaga nueva**, sin importar el tiempo. |

**Nota:** el contador de 5 minutos para apertura de ráfaga es **independiente** del contador de 5 minutos para preguntar por información faltante. Son dos relojes distintos con el mismo valor por defecto, ambos configurables.

---

## 3. Marcas en el chat

| Elemento                                             | Qué recibe                                                                                  |
| ---------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| **Ancla**                                            | Marca principal según configuración: reacción ✅, respuesta citando o etiqueta “registrado”. |
| **Mensajes relacionados** (hint, detalle, evidencia) | **Marca menor siempre relacionada con la del ancla.**                                       |
| **Respuesta al ancla**                               | Mensaje con el **ID de la transacción** y, si aplica, el resumen de hallazgos y acciones.   |

**Reglas:**

- La marca principal solo se pone tras el **OK de la API**.
- La marca menor **nunca es independiente**: siempre refleja la del ancla.
- Si una ráfaga tiene dos operaciones, cada ancla y sus relacionados reciben su propia marca.
- Si un mensaje relacionado ya tenía otra marca previa, la marca menor se añade sin borrar la anterior (detalle de implementación en plan técnico).

---

## 4. Estados de confianza

| Nombre                                      | Qué hace                                     | Efectivo             | Multi-factura                        | Sobrante                                                             |
| ------------------------------------------- | -------------------------------------------- | -------------------- | ------------------------------------ | -------------------------------------------------------------------- |
| **La secretaria en la sombra** (Zero trust) | Prepara expediente; no registra sin el jefe. | Escala al jefe.      | Escala con lista y propuesta.        | Escala al jefe.                                                      |
| **La secretaria resolutiva** (Trust)        | Registra si pasan reglas duras.              | Según configuración. | Reparte automáticamente y deja nota. | Configurable; **por defecto igual que Zero trust** (escala al jefe). |

**Reglas comunes:** reglas duras bloquean siempre; el LLM solo propone; el motor valida y ejecuta; nada se marca sin OK de la API.

---

## 5. Reparto multi-factura y sobrante

### 5.1 Reparto (Trust)

1. Identifica al estudiante y ordena sus facturas vigentes (orden configurable).
2. Paga la primera; si el pendiente es menor que el pago, completa y sigue con la siguiente.
3. Repite hasta agotar monto o facturas.
4. **Siempre deja nota** del reparto, en los pagos y en el chat.

### 5.2 Sobrante

| Modo       | Comportamiento                             |
| ---------- | ------------------------------------------ |
| Zero trust | Se escala al jefe.                         |
| Trust      | Configurable; por defecto, escala al jefe. |

- **El jefe decide** qué hacer con el sobrante: crédito a favor, devolución, aplicarlo a otra factura u otra acción.
- En ambos casos queda **nota del sobrante** en los pagos y en el mensaje de WhatsApp.
- El sobrante **no se inventa destino** sin decisión del jefe.

### 5.3 Una captura, dos operaciones

- Una captura **puede respaldar dos operaciones** cuando el caso lo justifica (por ejemplo, un pago que cubre dos facturas con sobrante).
- El motor lo decide según el trust y el reparto; no se asume que una captura = una operación.

---

## 6. Aclaración de pagador

1. Si no se identifica al pagador, **no se registra**.
2. Se pregunta al remitente: “¿A nombre de quién es el pago? (estudiante o representante, preferentemente estudiante)”.
3. La respuesta se asocia a la **operación pendiente**, no crea una nueva.
4. Si hay varios candidatos, se pregunta de nuevo con la lista.
5. Si no responde dentro de la ventana configurada, la operación queda pendiente y se avisa al jefe.
6. **La aclaración solo ocurre antes del OK.** Una operación ya registrada no se reabre por una aclaración del remitente.

---

## 7. Efectivo

| Modo       | Comportamiento                              |
| ---------- | ------------------------------------------- |
| Zero trust | Escala al jefe.                             |
| Trust      | Según configuración (límite, reglas duras). |

El efectivo no exige referencia ni cuenta destino, pero sí pagador y monto. Su detección de duplicados es más débil, así que en Trust conviene un límite configurable.

---

## 8. Confirmación, trazabilidad y corrección posterior

1. **La única confirmación válida es el OK de la API**, según el JSON de configuración.
2. No se espera conciliación bancaria para marcar.
3. **Todo queda registrado en la base de datos propia del motor**, con un **ID relacionado** entre mensajes, operaciones, evidencias, decisiones y pagos.
4. **Cada transacción exitosa responde al mensaje de WhatsApp con el ID de la transacción**, además de la marca en el ancla.
5. **Corrección posterior a un OK:** si el remitente borra la ráfaga ya marcada y envía algo como “perdón, era esta la captura correcta”, **se escala al jefe** con:
   - la referencia de la transacción ya registrada (permanece en la base de datos del bot aunque el mensaje esté borrado en WhatsApp);
   - la referencia de la nueva evidencia o mensaje corregido.
6. **El jefe decide si revierte o no.** La reversión es **manual**: el jefe va al sistema externo y revierte. **La API del bot solo registra operaciones; no realiza reversiones ni correcciones.**
7. El bot no revierte por sí solo una transacción confirmada por la API.

---

## 9. Escalado y override

- **Todo caso escalado es una lista de pendientes del jefe.** Ningún caso queda sin revisar.
- **Solo el jefe puede hacer override** de la ventana de 5 minutos, en **Zero trust y en Trust**.
- El override puede ser “procesar ya” o “esperar más”.
- **El jefe también puede override el cierre de ráfaga**, no solo la ventana.
- Cada override queda registrado con quién lo hizo y por qué.
- **Todo caso escalado queda fuera del contador de 5 minutos.**

**Nota:** el detalle de cómo se presenta y gestiona la lista de pendientes del jefe va al plan técnico.

---

## 10. Ráfagas con resultados mixtos

- Si una ráfaga tiene dos operaciones y **una se registra con OK**, la ráfaga se cierra por esa operación.
- **La otra operación sigue abierta** como operación pendiente: puede resolverse, escalarse o rechazarse por su cuenta.
- La marca y el ID de la operación registrada no se ven afectados por el estado de la otra.
- Si la operación pendiente se resuelve después con OK, genera **su propia marca y su propio ID**, aunque la ráfaga original ya estuviera cerrada.

---

## 11. Resultados esperados (consolidados)

| Situación                                                 | Resultado                                                                                                                |
| --------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| Ráfaga con dos pagos y una captura                        | Dos operaciones; cada una con su ancla, su marca y su ID.                                                                |
| Pago único que cubre dos facturas (Trust)                 | Se reparte, se registra, se nota y se marca una sola vez con el resumen.                                                 |
| Pago que cubre dos facturas y sobra (Trust)               | Se registra, se nota el sobrante y se escala al jefe, que decide qué hacer.                                              |
| Pago que cubre varias facturas (Zero trust)               | Se escala con lista y propuesta; el jefe decide.                                                                         |
| Pagador no identificado                                   | Se espera 5 min; si no hay info, se pregunta; no se registra hasta aclarar.                                              |
| Efectivo (Zero trust)                                     | Se escala al jefe.                                                                                                       |
| Efectivo (Trust)                                          | Según configuración.                                                                                                     |
| API responde OK                                           | Se cierra la ráfaga, se marca el ancla, se marca menor en relacionados, se responde con ID.                              |
| API ambigua o timeout                                     | No se marca; se consulta antes de reintentar.                                                                            |
| Mensaje nuevo después del OK                              | Ráfaga nueva.                                                                                                            |
| Remitente distinto en chat de grupo                       | Ráfaga nueva, en cola.                                                                                                   |
| Mismo remitente, más de 5 min                             | Ráfaga nueva, en cola.                                                                                                   |
| Mismo remitente, dentro de 5 min                          | Parte de la ráfaga en curso.                                                                                             |
| Una operación se registra y otra falla en la misma ráfaga | La registrada se marca; la fallida sigue abierta o se escala.                                                            |
| Remitente borra la ráfaga y envía corrección              | Se escala al jefe con la referencia de la transacción registrada y la corregida. El jefe decide si revierte manualmente. |
| Caso escalado                                             | Queda fuera del contador de 5 minutos; entra en la lista de pendientes del jefe.                                         |
| Jefe hace override                                        | Se registra quién y por qué; se procede según la decisión.                                                               |

---

## 12. Lo que queda para el plan técnico

Estos puntos ya no son decisiones de plan general; se definen en el plan técnico:

1. Formato del ID de transacción y cómo se responde por WhatsApp.
2. Esquema de la base de datos propia y relaciones entre IDs.
3. Comportamiento exacto de la marca menor si el mensaje relacionado ya tenía otra reacción.
4. Presentación y gestión de la lista de pendientes del jefe.
5. Detalle de los dos contadores de 5 minutos (apertura de ráfaga y espera por información faltante).
6. Mecanismo de override del jefe (cómo lo ejerce, cómo se registra).
7. Cómo se detecta una corrección posterior a un OK (borrado + nuevo mensaje) y cómo se vincula con la transacción previa.

---

## 13. Estado del plan general

El plan general queda **cerrado** en sus decisiones de flujo, reglas, trust, marcas, escalado y resultados esperados. Lo que sigue es el **plan técnico**, que no se redacta en esta conversación.