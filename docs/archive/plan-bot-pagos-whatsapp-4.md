# Secretaria digital de pagos por WhatsApp

**Plan maestro v4 · 25 de noviembre de 2026**
Reemplaza a `plan-bot-pagos-whatsapp-3.md`. Reorganiza el plan alrededor de una idea: el bot no es un cobrador automático, es una **secretaria digital** que prepara la información y el jefe decide cuánto confía en ella.

> **Convención.** `[Requisito]` = lo definió el usuario. `[Propuesta]` = sugerencia a validar. `[Pendiente]` = decisión abierta.

---

## 1. La idea central

La secretaria recibe comprobantes por WhatsApp, los lee, los valida y le presenta al jefe un resumen claro. A partir de ahí hay tres modos de trabajo, que el jefe elige según su confianza:

| Nivel | Nombre | La secretaria… | El jefe… |
|---|---|---|---|
| 1 | **Informar** | Lee, valida y resume | Registra el pago él mismo |
| 2 | **Delegar si es seguro** | Registra solo si el caso cumple las reglas de seguridad; si no, escala | Resuelve las excepciones |
| 3 | **Delegar todo** | Registra todo lo que pasa las validaciones duras | Audita después |

**Principios** `[Propuesta]`

1. **La autonomía es una política, no un interruptor.** Cambiar de nivel no exige tocar código.
2. **Delegar no es saltarse la validación.** Incluso en el nivel 3, las reglas duras siguen bloqueando.
3. **El LLM nunca registra.** Interpreta texto; el código determinista valida y ejecuta.
4. **Todo queda registrado:** qué vio la secretaria, qué regla aplicó y quién decidió (jefe o bot).
5. **Plantilla reutilizable** `[Requisito]`: cada instalación se adapta por configuración, sin modificar el núcleo.

---

## 2. Requisitos y restricciones

**Requisitos** `[Requisito]`

- Bot de WhatsApp que recibe comprobantes, los interpreta, valida y registra el pago en un sistema externo.
- Plantilla reutilizable, no una integración rígida para un solo cliente.
- Endpoint configurable de **consulta de facturas** (existencia y pagos previos).
- Endpoint configurable de **registro de pagos**, con ejemplo JSON y estructura adaptable al contrato de cada API.
- Prevención de pagos duplicados.
- Elegir el modelo de interpretación por separado del mecanismo de clasificación.
- Priorizar modelos gratuitos y locales.
- Comparar las alternativas locales con OCR y Classify de RunOnWeb.ai.

**Restricciones** `[Requisito]`: servidor con 4 GB de RAM, solo CPU, sin GPU.

---

## 3. Política de confianza

### 3.1 Reglas duras (bloquean en cualquier nivel)

| Regla | Si falla |
|---|---|
| La factura existe en el sistema externo | No registrar; informar |
| La transacción figura como exitosa | Rechazar |
| El monto es numérico y positivo | Pedir otra imagen |
| No es un duplicado (mensaje, operación o sistema externo) | Detener |
| La cuenta destino pertenece al negocio | Escalar al jefe |
| La factura no está ya pagada | Informar |

### 3.2 Reglas blandas (deciden si la secretaria puede actuar sola en el nivel 2)

| Regla | Qué comprueba |
|---|---|
| Doble extracción concordante | Reglas por banco y LLM coinciden en monto y referencia |
| Referencia presente | El comprobante trae número de operación |
| Remitente reconocido | El teléfono corresponde al cliente de la factura |
| Monto = saldo | Pago completo, sin parcialidad ambigua |
| Dentro del límite | Monto por debajo del tope configurado |
| Calidad de lectura | Sin campos críticos dudosos |

Si todas las blandas pasan, registra; si falla alguna, **escala al jefe**.

### 3.3 Política configurable `[Propuesta]`

```json
{
  "trust_policy": {
    "default_level": 1,
    "levels": {
      "1": { "mode": "inform_only" },
      "2": {
        "mode": "delegate_if_safe",
        "max_amount": 200000,
        "require": ["dual_extraction_match", "reference_present", "known_sender", "amount_equals_balance"]
      },
      "3": { "mode": "delegate_all" }
    },
    "overrides": [
      { "customer_id": "C-0042", "level": 2, "max_amount": 500000 }
    ]
  }
}
```

Los niveles pueden variar **por cliente, por monto o por tipo de comprobante**, no solo de forma global.

### 3.4 Confianza progresiva `[Propuesta]`

El bot **sugiere** subir de nivel cuando el jefe aprueba sin cambios N casos seguidos de un mismo tipo. Nunca sube de nivel por sí solo. Así el nivel 2 se calibra con datos reales y no con reglas adivinadas.

### 3.5 Auditoría de decisiones

Cada operación guarda `decided_by` (`boss` | `bot`), la regla o nivel aplicado y la fecha. Sin esto no se puede auditar el nivel 3 ni justificar un ascenso de nivel.

---

## 4. Arquitectura

| # | Componente | Responsabilidad |
|---|---|---|
| 1 | Gateway de WhatsApp | Webhooks, identidad del remitente, descarga de archivos |
| 2 | Gestor de conversaciones | Contexto y operaciones pendientes |
| 3 | Clasificador | Intención del mensaje (reglas o modelo ligero) |
| 4 | OCR | Texto de imágenes y PDF |
| 5 | Extractor | Reglas por banco; LLM pequeño como respaldo |
| 6 | Motor de validación | Reglas duras y blandas |
| 7 | Motor de política | Aplica la política de confianza |
| 8 | Adaptador de facturación | Consulta y registro en la API externa |
| 9 | Canal del jefe | Resúmenes y botones de aprobación |
| 10 | Persistencia y trazabilidad | Mensajes, archivos, decisiones, errores |

```text
WhatsApp ─► Gateway ─► Clasificación
                         ├─ no relacionado ─► responder / derivar
                         ▼
                   OCR ─► Extracción (reglas + LLM)
                         ▼
          Validación (duras y blandas) + duplicados
                         ▼
              Consulta de factura (API configurable)
                         ▼
                    Motor de política
              ┌──────────┼───────────┐
              ▼          ▼           ▼
        Resumen al   Registra     Escala al
        jefe (N1)    (N2/N3 ok)   jefe (N2 falla)
                         ▼
          Registro (API configurable) ─► Trazabilidad ─► Respuesta
```

**Decisión central:** OCR, LLM y WhatsApp son componentes reemplazables. El núcleo es el motor de validación, política, duplicados y registro mediante adaptadores.

---

## 5. Flujo operativo

### A. Recepción
1. Llega el webhook; se identifica el número y el tipo de contenido.
2. Se descarga el archivo y se crea un registro con identificador único.
3. El identificador del mensaje de WhatsApp es clave única para ignorar webhooks repetidos.

### B. Clasificación

| Categoría | Acción |
|---|---|
| `payment_receipt` | Procesar comprobante |
| `invoice_query` | Consultar factura |
| `payment_status` | Consultar estado |
| `clarification` | Continuar operación pendiente |
| `other` | Respuesta general o derivación |

El clasificador solo dirige el flujo. No se ejecuta OCR sobre mensajes que no corresponden.

### C. OCR y extracción
- Se conserva el texto OCR original para auditoría y reprocesamiento.
- Campos buscados: banco, fecha y hora, monto y moneda, referencia, cuentas de origen y destino, remitente, estado, identificador de operación.
- Los campos desconocidos son `null`; el modelo no inventa datos.
- La salida se valida contra un esquema JSON.

### D. Validación y política
1. Reglas duras. Si alguna falla, se detiene.
2. Consulta de la factura (existencia, saldo, estado, pagos previos).
3. Reglas blandas.
4. El motor de política decide: informar, registrar o escalar.

### E. Registro
1. Preparar el payload con el mapeo configurado y una clave de idempotencia.
2. Enviar, interpretar la respuesta y guardar la evidencia.
3. Notificar al jefe y al remitente.

---

## 6. Extracción: por qué las reglas van primero `[Propuesta]`

Los comprobantes de un mismo banco tienen un formato casi fijo. Por eso:

1. **Plantillas por banco (regex o posiciones)** como camino principal: rápidas, sin RAM extra y verificables.
2. **LLM pequeño** solo cuando no hay plantilla o la plantilla falla.
3. **Doble extracción:** si plantilla y LLM coinciden en monto y referencia, el caso gana la regla blanda `dual_extraction_match`. Si discrepan, se escala.

**Moneda y formato numérico.** `$100.000` usa el punto como separador de miles y varias monedas comparten símbolo. La moneda y el formato se definen **por configuración de la instalación**, no los infiere el modelo.

---

## 7. Duplicados e idempotencia

| Capa | Mecanismo |
|---|---|
| Mensaje | ID del mensaje de WhatsApp como clave única |
| Operación | `SHA256(banco + referencia + monto + fecha + cuenta_destino)` |
| Aproximada | Mismo monto, fecha y cuenta con referencia casi igual (distancia de edición baja) → escalar, porque un error de OCR cambia el hash |
| Archivo | Hash del archivo como señal adicional, no única |
| Sistema externo | Consultar pagos por referencia, no solo el estado de la factura |
| Registro | Clave de idempotencia estable; en timeout, **consultar antes de reenviar** |

**Dependencia crítica:** la API externa debe permitir consultar pagos por referencia. Si no lo permite, hay que decidirlo antes de la Etapa 4.

---

## 8. Integración configurable

Dos APIs pueden exigir estructuras distintas, así que no basta con cambiar URLs. El sistema mantiene un **modelo interno** y lo transforma con adaptadores.

```json
{
  "integration": {
    "name": "Sistema de facturación A",
    "base_url": "https://api.example.com",
    "authentication": { "type": "bearer", "token_env": "INVOICE_API_TOKEN" },
    "currency": "COP",
    "number_format": { "thousands": ".", "decimal": "," },
    "invoice_lookup": {
      "method": "GET",
      "path": "/invoices/{invoice_number}",
      "response_mapping": {
        "exists": "$.success", "id": "$.invoice.id",
        "total": "$.invoice.total", "paid": "$.invoice.paid",
        "balance": "$.invoice.balance", "status": "$.invoice.status"
      }
    },
    "payment_lookup": {
      "method": "GET",
      "path": "/payments?reference={reference}",
      "response_mapping": { "exists": "$.data[0].id" }
    },
    "payment_registration": {
      "method": "POST",
      "path": "/payments",
      "idempotency": { "header": "Idempotency-Key", "source": "payment_hash" },
      "payload_mapping": {
        "invoice_id": "invoice.id",
        "amount": "payment.amount",
        "reference": "payment.reference",
        "payment_date": { "from": "payment.date", "format": "YYYY-MM-DD" },
        "payment_method": { "const": "transfer" }
      },
      "timeout_seconds": 15,
      "max_retries": 2
    }
  }
}
```

**Reglas:** mapeos configurables, transformaciones limitadas (constantes, formato de fecha, escala de montos) y **nunca código arbitrario** en la configuración. Los secretos van en variables de entorno o un almacén seguro.

---

## 9. Interacción con el jefe

El jefe también usa WhatsApp, y la aprobación se hace con botones de respuesta.

```text
Nuevo pago · Factura 00125
Juan Pérez · $100.000 · Ref 987654321
✔ Factura existe   ✔ Sin duplicado   ✔ Cuenta destino válida
✔ Monto = saldo    ⚠ Remitente no reconocido
[ Foto del comprobante ]

[ Registrar ]  [ Rechazar ]  [ Pedir otra imagen ]
```

- El resumen muestra los campos críticos, qué reglas pasaron o fallaron y la imagen original, para decidir en segundos.
- En el nivel 1 este mensaje es el flujo normal; en el nivel 2 es la excepción.
- El estado `PENDING_REVIEW` es el estado natural del flujo, no un caso raro.

---

## 10. Datos y trazabilidad

### Entidades `[Propuesta]`

`configurations`, `integrations`, **`trust_policies`**, `contacts`, `customers`, `conversations`, `messages`, `receipts`, `ocr_results`, `extracted_payments`, `payment_attempts`, **`decisions`**, `processed_payments`, `processing_logs`.

### Estados

`RECEIVED → CLASSIFYING → OCR_PROCESSING → EXTRACTING → VALIDATING → INVOICE_CHECK → POLICY_EVALUATION → (AWAITING_BOSS) → REGISTERING → COMPLETED`

Alternativos: `NEEDS_CLARIFICATION`, `REJECTED`, `DUPLICATE`, `FAILED`.

Las transiciones están controladas y una operación reanudada no repite pasos ya completados.

### Eventos a registrar
Usuario, ID de mensaje y comprobante, motor OCR y modelo usados, texto extraído, datos interpretados, validaciones, regla de política aplicada, `decided_by`, respuesta de consulta, payload enviado, respuesta de registro, resultado y errores.

### Reintentos

| Error | Comportamiento |
|---|---|
| OCR falla | Reprocesar o pedir otra imagen |
| Modelo no responde | Reintento limitado, luego escalar |
| API externa caída | Mantener pendiente y reintentar |
| Factura inexistente | No reintentar |
| Duplicado confirmado | Detener |
| Timeout al registrar | Consultar antes de reenviar |
| Datos insuficientes | Pedir aclaración |

La cola de trabajos es persistente, empezando como una tabla en la misma base de datos.

---

## 11. Seguridad y privacidad

- **Remitente autorizado:** cruzar `sender_phone` con el cliente de la factura; si no coincide, escalar.
- **Autenticidad del comprobante:** una imagen es fácil de falsificar. Registrar como “pendiente de conciliación” y conciliar con el extracto o con un webhook bancario cuando exista.
- **Webhooks:** validar firma, HTTPS obligatorio, timeouts y reintentos limitados.
- **Archivos:** validar MIME y extensión, limitar tamaño, nombres internos aleatorios, nunca ejecutarlos.
- **Credenciales:** en variables de entorno; sin tokens en los logs.
- **Datos personales:** los comprobantes los contienen; definir **retención y eliminación**. La opción híbrida con RunOnWeb envía imágenes a un tercero y exige revisar sus condiciones de privacidad.
- **Control financiero:** el LLM no tiene autorización de registro bajo ningún nivel.

---

## 12. Stack y hardware `[Propuesta]`

| Componente | Opción | Nota |
|---|---|---|
| Backend / API | Python + FastAPI | |
| WhatsApp | WhatsApp Business Cloud API | Proveedor `[Pendiente]` |
| OCR | Tesseract; evaluar también **RapidOCR (ONNX)** | Las capturas de apps bancarias suelen leerse mejor con modelos tipo PaddleOCR |
| Extracción | Plantillas por banco + LLM de respaldo | Ver sección 6 |
| LLM | Qwen2.5 1.5B Instruct (Q4, GGUF) vía `llama.cpp` | Alternativas: SmolLM2 1.7B, Qwen2.5 0.5B |
| Clasificación | Reglas o scikit-learn | Independiente del LLM |
| Base de datos | SQLite con WAL | PostgreSQL si crece la carga |
| Cola | Tabla de tareas con worker único | |
| HTTP | httpx | |
| Despliegue | Docker opcional | |

**Memoria:** no asignar los 4 GB al modelo. Reservar para sistema operativo, backend, OCR, base de datos y el runtime. Medir el consumo con el sistema completo en marcha, no con el modelo aislado.

---

## 13. Local frente a RunOnWeb.ai

Comparar por tarea (OCR local vs OCR de RunOnWeb, clasificación local vs Classify de RunOnWeb) con la **misma muestra** de comprobantes reales.

| Arquitectura | Composición |
|---|---|
| **A. Local** | Tesseract o RapidOCR + extracción local + LLM local |
| **B. Híbrida** | OCR de RunOnWeb + extracción, validación y política locales |
| **C. Externa** | OCR y Classify de RunOnWeb, sin LLM local |

**Métricas:** exactitud de monto, referencia y fecha; detección de transacciones exitosas; porcentaje de campos faltantes; tiempo medio; RAM máxima; costo por comprobante; falsos positivos; desempeño con imágenes de baja calidad.

**Monto y referencia son críticos:** un error ahí produce un registro financiero incorrecto. No asumir tarifas, límites ni resultados de RunOnWeb sin verificarlos.

---

## 14. Etapas de desarrollo

Primero el esqueleto financiero; la IA se incorpora y compara después.

| Etapa | Contenido | Resultado |
|---|---|---|
| 1 | Webhooks, configuración JSON, adaptadores, esquema de base de datos | Recibe mensajes y habla con una API de prueba |
| 2 | Descarga de archivos, OCR intercambiable, cola persistente | Extrae el texto de comprobantes |
| 3 | Validación dura, duplicados, consulta de factura | Determina si un pago puede registrarse |
| 4 | **Canal del jefe y nivel 1** (resumen + botones) | Usable de punta a punta, sin riesgo de registro automático |
| 5 | Registro con idempotencia y recuperación de timeouts | Registra al aprobar el jefe |
| 6 | Extracción con plantillas + LLM, doble extracción | Reglas blandas funcionando |
| 7 | **Motor de política (nivel 2 y 3)**, políticas por cliente, auditoría | Delegación configurable |
| 8 | Pruebas con comprobantes reales, concurrencia, memoria, comparación local vs RunOnWeb | Plantilla validada |

Lanzar con el nivel 1 desde la Etapa 4 permite ganar confianza con datos reales antes de habilitar cualquier autonomía.

---

## 15. Criterios de aceptación

| Prueba | Resultado esperado |
|---|---|
| Comprobante válido, nivel 1 | Resumen al jefe; no registra hasta aprobar |
| Comprobante válido, nivel 2 con reglas blandas ok | Registra y notifica |
| Nivel 2 con una regla blanda fallida | Escala al jefe |
| Nivel 3 con regla dura fallida | No registra |
| Imagen ilegible | Pide otra imagen |
| Mensaje no relacionado | No ejecuta OCR |
| Mismo comprobante reenviado | Detecta duplicado |
| Referencia con un dígito distinto | Escala como posible duplicado |
| Cuenta destino ajena | Escala al jefe |
| Remitente no asociado a la factura | Escala al jefe |
| Factura inexistente o ya pagada | No registra |
| API caída | Conserva la operación pendiente |
| Timeout al registrar | Consulta antes de reenviar |
| Reinicio del servidor | Recupera operaciones pendientes |
| Cambio de endpoint, JSON, OCR o LLM | Sin tocar la lógica principal |
| Cambio de nivel de confianza | Solo por configuración, con registro de la decisión |

---

## 16. Decisiones pendientes

| Tema | Decisión | Recomendación |
|---|---|---|
| Política | ¿Global o por cliente? | Por cliente, con valor global por defecto; tabla `trust_policies` desde la Etapa 1 |
| Reglas blandas del nivel 2 | Cuáles y con qué topes | Empezar estricto y relajar con evidencia |
| Identificación de factura | Del comprobante, del texto acompañante o preguntando | Probar en ese orden y preguntar si falla |
| Pagos parciales y sobrepagos | Política de aceptación | Escalar al jefe hasta definirla |
| API externa | ¿Permite consultar pagos por referencia? | Verificar antes de la Etapa 3 |
| Conciliación | ¿Hay extracto o webhook bancario? | Registrar “pendiente de conciliación” mientras tanto |
| Moneda y formato | Por instalación | Configuración, no inferencia |
| Modelo local | Qwen 1.5B vs SmolLM2 vs 0.5B | Benchmark con muestra real |
| RunOnWeb | Tarifas, límites, privacidad | Verificar antes de decidir |
| Proveedor de WhatsApp | Cloud API u otro | Pendiente |
| Retención de documentos | Plazo y borrado | Definir con el jefe |
| Umbrales de confianza | Calibración de la salida del modelo | No asumir probabilidades fiables sin pruebas |

---

## 17. Orden inmediato

1. Definir la política de confianza (secciones 3 y 16) con el jefe.
2. Construir el esqueleto: mensaje → comprobante → OCR intercambiable → normalización → consulta configurable → resumen al jefe.
3. Operar en nivel 1 y registrar las decisiones del jefe.
4. Incorporar la extracción por plantillas y el LLM, y comparar con RunOnWeb usando la misma muestra.
5. Habilitar el nivel 2 solo cuando los datos de aprobación lo respalden.
