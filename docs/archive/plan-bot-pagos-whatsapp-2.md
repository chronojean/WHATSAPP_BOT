Voy a reconstruir el plan del proyecto Bot autónomo de registro de pagos por WhatsApp, integrando las dos líneas de trabajo que desarrollaste en los chats del proyecto:
1. El diseño funcional y arquitectónico del bot como plantilla configurable.
2. La selección tecnológica, especialmente OCR, clasificación y modelos locales gratuitos que puedan ejecutarse con recursos limitados.
Hay una distinción que voy a mantener: separaré las decisiones que ya estableciste de las recomendaciones técnicas que todavía requieren validación. Así evitamos convertir una propuesta en un requisito que nunca aprobaste.
Plan maestro — Bot autónomo de registro de pagos por WhatsApp
Reconstrucción del estado del proyecto
1. Objetivo general
Construir un bot de WhatsApp autónomo que permita recibir comprobantes de pago enviados por usuarios, interpretar la información contenida en ellos, validar los datos contra un sistema externo y registrar los pagos mediante una API.

El sistema debe poder funcionar como una plantilla reutilizable, no como una integración desarrollada exclusivamente para una empresa o sistema de facturación.

Cada implementación debe poder configurarse para conectarse con diferentes sistemas externos sin modificar el núcleo del bot.
Objetivos específicos
- Recibir mensajes y documentos mediante WhatsApp.
- Identificar cuándo un usuario está enviando un comprobante de pago.
- Procesar imágenes y documentos.
- Extraer información del comprobante mediante OCR.
- Interpretar y clasificar la información extraída.
- Identificar la factura a la que corresponde el pago.
- Consultar el sistema externo para verificar que la factura existe y que el pago no ha sido registrado previamente.
- Solicitar aclaraciones cuando la información sea insuficiente.
- Registrar el pago mediante un endpoint configurable.
- Informar al usuario el resultado del procesamiento.
- Mantener trazabilidad de cada operación.

2. Principio de diseño: el bot debe ser una plantilla
Esta es una de las decisiones arquitectónicas más importantes del proyecto.

El bot no debe tener las direcciones de las API, estructuras de datos ni reglas particulares de un cliente codificadas directamente en su lógica principal.

Debe existir una capa de configuración que permita adaptar el mismo software a distintos sistemas de facturación.
2.1 Configuración de integración externa
Como mínimo, cada instalación debe permitir configurar dos endpoints.

A. Endpoint de consulta de facturas

Su función es consultar una factura antes de registrar un pago.

Debe permitir:
- Comprobar que la factura existe.
- Recuperar el identificador de la factura.
- Obtener el monto pendiente o el monto total.
- Conocer el estado de la factura.
- Comprobar si el pago ya fue registrado, cuando el sistema externo proporcione esa información.
La respuesta debe poder mapearse a un formato interno normalizado.

Ejemplo conceptual:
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


Este es un ejemplo del formato interno esperado, no un contrato definitivo de una API externa.

B. Endpoint de registro de pagos

Su función es enviar los datos del pago al sistema de facturación una vez completadas las validaciones.

Debe permitir configurar:
- URL.
- Método HTTP.
- Headers de autenticación.
- Tipo de autenticación.
- Mapeo de campos.
- Ejemplo JSON del cuerpo esperado.
- Interpretación de la respuesta.
- Tratamiento de errores.
Ejemplo de payload configurable:
{
  "invoice_id": "INV-00125",
  "amount": 100000,
  "reference": "987654321",
  "payment_date": "2026-11-24",
  "payment_method": "transfer",
  "sender_phone": "573001234567",
  "receipt_url": "https://example.com/receipt/123"
}


Los nombres anteriores son ilustrativos. Cada integración debe poder definir sus propios nombres y estructuras.
2.2 El mapeo es fundamental
No basta con permitir cambiar las URLs.

Dos sistemas pueden utilizar estructuras completamente diferentes:

Sistema A:
{
  "invoice_id": 125,
  "amount": 100000
}


Sistema B:
{
  "factura": "INV-00125",
  "valor_pagado": 100000
}


El bot debe mantener un modelo de datos interno independiente y transformar ese modelo al formato que espera cada API.

Por tanto, la plantilla necesita:
1. Un esquema interno normalizado.
2. Un adaptador para consultar facturas.
3. Un adaptador para registrar pagos.
4. Un sistema de mapeo de campos configurable.
2.3 Ejemplo de configuración de una integración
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


Esta estructura es una propuesta de configuración, no una decisión de implementación ya confirmada.

Los secretos deben mantenerse fuera del archivo de configuración público, utilizando variables de entorno o un almacén seguro.

3. Arquitectura general
La arquitectura se puede dividir en seis componentes principales.
WhatsApp

Recepción de mensajes, imágenes y documentos


1. Gateway y gestor de conversaciones

Webhook, descarga de archivos, identificación del usuario y estado de conversación


2. Clasificación de mensajes

Determinar si es un comprobante, una consulta, una aclaración u otro mensaje


3A. OCR

Extraer texto, números, fechas, referencias y montos


3B. LLM / clasificador

Interpretar el contenido y estructurar los datos




4. Motor de validación

Comprobar campos, duplicados, factura, monto y coherencia


5. Adaptador de API externa

Consultar factura y registrar el pago mediante los endpoints configurados


6. Respuesta y trazabilidad

Confirmación por WhatsApp, historial, errores y auditoría


La división entre OCR y LLM es intencional. No conviene pedirle a un modelo generativo que haga todo el trabajo.

Cada componente debe tener una responsabilidad delimitada.
4. Flujo operativo completo
Fase A. Recepción
1. El usuario envía un mensaje por WhatsApp.
2. El gateway recibe el webhook.
3. Se identifica el número telefónico.
4. Se identifica el tipo de contenido:
   - Texto.
   - Imagen.
   - PDF.
   - Otro documento.
5. Si hay un archivo, se descarga y almacena temporalmente.
6. Se crea un registro de procesamiento con un identificador único.
El identificador del mensaje de WhatsApp debe conservarse para evitar procesar dos veces el mismo webhook.
Fase B. Clasificación del mensaje
Antes de ejecutar OCR, el bot debe determinar qué clase de interacción está recibiendo.

Categorías propuestas:
Categoría	Acción
payment_receipt	Procesar comprobante
invoice_query	Consultar factura
payment_status	Consultar estado de pago
clarification	Continuar una operación pendiente
other	Respuesta general o derivación

El clasificador no debe registrar pagos. Únicamente debe determinar la intención y dirigir el flujo.

Esto evita que cualquier imagen o mensaje enviado por el usuario active innecesariamente el procesamiento de pagos.
Fase C. OCR
El OCR extrae el texto del comprobante.

Datos que interesa recuperar:
- Banco o entidad financiera.
- Fecha de operación.
- Hora de operación.
- Monto.
- Moneda.
- Número de referencia.
- Cuenta de origen, cuando aparezca.
- Cuenta de destino, cuando aparezca.
- Nombre del remitente.
- Estado de la transacción.
- Identificador de operación.
La salida del OCR debe conservarse, incluyendo el texto original, para facilitar auditorías y reprocesamientos.
Fase D. Interpretación y estructuración
El LLM recibe el texto extraído y lo transforma en información estructurada.

Ejemplo:

Entrada OCR:
BANCO EJEMPLO
TRANSFERENCIA EXITOSA
FECHA: 24/11/2026
HORA: 14:32
MONTO: $100.000
REFERENCIA: 987654321
DESTINO: 123456789


Salida normalizada:
{
  "document_type": "payment_receipt",
  "bank": "Banco Ejemplo",
  "transaction_status": "successful",
  "payment_date": "2026-11-24",
  "payment_time": "14:32",
  "amount": 100000,
  "currency": null,
  "reference": "987654321",
  "destination_account": "123456789",
  "confidence": {
    "amount": 0.99,
    "reference": 0.98,
    "date": 0.99
  }
}


Los valores de confianza son ilustrativos. No deben tratarse como probabilidades reales si el modelo no ha sido calibrado.

Regla importante: el LLM no debe inventar información faltante. Los campos desconocidos deben ser null.
Fase E. Validación interna
Antes de consultar o registrar el pago se deben validar:
1. Que el documento sea realmente un comprobante.
2. Que el monto sea numérico y positivo.
3. Que exista una fecha válida.
4. Que exista una referencia cuando el comprobante la proporcione.
5. Que el estado de la transacción sea exitoso.
6. Que la información mínima necesaria esté disponible.
7. Que no se haya procesado previamente la misma operación.
Los campos obligatorios deben poder ajustarse según el tipo de comprobante y las reglas de cada integración.
Fase F. Consulta de factura
Una vez identificada la factura, el bot consulta el endpoint configurado.

El sistema debe comprobar:
- Existencia de la factura.
- Estado actual.
- Saldo pendiente.
- Compatibilidad del monto.
- Posibles registros de pago anteriores.
Si la factura no existe, el bot no debe registrar nada.

Si la factura ya está pagada, debe informar al usuario.

Si existe un pago parcial, debe comparar el monto recibido con el saldo y las reglas del sistema externo.
Fase G. Registro del pago
Solamente después de superar las validaciones:
1. Se prepara el payload según la configuración.
2. Se envía al endpoint de registro.
3. Se interpreta la respuesta.
4. Se almacena el resultado.
5. Se actualiza el estado de la operación.
6. Se informa al usuario.
Fase H. Respuesta al usuario
Ejemplos de respuestas:

Pago registrado:
Tu comprobante fue procesado correctamente. El pago de $100.000 correspondiente a la factura 00125 ha sido registrado.

Factura inexistente:
No encontramos la factura indicada. Verifica el número y vuelve a intentarlo.

Comprobante duplicado:
Este comprobante ya fue procesado anteriormente. No se ha registrado un nuevo pago.

Información insuficiente:
No pudimos identificar algunos datos del comprobante. Por favor, envía una imagen más clara.

Revisión necesaria:
Recibimos tu comprobante, pero no pudimos validar automáticamente la operación. La información queda pendiente de revisión.


5. Prevención de pagos duplicados
Este componente es crítico. La prevención de duplicados debe existir en más de una capa.
5.1 Duplicados por mensaje
El mismo webhook de WhatsApp puede llegar más de una vez.

Solución: índice único sobre el identificador del mensaje recibido.
5.2 Duplicados por comprobante
Un usuario puede enviar el mismo comprobante varias veces, incluso en mensajes diferentes.

Se debe construir una huella de la operación a partir de:
- Banco o entidad.
- Referencia.
- Monto.
- Fecha.
- Cuenta de destino, si está disponible.
Ejemplo de clave:
payment_hash = SHA256(
  bank + reference + amount + date + destination_account
)


También se puede utilizar un hash del archivo original como señal adicional, pero no como única protección: una imagen recortada o comprimida puede tener un hash diferente y representar el mismo comprobante.
5.3 Duplicados contra el sistema externo
Antes de registrar el pago, se consulta la factura.

Si el sistema externo ofrece un endpoint para buscar pagos por referencia, se debe utilizar.

Si no lo ofrece, la plantilla necesita una política configurable para determinar qué información externa permite comprobar duplicados.

Limitación: consultar solamente la factura no garantiza detectar un comprobante duplicado cuando la factura admite múltiples pagos parciales. La referencia de la transacción es una señal mucho más útil.
5.4 Idempotencia del registro
Existe otro problema: el bot envía el pago, pero la API externa responde con timeout.

No sabemos si el pago se registró o no.

No se debe reenviar automáticamente el mismo pago sin comprobar primero su estado.

Se recomienda utilizar una clave de idempotencia estable por operación, siempre que la API externa lo permita.

6. Selección tecnológica y modelos de IA
Esta fue la segunda línea de trabajo del proyecto.

La restricción de infraestructura que estableciste es:
Hardware disponible para el servidor
4 GB
RAM

CPU
Procesamiento

0
GPU


Software gratuito y modelos locales
Restricción de diseño: no depender de GPU, servicios de IA de pago ni hardware especializado.

La selección debe priorizar modelos pequeños, cuantizados y capaces de responder con estructuras JSON.
6.1 No utilizar un solo modelo para todas las tareas
Hay tres tareas distintas:
Tarea	Tecnología preferida
Extracción de texto de imágenes	OCR
Clasificación de intención	Modelo pequeño de clasificación
Interpretación y estructuración	LLM pequeño instruct

El OCR debe encargarse de leer el documento. El modelo lingüístico debe encargarse de interpretar lo leído.

No tiene sentido utilizar un LLM para reconocer caracteres cuando existe software OCR especializado y mucho más ligero.
6.2 OCR local










Tesseract OCR
Candidato prioritario
- Código abierto.
- Consumo relativamente bajo de memoria.
- Funciona en CPU.
- Compatible con procesamiento de imágenes y extracción de texto.
- Permite trabajar con diferentes idiomas.













PaddleOCR
Alternativa para evaluar
- OCR más orientado a documentos complejos.
- Detección de regiones de texto.
- Mayor complejidad de instalación y consumo.
- Su viabilidad dependerá de los modelos y configuración utilizados.



Mi recomendación arquitectónica es comenzar con Tesseract y mantener una interfaz que permita sustituirlo por otro motor.

No conviene comprometer los 4 GB de RAM con un OCR pesado si los comprobantes habituales pueden procesarse con uno ligero.
6.3 Clasificación de mensajes
La clasificación es una tarea relativamente sencilla.

No se necesita un LLM grande para distinguir entre:
- Comprobante de pago.
- Consulta de factura.
- Consulta de estado.
- Mensaje de aclaración.
- Mensaje no relacionado.
Se puede evaluar un clasificador convencional basado en texto y reglas antes de recurrir a un LLM.

Candidatos:
- Clasificación mediante reglas y expresiones regulares.
- TF-IDF con regresión logística o SVM.
- Modelos pequeños de clasificación de texto.
La ventaja de los dos últimos es que pueden ejecutarse con recursos muy reducidos.

Decisión de diseño recomendada: el clasificador debe ser independiente del LLM que interpreta los comprobantes. Así, cambiar un modelo no obliga a modificar el resto del sistema.
6.4 LLM local para interpretación
Estos son candidatos técnicos que encajan razonablemente con el límite de memoria:
Qwen2.5 1.5B Instruct
Primera opción para probar
- Orientado a instrucciones.
- Adecuado para extracción estructurada y clasificación.
- Cuantización GGUF Q4 como punto de partida.
- Ejecución CPU mediante llama.cpp.
- Tamaño de pesos cuantizados del orden de 1 GB, según variante.


SmolLM2 1.7B Instruct
Alternativa
- Modelo pequeño.
- Orientado a instrucciones.
- Adecuado para pruebas de extracción y clasificación.
- Debe compararse su precisión con Qwen en comprobantes reales.


Qwen2.5 0.5B Instruct
Opción ultraligera
- Menor consumo.
- Puede servir para clasificación e interpretación sencilla.
- Menor capacidad para resolver documentos ambiguos.


Estos son candidatos para una evaluación, no modelos cuya superioridad en tu conjunto de comprobantes ya esté demostrada.
6.5 Ejecución local
La alternativa que recomiendo evaluar primero es:
- Runtime: llama.cpp.
- Formato: GGUF.
- Cuantización: Q4.
- Procesamiento: CPU.
- Interfaz: servidor HTTP local.
- Respuestas: JSON estructurado.
- Contexto: limitado a lo necesario para interpretar el comprobante.
Una consideración importante: 4 GB de RAM no significa que podamos asignar 4 GB al modelo.

También necesitan memoria:
- Sistema operativo.
- Aplicación del bot.
- Base de datos.
- OCR.
- Runtime del modelo.
- Contexto y buffers de inferencia.
Por ello, se debe probar el consumo real con el sistema completo funcionando.

No recomiendo ejecutar simultáneamente varios modelos grandes. Es preferible una arquitectura secuencial y un único modelo de interpretación residente, o cargarlo bajo demanda si la latencia lo permite.

7. Comparación con RunOnWeb.ai
En el chat anterior planteaste comparar la arquitectura local con los servicios OCR y Classify de RunOnWeb.ai.

La comparación debe hacerse por tarea, no como si fueran alternativas equivalentes.
Criterio	OCR local	OCR de RunOnWeb	Clasificador local	Classify de RunOnWeb
Ejecución	Servidor propio	Servicio externo	Servidor propio	Servicio externo
Hardware local	Sí	Menor carga	Sí	Menor carga
Conexión externa	No necesaria	Necesaria	No necesaria	Necesaria
Privacidad	Control local	Depende del proveedor	Control local	Depende del proveedor
Costos	Infraestructura propia	Según servicio	Infraestructura propia	Según servicio
Mantenimiento	Propio	Delegado parcialmente	Propio	Delegado parcialmente
Latencia	Depende del servidor	Depende de API y red	Depende del servidor	Depende de API y red

Mi recomendación
No descartaría RunOnWeb por principio.

El objetivo no es utilizar modelos locales a cualquier costo, sino conseguir una solución económica, autónoma y confiable.

Evaluaría tres arquitecturas:

A. Completamente local
- Tesseract.
- Clasificador ligero.
- Qwen pequeño.
- Base de datos local.
- Sin dependencia de servicios externos de IA.
B. Híbrida
- OCR de RunOnWeb.
- Clasificación local.
- LLM local.
- Validaciones y registro locales contra la API externa de facturación.
C. Servicios externos para IA
- OCR de RunOnWeb.
- Classify de RunOnWeb.
- Sin LLM local, si la clasificación y extracción proporcionan suficiente información estructurada.
La arquitectura B es una candidata interesante: delega la extracción visual, que puede ser costosa o compleja, pero conserva localmente el control de las decisiones y del registro.

Sin embargo, no puedo recuperar de los mensajes disponibles las tarifas, límites de uso, modelos subyacentes ni resultados de pruebas de RunOnWeb que se hayan discutido. No voy a inventar una conclusión de aquella comparación.
7.1 Cómo comparar correctamente
Se necesita un conjunto de comprobantes representativos y ejecutar las mismas pruebas en cada alternativa.

Indicadores:
1. Exactitud del monto.
2. Exactitud de la referencia.
3. Exactitud de la fecha.
4. Detección de transacciones exitosas.
5. Porcentaje de campos faltantes.
6. Tiempo medio de procesamiento.
7. Consumo de RAM.
8. Costo por comprobante.
9. Tasa de falsos positivos.
10. Capacidad de procesar imágenes de baja calidad.
La exactitud de la referencia y del monto debe tener especial importancia: equivocarse en cualquiera de ellos puede provocar un registro financiero incorrecto.

8. Base de datos y trazabilidad
La base de datos no debe limitarse a guardar los pagos exitosos.

Debe conservar el historial de procesamiento para poder determinar qué ocurrió con cada comprobante.
8.1 Entidades propuestas
Entidad	Responsabilidad
configurations	Configuración general del bot
integrations	Endpoints y mapeos externos
contacts	Usuarios de WhatsApp
conversations	Estado de las conversaciones
messages	Mensajes recibidos y enviados
receipts	Archivos de comprobantes
ocr_results	Texto extraído
extracted_payments	Datos estructurados
payment_attempts	Intentos de validación y registro
processed_payments	Operaciones registradas
processing_logs	Eventos y errores

Es una propuesta de esquema lógico; todavía no representa un esquema SQL aprobado.
8.2 Estados de procesamiento
Propongo utilizar una máquina de estados para evitar transiciones arbitrarias.
1. RECEIVED
   
   Mensaje recibido.
2. CLASSIFYING
   
   Determinación del tipo de mensaje.
3. OCR_PROCESSING
   
   Extracción del contenido del documento.
4. EXTRACTING
   
   Interpretación y estructuración.
5. VALIDATING
   
   Validación de los datos y duplicados.
6. INVOICE_CHECK
   
   Consulta del sistema externo.
7. REGISTERING
   
   Envío del pago a la API.
8. COMPLETED
   
   Pago registrado y confirmado.

Estados alternativos
- NEEDS_CLARIFICATION
- REJECTED
- DUPLICATE
- FAILED
- PENDING_REVIEW

Los estados alternativos deben permitir reanudar una operación sin volver a ejecutar pasos que ya fueron completados correctamente.
8.3 Registro de eventos
Cada operación debe dejar evidencia de:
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
Se deben proteger los datos sensibles y evitar almacenar credenciales o tokens en los logs.
8.4 Reintentos y recuperación
Los errores deben clasificarse:
Error	Comportamiento
OCR falla	Reprocesar o solicitar imagen nueva
Modelo no responde	Reintentar de forma limitada
API externa no disponible	Dejar pendiente y reintentar
Factura inexistente	No reintentar automáticamente
Duplicado confirmado	Detener registro
Timeout al registrar	Consultar antes de volver a enviar
Datos insuficientes	Solicitar aclaración

Es recomendable implementar una cola de trabajos persistente, incluso si inicialmente es una tabla de tareas en la misma base de datos.

No conviene depender exclusivamente de tareas en memoria: un reinicio del servidor no debe hacer desaparecer los pagos pendientes.

9. Gestión de conversaciones
El bot necesita conservar el contexto de una operación.

Ejemplo:
1. El usuario envía un comprobante.
2. El OCR identifica un pago de $100.000.
3. El sistema no puede identificar la factura.
4. El bot solicita el número de factura.
5. El usuario responde 00125.
6. El bot recupera la operación pendiente.
7. Consulta la factura.
8. Completa las validaciones.
9. Registra el pago.
No debe tratarse el mensaje número 5 como una operación nueva.
Reglas de conversación
- Una conversación debe poder tener operaciones pendientes.
- Cada comprobante debe tener su propio identificador.
- Las respuestas deben asociarse a la operación correspondiente.
- Debe existir expiración de sesiones pendientes.
- Un mensaje nuevo no debe sobrescribir una operación anterior.
- El usuario debe poder consultar el estado de un procesamiento.
- El bot debe evitar solicitar nuevamente información que ya tiene.
La lógica conversacional debe estar basada en estados y datos almacenados, no en confiar exclusivamente en la memoria del LLM.

10. Seguridad
Como el sistema procesa información financiera, la seguridad debe formar parte de la arquitectura inicial.
10.1 Credenciales
- Tokens de WhatsApp mediante variables de entorno.
- Credenciales de APIs externas fuera de la base de datos pública.
- Nunca incluir tokens en logs.
- Permitir renovar credenciales sin modificar el código.
10.2 Archivos
- Validar MIME type y extensión.
- Limitar tamaño de archivos.
- Rechazar formatos no permitidos.
- Utilizar nombres internos aleatorios.
- Evitar ejecutar archivos recibidos.
- Definir una política de retención y eliminación.
10.3 APIs
- HTTPS obligatorio.
- Validar autenticidad de los webhooks.
- Configurar timeouts.
- Limitar reintentos.
- Evitar inyección de datos en las consultas.
- Validar respuestas externas antes de procesarlas.
10.4 Control financiero
Una regla fundamental:

El LLM nunca debe tener autorización directa para registrar pagos.

El modelo solamente produce información estructurada.

La aplicación determina si esa información cumple las condiciones necesarias y ejecuta las operaciones mediante código convencional.

Esto reduce considerablemente el riesgo de que una interpretación incorrecta termine en un movimiento financiero.

11. Tecnología propuesta
Esta es mi propuesta de stack para la primera implementación. No todos estos componentes están confirmados como decisiones anteriores.
Componente	Tecnología propuesta
Backend	Python
API interna	FastAPI
WhatsApp	WhatsApp Business Cloud API
OCR inicial	Tesseract
Clasificación	scikit-learn o reglas
LLM	Qwen2.5 1.5B Instruct
Runtime LLM	llama.cpp
Base de datos	SQLite inicialmente
Cola de trabajos	Persistencia en BD
Configuración	JSON
Integraciones	HTTP mediante httpx
Despliegue	Docker opcional
Logs	logging estructurado

¿Por qué Python?
Por la disponibilidad de bibliotecas para OCR, procesamiento de imágenes, APIs, modelos locales y validación de datos.
¿Por qué SQLite inicialmente?
Con un servidor de 4 GB de RAM y una instalación individual, SQLite puede ser suficiente.

No necesita un servidor de base de datos independiente y permite conservar las operaciones pendientes.

Si el sistema crece en concurrencia o volumen, se puede migrar a PostgreSQL.
¿Por qué FastAPI?
Permite separar:
- Webhooks de WhatsApp.
- Endpoints administrativos.
- Configuración.
- Procesamiento.
- Integraciones externas.
- Estado de operaciones.

12. Organización del proyecto
Propongo esta estructura de carpetas:
whatsapp-payment-bot/
│
├── app/
│   ├── main.py
│   │
│   ├── api/
│   │   ├── whatsapp.py
│   │   ├── health.py
│   │   └── admin.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   ├── security.py
│   │   ├── states.py
│   │   └── exceptions.py
│   │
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
│   │
│   ├── adapters/
│   │   ├── whatsapp/
│   │   ├── ocr/
│   │   ├── llm/
│   │   └── billing/
│   │
│   ├── models/
│   │   ├── contact.py
│   │   ├── conversation.py
│   │   ├── receipt.py
│   │   └── payment.py
│   │
│   ├── repositories/
│   │
│   └── workers/
│       └── processor.py
│
├── config/
│   ├── bot.json
│   ├── integration.json
│   └── extraction_schema.json
│
├── data/
│   ├── database/
│   ├── receipts/
│   └── temporary/
│
├── models/
│   └── gguf/
│
├── tests/
│   ├── fixtures/
│   ├── test_ocr.py
│   ├── test_classifier.py
│   ├── test_extraction.py
│   ├── test_duplicates.py
│   ├── test_invoice_api.py
│   └── test_payment_api.py
│
├── .env.example
├── requirements.txt
├── Dockerfile
└── README.md


La separación adapters/ es especialmente importante: permite sustituir el OCR, el LLM, WhatsApp o el proveedor de facturación sin reescribir los servicios principales.

13. Plan de desarrollo por etapas
Este es el orden de implementación que recomiendo.
Etapa 1. Infraestructura y configuración
Prioridad alta

- Preparar el backend.
- Configurar WhatsApp.
- Implementar recepción de webhooks.
- Crear configuración JSON.
- Implementar los adaptadores de API.
- Crear esquema inicial de base de datos.
Resultado: el sistema recibe mensajes y puede conectarse a un sistema de facturación de prueba.


Etapa 2. Recepción y procesamiento de documentos
- Descargar imágenes y PDF.
- Validar archivos.
- Implementar OCR.
- Guardar resultados.
- Implementar procesamiento asíncrono.
Resultado: el sistema recibe comprobantes y extrae su contenido.


Etapa 3. Clasificación e interpretación
- Implementar clasificador.
- Probar modelos locales.
- Implementar extracción estructurada.
- Validar JSON.
- Medir precisión y consumo de RAM.
Resultado: el sistema identifica comprobantes y obtiene sus datos.


Etapa 4. Validación financiera
- Identificar facturas.
- Consultar endpoint externo.
- Detectar duplicados.
- Comparar montos.
- Gestionar errores y aclaraciones.
Resultado: el sistema determina si un pago puede registrarse.


Etapa 5. Registro automatizado
- Implementar mapeo de payloads.
- Enviar solicitudes POST.
- Interpretar respuestas.
- Gestionar idempotencia.
- Confirmar registros.
Resultado: el bot registra pagos en el sistema externo.


Etapa 6. Conversaciones y recuperación
- Gestionar operaciones pendientes.
- Solicitar aclaraciones.
- Recuperar trabajos interrumpidos.
- Implementar respuestas automáticas.
- Añadir trazabilidad completa.
Resultado: el bot funciona de manera autónoma ante situaciones habituales y recuperables.


Etapa 7. Pruebas y optimización
- Pruebas con comprobantes reales.
- Pruebas de duplicados.
- Pruebas de concurrencia.
- Medición de memoria.
- Evaluación de modelos.
- Comparación local vs. RunOnWeb.
- Pruebas de recuperación y seguridad.
Resultado: una plantilla validada y preparada para nuevas instalaciones.


14. Criterios de aceptación
El proyecto no debería considerarse terminado simplemente porque el bot responde mensajes.

Debe superar pruebas funcionales.
Prueba	Resultado esperado
Recibir imagen	Archivo almacenado
Recibir PDF	Documento procesado
Enviar comprobante válido	Datos correctamente extraídos
Enviar imagen ilegible	Solicitar nueva imagen
Enviar mensaje que no es pago	No ejecutar OCR innecesariamente
Enviar comprobante repetido	Detectar duplicado
Factura inexistente	No registrar
Factura pagada	No registrar
Pago parcial	Validar saldo y reglas
API externa caída	Conservar operación pendiente
Timeout al registrar	Comprobar estado antes de repetir
Reiniciar servidor	Recuperar operaciones pendientes
Cambiar endpoint	No modificar el código principal
Cambiar estructura JSON	Adaptar mediante configuración
Cambiar OCR	No modificar la lógica financiera
Cambiar LLM	No modificar la lógica financiera


15. Decisiones y pendientes del proyecto
Aquí separo lo que considero establecido de lo que todavía no puedo dar por aprobado.
Elemento	Estado
Bot de registro de pagos por WhatsApp	Definido
Producto reutilizable como plantilla	Definido
Endpoint configurable de consulta	Definido
Endpoint configurable de registro	Definido
Ejemplo JSON de payload de registro	Definido
Prevención de pagos duplicados	Requisito
Hardware de 4 GB, CPU y sin GPU	Definido
Modelos gratuitos y locales	Restricción
OCR y clasificación separados	Arquitectura propuesta
Tesseract como OCR inicial	Por validar
Qwen2.5 1.5B como LLM	Por validar
RunOnWeb como alternativa híbrida	Por evaluar
FastAPI y SQLite	Propuesta
Configuración JSON definitiva	Pendiente
Proveedor de WhatsApp	Pendiente
Esquema definitivo de BD	Pendiente
Política de pagos parciales	Pendiente
Umbrales de confianza	Pendiente
Retención de documentos	Pendiente


16. Próximas decisiones que debemos cerrar
Hay cinco puntos que determinarán buena parte de la implementación.

1. Configuración de endpoints

Definir si la plantilla permitirá únicamente configurar URLs, métodos, headers y mapeos JSON, o también transformaciones y reglas particulares por integración.

Mi recomendación: mapeos configurables y transformaciones limitadas, sin permitir ejecutar código arbitrario desde la configuración.

2. Identificación de facturas

Definir cómo se obtiene el número de factura:
- Desde el propio comprobante.
- Desde el texto que acompaña al comprobante.
- Mediante una pregunta posterior al usuario.
- Mediante otros identificadores configurables.
No todos los comprobantes incluyen el número de factura.

3. Modelo local

Comparar Qwen2.5 1.5B, SmolLM2 1.7B y el clasificador ligero con una muestra real de comprobantes.

4. RunOnWeb

Obtener resultados concretos de OCR y Classify, sus condiciones de uso y su costo por operación para decidir si vale la pena delegar alguno de los procesos.

5. Política de aprobación

Definir qué operaciones pueden registrarse automáticamente y cuáles necesitan intervención humana. En particular, comprobantes ambiguos, referencias ausentes y discrepancias de monto.

17. Mi recomendación sobre el orden inmediato
No comenzaría desarrollando el LLM ni el OCR.

Primero construiría un esqueleto funcional que permita:
1. Recibir un mensaje de WhatsApp.
2. Recibir un comprobante.
3. Extraer información mediante un OCR intercambiable.
4. Normalizar los datos.
5. Consultar una factura mediante un endpoint configurable.
6. Registrar un pago mediante otro endpoint configurable.
7. Evitar duplicados.
8. Guardar toda la trazabilidad.
Después incorporaría la inteligencia artificial y compararía su rendimiento.

Esto permite probar la arquitectura financiera independientemente de la calidad de los modelos.

La decisión arquitectónica central: el LLM, el OCR y WhatsApp son componentes reemplazables. El núcleo del producto es el motor de procesamiento, validación, prevención de duplicados y registro mediante adaptadores configurables.

Ese es el elemento que convierte el proyecto en una plantilla reutilizable y no simplemente en un chatbot conectado a una API.

Nota sobre la reconstrucción: no tengo acceso a una búsqueda íntegra de todos los mensajes originales de los dos chats. He podido recuperar sus líneas principales y los requisitos explícitos, pero no los nombres exactos de todos los modelos previamente evaluados ni los resultados de la comparación anterior con RunOnWeb. Por eso he reconstruido esos apartados como propuestas verificables, sin atribuirles decisiones que no puedo confirmar.