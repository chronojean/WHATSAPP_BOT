# Plan maestro — Bot autónomo de registro de pagos por WhatsApp

## Registro de peticiones y requisitos originales del usuario

Este plan reúne las peticiones expresadas por el usuario en los chats del proyecto `bot_pagos_whatsapp`:

1. **Diseñar un bot de WhatsApp para el registro autónomo de pagos**, capaz de recibir comprobantes, interpretar sus datos, validar la operación y registrar el pago en un sistema externo.
2. **Construir el bot como una plantilla reutilizable**, no como una integración rígida para un único cliente o sistema de facturación.
3. **Permitir configurar un endpoint de consulta de facturas**, para comprobar que la factura existe y revisar si el pago ya fue registrado, evitando duplicados.
4. **Permitir configurar un endpoint de registro de facturas/pagos** —el endpoint de registro indicado en el diseño— y proporcionar un ejemplo JSON de los datos que espera. La estructura debe poder adaptarse al contrato de cada API.
5. **Enfocar una línea de trabajo en la selección del LLM**, distinguiendo el modelo de interpretación del modelo o mecanismo de clasificación.
6. **Priorizar modelos gratuitos y ejecutables localmente en hardware ligero.**
7. Respetar las restricciones del servidor disponibles para el diseño: **4 GB de RAM, CPU y ninguna GPU**.
8. **Comparar las alternativas locales con OCR y Classify de RunOnWeb.ai**, para decidir qué conviene ejecutar localmente y qué, si acaso, delegar a un servicio externo.
9. Recuperar un plan integral que reúna arquitectura, flujo de procesamiento, selección tecnológica, validaciones, integraciones, trazabilidad y etapas de desarrollo.

> **Criterio de fidelidad:** los puntos anteriores son requisitos o líneas de trabajo expresadas por el usuario. Las tecnologías, estructuras JSON, estados y decisiones que aparecen después como propuestas deben validarse antes de considerarse decisiones definitivas.

**Estado del documento:** reconstrucción consolidada del plan.  
**Fecha:** 24 de noviembre de 2026.

---

## 1. Objetivo general

Construir un bot autónomo de WhatsApp que reciba comprobantes de pago, interprete la información contenida en ellos, valide los datos contra un sistema externo y registre los pagos mediante una API.

El producto debe ser una **plantilla reutilizable**. Cada instalación debe poder conectarse a distintos sistemas de facturación mediante configuración, sin modificar el núcleo del bot.

### Objetivos específicos

- Recibir mensajes, imágenes y documentos mediante WhatsApp.
- Identificar cuándo un usuario envía un comprobante de pago.
- Procesar imágenes y documentos PDF.
- Extraer información mediante OCR.
- Interpretar y estructurar los datos extraídos.
- Identificar la factura correspondiente.
- Consultar el sistema externo para verificar que la factura existe y detectar pagos previos.
- Solicitar aclaraciones cuando falte información.
- Registrar el pago mediante un endpoint configurable.
- Informar al usuario el resultado.
- Mantener trazabilidad completa de cada operación.

## 2. Principio de diseño: plantilla configurable

El bot no debe tener URLs, estructuras de datos ni reglas particulares de un cliente codificadas en su lógica principal.

### 2.1 Endpoint de consulta de facturas

Debe permitir:

- Comprobar que la factura existe.
- Recuperar su identificador.
- Obtener monto total, monto pagado y saldo pendiente.
- Conocer el estado de la factura.
- Consultar pagos previos, si el sistema externo ofrece esa posibilidad.

Ejemplo conceptual de respuesta normalizada:

```json
{
  "success": true,
  "invoice": {
    "id": "INV-00125",
    "number": "00125",
    "customer": "Juan Pérez",
    "total": 150000,
    "paid": 50000,
    "balance": 100000,
    "status": "pending"
  }
}
```

Este es un ejemplo del formato interno esperado, no un contrato universal de API.

### 2.2 Endpoint de registro de pagos

Debe permitir configurar:

- URL y método HTTP.
- Headers de autenticación.
- Tipo de autenticación.
- Mapeo de campos.
- Ejemplo JSON del cuerpo esperado.
- Interpretación de la respuesta.
- Timeouts y tratamiento de errores.

Ejemplo de payload configurable:

```json
{
  "invoice_id": "INV-00125",
  "amount": 100000,
  "reference": "987654321",
  "payment_date": "2026-11-24",
  "payment_method": "transfer",
  "sender_phone": "573001234567",
  "receipt_url": "https://example.com/receipt/123"
}
```

Los nombres y valores son ilustrativos. Cada integración debe definir su propio contrato.

### 2.3 Modelo normalizado y adaptadores

No basta con cambiar las URLs: dos APIs pueden exigir estructuras distintas. El sistema debe mantener un modelo interno independiente y transformar ese modelo al formato de cada API.

La plantilla necesita:

1. Un esquema interno normalizado.
2. Un adaptador para consultar facturas.
3. Un adaptador para registrar pagos.
4. Un sistema configurable de mapeo de campos.
5. Configuración de autenticación y manejo de errores.

Ejemplo de configuración propuesta:

```json
{
  "integration": {
    "name": "Sistema de facturación A",
    "base_url": "https://api.example.com",
    "authentication": {
      "type": "bearer",
      "token_env": "INVOICE_API_TOKEN"
    },
    "invoice_lookup": {
      "enabled": true,
      "method": "GET",
      "path": "/invoices/{invoice_number}",
      "response_mapping": {
        "exists": "$.success",
        "id": "$.invoice.id",
        "number": "$.invoice.number",
        "total": "$.invoice.total",
        "paid": "$.invoice.paid",
        "balance": "$.invoice.balance",
        "status": "$.invoice.status"
      }
    },
    "payment_registration": {
      "enabled": true,
      "method": "POST",
      "path": "/payments",
      "payload_mapping": {
        "invoice_id": "invoice.id",
        "amount": "payment.amount",
        "reference": "payment.reference",
        "payment_date": "payment.date"
      }
    }
  }
}
```

Los secretos deben mantenerse fuera de los archivos de configuración públicos, mediante variables de entorno o un almacén seguro.

## 3. Arquitectura general

Componentes principales:

1. **Gateway de WhatsApp:** recibe webhooks, identifica al usuario y descarga archivos.
2. **Gestor de conversaciones:** conserva el contexto y las operaciones pendientes.
3. **Clasificador:** identifica la intención del mensaje.
4. **OCR:** extrae texto de imágenes y documentos.
5. **LLM de interpretación:** transforma el texto extraído en datos estructurados.
6. **Motor de validación:** comprueba campos, coherencia y duplicados.
7. **Adaptador de facturación:** consulta facturas y registra pagos en la API externa.
8. **Persistencia y trazabilidad:** conserva mensajes, archivos, resultados, estados y errores.
9. **Sistema de respuestas:** informa al usuario y solicita aclaraciones cuando sea necesario.

Flujo resumido:

```text
WhatsApp
   |
   v
Gateway y gestor de conversaciones
   |
   v
Clasificación de intención
   |
   +----> Mensaje no relacionado: responder o derivar
   |
   v
OCR
   |
   v
LLM de interpretación y extracción estructurada
   |
   v
Validación interna y prevención de duplicados
   |
   v
Consulta de factura (API configurable)
   |
   v
Validación de factura, saldo y operación
   |
   v
Registro de pago (API configurable)
   |
   v
Persistencia, trazabilidad y respuesta al usuario
```

OCR y LLM son componentes separados deliberadamente: el OCR lee el documento y el LLM interpreta el texto. El modelo no debe controlar directamente el registro financiero.

## 4. Flujo operativo detallado

### Fase A. Recepción

1. El usuario envía un mensaje por WhatsApp.
2. El gateway recibe el webhook.
3. Se identifica el número telefónico.
4. Se identifica el tipo de contenido: texto, imagen, PDF u otro documento.
5. Si hay archivo, se descarga y almacena temporalmente.
6. Se crea un registro de procesamiento con un identificador único.
7. Se conserva el identificador del mensaje de WhatsApp para impedir que un webhook repetido se procese dos veces.

### Fase B. Clasificación del mensaje

Categorías propuestas:

| Categoría | Acción |
|---|---|
| `payment_receipt` | Procesar comprobante |
| `invoice_query` | Consultar factura |
| `payment_status` | Consultar estado del pago |
| `clarification` | Continuar una operación pendiente |
| `other` | Respuesta general o derivación |

El clasificador dirige el flujo; no registra pagos. No se debe ejecutar OCR para cualquier imagen o mensaje sin determinar antes si corresponde procesarlo.

### Fase C. OCR

El OCR extrae, cuando estén presentes:

- Banco o entidad financiera.
- Fecha y hora de operación.
- Monto y moneda.
- Número de referencia.
- Cuenta de origen y destino.
- Nombre del remitente.
- Estado de la transacción.
- Identificador de operación.

Se conserva el texto original producido por el OCR para auditoría y reprocesamiento.

### Fase D. Interpretación y estructuración

El LLM recibe el texto OCR y lo convierte en información estructurada.

Ejemplo de entrada OCR:

```text
BANCO EJEMPLO
TRANSFERENCIA EXITOSA
FECHA: 24/11/2026
HORA: 14:32
MONTO: $100.000
REFERENCIA: 987654321
DESTINO: 123456789
```

Ejemplo de salida normalizada:

```json
{
  "document_type": "payment_receipt",
  "bank": "Banco Ejemplo",
  "transaction_status": "successful",
  "payment_date": "2026-11-24",
  "payment_time": "14:32",
  "amount": 100000,
  "currency": null,
  "reference": "987654321",
  "destination_account": "123456789"
}
```

Reglas:

- El modelo no debe inventar datos faltantes.
- Los campos desconocidos deben ser `null`.
- La salida debe validarse contra un esquema JSON.
- Los valores de confianza, si se utilizan, deben calibrarse con pruebas; no deben asumirse probabilidades fiables por defecto.
- El LLM no debe decidir ni ejecutar por sí solo el registro del pago.

### Fase E. Validación interna

Antes de consultar o registrar:

1. Confirmar que el documento parece ser un comprobante.
2. Comprobar que el monto es numérico y positivo.
3. Validar la fecha.
4. Comprobar la referencia cuando el documento la incluya.
5. Verificar que el estado de la transacción sea exitoso.
6. Comprobar que existe la información mínima requerida por la integración.
7. Detectar si la operación ya fue procesada.

Los campos obligatorios y reglas particulares deben ser configurables por integración o tipo de comprobante.

### Fase F. Consulta de factura

Consultar el endpoint configurado y comprobar:

- Existencia de la factura.
- Estado actual.
- Saldo pendiente.
- Compatibilidad entre monto recibido y saldo.
- Pagos previos, si el sistema externo permite consultarlos.

Si la factura no existe, no registrar. Si ya está pagada, informar al usuario. Si admite pagos parciales, comparar el monto con el saldo y aplicar las reglas acordadas.

### Fase G. Registro

1. Preparar el payload mediante el mapeo configurado.
2. Enviar la solicitud al endpoint de registro.
3. Interpretar la respuesta.
4. Guardar el resultado y la evidencia de la solicitud.
5. Actualizar el estado de la operación.
6. Informar al usuario.

### Fase H. Respuestas al usuario

Ejemplos:

**Pago registrado:**

> Tu comprobante fue procesado correctamente. El pago de $100.000 correspondiente a la factura 00125 ha sido registrado.

**Factura inexistente:**

> No encontramos la factura indicada. Verifica el número y vuelve a intentarlo.

**Comprobante duplicado:**

> Este comprobante ya fue procesado anteriormente. No se ha registrado un nuevo pago.

**Información insuficiente:**

> No pudimos identificar algunos datos del comprobante. Por favor, envía una imagen más clara.

**Revisión necesaria:**

> Recibimos tu comprobante, pero no pudimos validar automáticamente la operación. La información queda pendiente de revisión.

## 5. Prevención de pagos duplicados e idempotencia

La prevención debe existir en varias capas.

### 5.1 Duplicados por mensaje

El mismo webhook puede llegar más de una vez. Usar el identificador del mensaje de WhatsApp como clave única.

### 5.2 Duplicados por comprobante

Un usuario puede enviar el mismo comprobante en mensajes distintos. Crear una huella de operación con los datos disponibles, por ejemplo:

```text
payment_hash = SHA256(
  bank + reference + amount + date + destination_account
)
```

El hash del archivo puede utilizarse como señal adicional, pero no como única protección: una imagen recortada o comprimida puede tener otro hash y representar la misma operación.

### 5.3 Duplicados en el sistema externo

Consultar la factura y, si existe, un endpoint de pagos por referencia. Consultar únicamente el estado de la factura no garantiza detectar un comprobante duplicado cuando se permiten pagos parciales.

### 5.4 Idempotencia del registro

Si la API externa recibe el pago pero responde con timeout, el bot no puede asumir que el registro falló. Antes de reenviar, debe consultar si la operación ya existe. Utilizar una clave de idempotencia estable cuando la API externa lo permita.

## 6. Selección tecnológica y modelos de IA

### 6.1 Restricciones de hardware

- RAM: 4 GB.
- Procesamiento: CPU.
- GPU: ninguna.
- Preferencia: software gratuito y modelos ejecutables localmente.
- La solución debe reservar memoria para el sistema operativo, backend, OCR, runtime del modelo y base de datos.

No se deben asignar los 4 GB completos al modelo.

### 6.2 Separación de tareas

| Tarea | Tecnología |
|---|---|
| Lectura de texto en imágenes | OCR |
| Clasificación de intención | Clasificador pequeño o reglas |
| Interpretación y estructuración | LLM pequeño instruct |
| Validaciones financieras | Código convencional, no LLM |

No se necesita un LLM grande para clasificar entre unas pocas intenciones. Se puede empezar con reglas, expresiones regulares o un modelo convencional.

### 6.3 OCR local

**Tesseract OCR — candidato inicial**

- Código abierto.
- Ejecución en CPU.
- Consumo relativamente bajo.
- Soporta distintos idiomas.
- Adecuado para una primera implementación con comprobantes de calidad razonable.

**PaddleOCR — alternativa para evaluar**

- Detección de regiones de texto y OCR orientado a documentos.
- Puede ser útil en comprobantes complejos.
- Deben medirse instalación, memoria y velocidad con la configuración concreta.

Recomendación: comenzar con Tesseract y definir una interfaz que permita sustituir el motor sin cambiar el resto del sistema.

### 6.4 Clasificación

Alternativas:

- Reglas y expresiones regulares.
- TF-IDF con regresión logística.
- SVM.
- Modelo pequeño de clasificación de texto.

La clasificación debe ser independiente del LLM de interpretación.

### 6.5 LLM local

Candidatos para pruebas, no decisiones definitivas:

| Modelo | Uso previsto | Consideración |
|---|---|---|
| Qwen2.5 1.5B Instruct | Interpretación y extracción estructurada | Primera opción para benchmark |
| SmolLM2 1.7B Instruct | Alternativa pequeña | Comparar precisión en comprobantes reales |
| Qwen2.5 0.5B Instruct | Opción ultraligera | Puede ser menos robusto en casos ambiguos |

Punto de partida técnico:

- Runtime: `llama.cpp`.
- Formato: GGUF.
- Cuantización: Q4.
- Procesamiento: CPU.
- Interfaz: servidor HTTP local.
- Contexto limitado a lo necesario.

Debe medirse el consumo de memoria con el sistema completo, no solamente con el modelo aislado. Evitar ejecutar varios modelos grandes simultáneamente.

## 7. Comparación con RunOnWeb.ai

La comparación debe hacerse por tarea: OCR local frente a OCR de RunOnWeb, y clasificación local frente a Classify de RunOnWeb.

| Criterio | OCR local | OCR RunOnWeb | Clasificador local | Classify RunOnWeb |
|---|---|---|---|---|
| Ejecución | Servidor propio | Servicio externo | Servidor propio | Servicio externo |
| Carga de hardware local | Sí | Menor | Sí | Menor |
| Dependencia de conexión | No requiere servicio externo | Sí | No requiere servicio externo | Sí |
| Privacidad | Control local | Depende del proveedor | Control local | Depende del proveedor |
| Costos | Infraestructura propia | Según condiciones del servicio | Infraestructura propia | Según condiciones del servicio |
| Mantenimiento | Propio | Parcialmente delegado | Propio | Parcialmente delegado |

Arquitecturas a evaluar:

**A. Completamente local**
- Tesseract.
- Clasificador ligero.
- LLM pequeño.
- Base de datos local.
- Sin dependencia de servicios externos de IA.

**B. Híbrida**
- OCR de RunOnWeb.
- Clasificación local.
- LLM local.
- Validaciones y registro en el sistema externo de facturación.

**C. IA externa**
- OCR de RunOnWeb.
- Classify de RunOnWeb.
- Sin LLM local si los resultados estructurados son suficientes.

La opción híbrida merece evaluación: delega la extracción visual y mantiene localmente el control de las decisiones y del registro.

No se deben asumir tarifas, límites, modelos subyacentes ni resultados de RunOnWeb sin verificarlos.

### 7.1 Protocolo de comparación

Usar la misma muestra de comprobantes en todas las alternativas y medir:

1. Exactitud del monto.
2. Exactitud de la referencia.
3. Exactitud de la fecha.
4. Detección de transacciones exitosas.
5. Porcentaje de campos faltantes.
6. Tiempo medio de procesamiento.
7. Consumo máximo de RAM.
8. Costo por comprobante.
9. Tasa de falsos positivos.
10. Capacidad con imágenes de baja calidad.

La referencia y el monto son campos críticos: un error puede provocar un registro financiero incorrecto.

## 8. Base de datos y trazabilidad

La base de datos debe conservar también los intentos fallidos, no solamente los pagos exitosos.

### 8.1 Entidades propuestas

| Entidad | Responsabilidad |
|---|---|
| `configurations` | Configuración general |
| `integrations` | Endpoints y mapeos externos |
| `contacts` | Usuarios de WhatsApp |
| `conversations` | Estado de conversaciones |
| `messages` | Mensajes recibidos y enviados |
| `receipts` | Archivos de comprobantes |
| `ocr_results` | Texto extraído |
| `extracted_payments` | Datos estructurados |
| `payment_attempts` | Intentos de validación y registro |
| `processed_payments` | Operaciones registradas |
| `processing_logs` | Eventos y errores |

Es un esquema lógico inicial, no un esquema SQL definitivo.

### 8.2 Estados de procesamiento

Estados principales:

- `RECEIVED`
- `CLASSIFYING`
- `OCR_PROCESSING`
- `EXTRACTING`
- `VALIDATING`
- `INVOICE_CHECK`
- `REGISTERING`
- `COMPLETED`

Estados alternativos:

- `NEEDS_CLARIFICATION`
- `REJECTED`
- `DUPLICATE`
- `FAILED`
- `PENDING_REVIEW`

Las transiciones deben estar controladas. Una operación reanudada no debe repetir pasos que ya se completaron correctamente.

### 8.3 Eventos que deben registrarse

- Fecha y hora.
- Usuario.
- Identificador del mensaje.
- Identificador del comprobante.
- Motor OCR utilizado.
- Modelo utilizado.
- Texto extraído.
- Datos interpretados.
- Validaciones realizadas.
- Respuesta de consulta de factura.
- Payload enviado.
- Respuesta de registro.
- Resultado final.
- Errores.

Proteger los datos sensibles y no guardar credenciales o tokens en los logs.

### 8.4 Reintentos y recuperación

| Error | Comportamiento |
|---|---|
| OCR falla | Reprocesar o solicitar otra imagen |
| Modelo no responde | Reintentar de forma limitada |
| API externa no disponible | Mantener pendiente y reintentar |
| Factura inexistente | No reintentar automáticamente |
| Duplicado confirmado | Detener el registro |
| Timeout al registrar | Consultar el estado antes de reenviar |
| Datos insuficientes | Solicitar aclaración |

Implementar una cola de trabajos persistente. Puede comenzar como una tabla de tareas en la misma base de datos. No depender exclusivamente de tareas en memoria.

## 9. Gestión de conversaciones

Ejemplo de flujo:

1. El usuario envía un comprobante.
2. El OCR identifica un pago de $100.000.
3. El sistema no puede identificar la factura.
4. El bot solicita el número de factura.
5. El usuario responde `00125`.
6. El bot recupera la operación pendiente.
7. Consulta la factura.
8. Completa las validaciones.
9. Registra el pago.

El mensaje de aclaración no debe convertirse en una operación nueva.

Reglas:

- Una conversación puede tener operaciones pendientes.
- Cada comprobante tiene su propio identificador.
- Las respuestas se asocian a la operación correspondiente.
- Las sesiones pendientes deben tener expiración configurable.
- Un mensaje nuevo no debe sobrescribir una operación anterior.
- El usuario debe poder consultar el estado de un procesamiento.
- No solicitar de nuevo información que ya está disponible.

La lógica conversacional debe basarse en estados y datos persistidos, no exclusivamente en la memoria del LLM.

## 10. Seguridad

### 10.1 Credenciales

- Guardar tokens de WhatsApp mediante variables de entorno.
- Mantener credenciales de APIs externas fuera de archivos públicos.
- No incluir tokens en logs.
- Permitir renovar credenciales sin modificar el código.

### 10.2 Archivos

- Validar MIME type y extensión.
- Limitar tamaño.
- Rechazar formatos no permitidos.
- Usar nombres internos aleatorios.
- No ejecutar archivos recibidos.
- Definir políticas de retención y eliminación.

### 10.3 APIs

- HTTPS obligatorio.
- Validar autenticidad de webhooks.
- Configurar timeouts.
- Limitar reintentos.
- Validar respuestas externas.
- Evitar inyección de datos en consultas.

### 10.4 Control financiero

**El LLM nunca debe tener autorización directa para registrar pagos.**

El modelo produce información estructurada. La aplicación valida esa información y ejecuta las operaciones mediante código convencional. Los casos ambiguos o incompletos deben detenerse o pasar a revisión.

## 11. Stack tecnológico propuesto

| Componente | Tecnología propuesta |
|---|---|
| Backend | Python |
| API interna | FastAPI |
| WhatsApp | WhatsApp Business Cloud API |
| OCR inicial | Tesseract |
| Clasificación | scikit-learn o reglas |
| LLM | Qwen2.5 1.5B Instruct |
| Runtime LLM | llama.cpp |
| Base de datos inicial | SQLite |
| Cola de trabajos | Persistencia en base de datos |
| Configuración | JSON |
| Integraciones HTTP | httpx |
| Despliegue | Docker opcional |
| Logs | Logging estructurado |

Es una propuesta de stack, no una lista de decisiones confirmadas.

### Justificación breve

- **Python:** bibliotecas disponibles para OCR, imágenes, APIs, modelos locales y validación.
- **FastAPI:** separa webhooks, administración, configuración y servicios.
- **SQLite:** opción ligera para una primera instalación de baja concurrencia; PostgreSQL puede evaluarse si crece la carga.
- **Adaptadores:** permiten sustituir WhatsApp, OCR, LLM o proveedor de facturación sin reescribir el núcleo.

## 12. Organización del proyecto

```text
whatsapp-payment-bot/
│
├── app/
│   ├── main.py
│   ├── api/
│   │   ├── whatsapp.py
│   │   ├── health.py
│   │   └── admin.py
│   ├── core/
│   │   ├── config.py
│   │   ├── security.py
│   │   ├── states.py
│   │   └── exceptions.py
│   ├── services/
│   │   ├── message_classifier.py
│   │   ├── document_processor.py
│   │   ├── ocr_service.py
│   │   ├── extraction_service.py
│   │   ├── validation_service.py
│   │   ├── duplicate_service.py
│   │   ├── invoice_service.py
│   │   ├── payment_service.py
│   │   └── conversation_service.py
│   ├── adapters/
│   │   ├── whatsapp/
│   │   ├── ocr/
│   │   ├── llm/
│   │   └── billing/
│   ├── models/
│   │   ├── contact.py
│   │   ├── conversation.py
│   │   ├── receipt.py
│   │   └── payment.py
│   ├── repositories/
│   └── workers/
│       └── processor.py
│
├── config/
│   ├── bot.json
│   ├── integration.json
│   └── extraction_schema.json
├── data/
│   ├── database/
│   ├── receipts/
│   └── temporary/
├── models/
│   └── gguf/
├── tests/
│   ├── fixtures/
│   ├── test_ocr.py
│   ├── test_classifier.py
│   ├── test_extraction.py
│   ├── test_duplicates.py
│   ├── test_invoice_api.py
│   └── test_payment_api.py
├── .env.example
├── requirements.txt
├── Dockerfile
└── README.md
```

## 13. Plan de desarrollo por etapas

### Etapa 1. Infraestructura y configuración

- Preparar el backend.
- Configurar WhatsApp.
- Implementar recepción de webhooks.
- Crear configuración JSON.
- Implementar adaptadores de API.
- Crear esquema inicial de base de datos.

**Resultado esperado:** el sistema recibe mensajes y puede conectarse a un sistema de facturación de prueba.

### Etapa 2. Recepción y procesamiento de documentos

- Descargar imágenes y PDF.
- Validar archivos.
- Implementar OCR.
- Guardar resultados.
- Implementar procesamiento asíncrono.

**Resultado esperado:** el sistema recibe comprobantes y extrae su contenido.

### Etapa 3. Clasificación e interpretación

- Implementar clasificador.
- Probar modelos locales.
- Implementar extracción estructurada.
- Validar JSON.
- Medir precisión y consumo de RAM.

**Resultado esperado:** el sistema identifica comprobantes y obtiene sus datos.

### Etapa 4. Validación financiera

- Identificar facturas.
- Consultar endpoint externo.
- Detectar duplicados.
- Comparar montos.
- Gestionar errores y aclaraciones.

**Resultado esperado:** el sistema determina si un pago puede registrarse.

### Etapa 5. Registro automatizado

- Implementar mapeo de payloads.
- Enviar solicitudes HTTP.
- Interpretar respuestas.
- Gestionar idempotencia.
- Confirmar registros.

**Resultado esperado:** el bot registra pagos en el sistema externo.

### Etapa 6. Conversaciones y recuperación

- Gestionar operaciones pendientes.
- Solicitar aclaraciones.
- Recuperar trabajos interrumpidos.
- Implementar respuestas automáticas.
- Añadir trazabilidad completa.

**Resultado esperado:** el bot resuelve autónomamente situaciones habituales y recuperables.

### Etapa 7. Pruebas y optimización

- Probar con comprobantes reales.
- Probar duplicados.
- Probar concurrencia.
- Medir memoria.
- Evaluar modelos.
- Comparar local frente a RunOnWeb.
- Probar recuperación y seguridad.

**Resultado esperado:** una plantilla validada y preparada para nuevas instalaciones.

## 14. Criterios de aceptación

| Prueba | Resultado esperado |
|---|---|
| Recibir imagen | Archivo almacenado |
| Recibir PDF | Documento procesado |
| Enviar comprobante válido | Datos correctamente extraídos |
| Enviar imagen ilegible | Solicitar nueva imagen |
| Enviar mensaje no relacionado | No ejecutar OCR innecesariamente |
| Enviar comprobante repetido | Detectar duplicado |
| Factura inexistente | No registrar |
| Factura pagada | No registrar |
| Pago parcial | Validar saldo y reglas |
| API externa caída | Conservar operación pendiente |
| Timeout al registrar | Comprobar estado antes de repetir |
| Reiniciar servidor | Recuperar operaciones pendientes |
| Cambiar endpoint | No modificar el código principal |
| Cambiar estructura JSON | Adaptar mediante configuración |
| Cambiar OCR | No modificar lógica financiera |
| Cambiar LLM | No modificar lógica financiera |

## 15. Decisiones y pendientes

| Elemento | Estado |
|---|---|
| Bot de registro de pagos por WhatsApp | Requisito definido |
| Producto reutilizable como plantilla | Requisito definido |
| Endpoint configurable de consulta | Requisito definido |
| Endpoint configurable de registro | Requisito definido |
| Ejemplo JSON de payload | Requisito definido |
| Prevención de pagos duplicados | Requisito definido |
| Hardware de 4 GB, CPU y sin GPU | Restricción definida |
| Modelos gratuitos y locales | Restricción definida |
| OCR y LLM separados | Propuesta arquitectónica |
| Tesseract como OCR inicial | Por validar |
| Qwen2.5 1.5B como LLM | Por validar |
| RunOnWeb como alternativa híbrida | Por evaluar |
| FastAPI y SQLite | Propuesta |
| Configuración JSON definitiva | Pendiente |
| Proveedor de WhatsApp | Pendiente |
| Esquema definitivo de base de datos | Pendiente |
| Política de pagos parciales | Pendiente |
| Umbrales de confianza | Pendiente |
| Retención de documentos | Pendiente |

## 16. Decisiones que deben cerrarse

### 16.1 Configuración de endpoints

Definir si la plantilla permitirá configurar únicamente URLs, métodos, headers y mapeos JSON, o también transformaciones y reglas particulares.

**Recomendación:** mapeos configurables y transformaciones limitadas. No permitir ejecutar código arbitrario desde la configuración.

### 16.2 Identificación de facturas

Definir cómo se obtiene el número de factura:

- Desde el propio comprobante.
- Desde el texto que acompaña al comprobante.
- Mediante una pregunta posterior al usuario.
- Mediante otros identificadores configurables.

No todos los comprobantes incluyen el número de factura.

### 16.3 Modelo local

Comparar Qwen2.5 1.5B, SmolLM2 1.7B y un clasificador ligero con una muestra real de comprobantes.

### 16.4 RunOnWeb

Verificar tarifas, límites de uso, condiciones de privacidad y resultados de OCR y Classify. No decidir sin pruebas comparables.

### 16.5 Política de aprobación

Definir qué operaciones pueden registrarse automáticamente y cuáles necesitan intervención humana: comprobantes ambiguos, referencias ausentes y discrepancias de monto.

## 17. Orden inmediato recomendado

No comenzar desarrollando el LLM ni el OCR como piezas aisladas.

Primero construir un esqueleto funcional que permita:

1. Recibir un mensaje de WhatsApp.
2. Recibir un comprobante.
3. Extraer información mediante un OCR intercambiable.
4. Normalizar los datos.
5. Consultar una factura mediante un endpoint configurable.
6. Registrar un pago mediante otro endpoint configurable.
7. Evitar duplicados.
8. Guardar toda la trazabilidad.

Después incorporar y comparar los modelos de IA.

Esto permite probar la arquitectura financiera independientemente de la calidad de los modelos.

**Decisión arquitectónica central:** el LLM, el OCR y WhatsApp son componentes reemplazables. El núcleo del producto es el motor de procesamiento, validación, prevención de duplicados y registro mediante adaptadores configurables.

---

## Nota sobre la reconstrucción

Este documento consolida las líneas principales y los requisitos explícitos recuperados de los chats del proyecto. No se atribuyen como decisiones aprobadas los modelos, tecnologías o estructuras que todavía son propuestas. Los detalles exactos de tarifas, límites y resultados de la comparación previa con RunOnWeb.ai deben verificarse antes de cerrar esa decisión.
