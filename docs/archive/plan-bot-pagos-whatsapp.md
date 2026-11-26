# Plan — Bot de pagos en un grupo de WhatsApp

> **Estado:** borrador para debate. No aprobado, no implementado.
> **Fecha:** 24 de noviembre de 2026.
> **Sistema destino:** Pickle / Benjamin Academy (Express + SPA vanilla + PostgreSQL/Neon + Vercel + Cloudflare R2).
> **Objetivo de este documento:** sintetizar las peticiones y el plan actual para que otro LLM lo critique y proponga mejoras.

---

## 1. Peticiones del usuario (síntesis)

1. Un **bot dentro de un grupo de WhatsApp**.
2. Su única función es **leer el chat**: cada mensaje nuevo lo inspecciona un agente.
3. El agente decide **si el mensaje es un pago o no**.
4. Si es un pago, **verifica los datos**: quién paga, monto, efectivo/transferencia, banco, referencia, etc.
5. Lo **registra en el sistema** usando un **MCP** que recibe la información del agente logueado, porque el bot tendrá **sus propias credenciales de acceso**.
6. Comprueba que:
   - **0.** No es un pago duplicado.
   - **1.** Se registró el pago satisfactoriamente.
   - **2.** Marca en el chat del grupo, de alguna manera, **“registrado”**.
7. Quiere **Baileys** para WhatsApp.
8. Quiere usar **runonweb.ai** donde sea necesario, en particular su **modelo OCR** porque ya lo probó, le gustó y confía en su desarrollador/mantenedor. **No** quiere usar runonweb para todo.
9. Primero un **plan general** para debatir; después, si se aprueba, el **plan técnico**.

### Peticiones textuales (referencia)

> “Necesito un bot que esté en un grupo de whatsapp, su única función será leer el chat, cada mensaje nuevo, será inspeccionado por el agente, decidirá si es un pago o no. Si es un pago verificará los datos del pago, quién es, monto, efectivo, transferencia, banco, referencia, etc. Y lo registrará en el sistema usando un mcp que recibe la información del agente logueado (porque tendrá sus propias credenciales de acceso). Comprobará que: 0. No es un pago duplicado 1. Se registró el pago en el sistema satisfactoriamente 2. Marcará en el chat del grupo de alguna manera con ‘registrado’.”

> “quiero usar las herramientas de runonweb.ai que sean necesarias. aparte de esto creo que quiero baileys”

> “no es que quiera usar runonweb al 100% solo que ya probé su modelo OCR y me gustó, del mismo modo, confío plenamente en su developer y maintainer. Por eso lo quiero.”

---

## 2. Decisiones ya tomadas

| Decisión | Estado |
|---|---|
| Leer el grupo existente | Sí, con **Baileys** y un número dedicado |
| Motor de OCR | **runonweb/ocr** (PP-OCRv6 de PaddleOCR), como pieza de OCR, no como plataforma completa |
| runonweb para todo | No. Solo los módulos que aporten; el OCR es el principal |
| Registro | Vía **MCP** con credenciales propias del bot |
| Automatización total desde el día 1 | No. Primero sombra y aprobación humana; después auto-registro acotado |
| Orden del trabajo | Plan general → aprobación → plan técnico |

---

## 3. Restricciones que condicionan el diseño

### 3.1 WhatsApp: la API oficial no puede leer el grupo existente

- La **Groups API** oficial permite **crear** grupos propios, por invitación, con **máximo 8 participantes**, y requiere **Official Business Account (OBA)**.
- No existe endpoint para **unirse** a un grupo creado por usuarios normales ni para aceptar una invitación.
- Las cuentas de Cloud API no pueden ser agregadas a grupos de consumidores.
- Por eso, para un grupo existente con más de 8 personas, la única vía práctica es **Baileys** (no oficial).
- Riesgo: **baneo del número**. No hay garantía; hay que usar un número dedicado, no la línea principal del colegio.

Referencias:
- [Meta — Groups API](https://developers.facebook.com/documentation/business-messaging/whatsapp/groups)
- [The API That Cannot Join a Group (2026)](https://github.com/openonion/connectonion/blob/692cd360f8f59806ca3d8fa74db224d9c488c470/docs/blog/2026-09-15-the-api-that-cannot-join-a-group.md)
- [Tyxter — grupos no personales](https://tyxter.com/docs/ai/docs/groups/not-personal-whatsapp-groups)

### 3.2 Baileys

- Es una implementación no oficial del protocolo de WhatsApp Web multidispositivo.
- Requiere **Node.js 20+**; el proyecto usa Node 24.
- Permite grupos, lectura de mensajes, descarga de media, reacciones y respuestas.
- Requiere un **proceso persistente** (VPS/container), no sirve Vercel serverless.
- Riesgo de ban y de rupturas por cambios de WhatsApp.

Referencias:
- [Baileys — instalación](https://baileys.wiki/installation)
- [WhiskeySockets/Baileys](https://github.com/WhiskeySockets/Baileys)
- [Riesgo de ban](https://squarecloud.app/en/learning/bots/whatsapp-bot-banned)

### 3.3 runonweb.ai

- Es un SDK para **navegador** (WebGPU/WASM), no un runtime de servidor.
- El módulo `ocr` usa **PP-OCRv6** de PaddleOCR, con variantes tiny/small/medium (6/31/139 MB), licencia Apache-2.0.
- API: `read(imageFile, { size: 'tiny' | 'small' | 'medium' })` → `{ text, lines }`.
- PaddleOCR soporta **español** (`es`).
- No hay un LLM general de chat en runonweb: para estructurar el texto del OCR hace falta una capa aparte (reglas + LLM de texto, o `classify` para preguntas cerradas).
- `stt` usa Whisper **tiny.en**: solo inglés; no sirve para notas de voz en español.
- `caption` (LFM2.5-VL-450M) sirve para describir, no para extraer montos con fiabilidad.

Referencias:
- [runonweb.ai](https://github.com/midudev/runonweb.ai)
- [Modelos y licencias](https://github.com/midudev/runonweb.ai/blob/main/MODELS.md)
- [PaddleOCR — idiomas](https://paddleocr.dev/languages)

### 3.4 MCP

- La especificación vigente es **2026-07-28**: stateless, sin handshake, identidad por petición y autorización HTTP.
- SDK TypeScript v2.
- Encaja con un servidor MCP interno detrás de bearer token.

Referencias:
- [MCP 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/basic/index)
- [TypeScript SDK](https://github.com/modelcontextprotocol/typescript-sdk)

---

## 4. Qué existe hoy en Pickle (contexto para el MCP)

- API Express con autenticación JWT (access + refresh) y roles `SuperAdmin`, `Administrador`, `Cajero`.
- `POST /api/v1/abonos` recibe:
  - `factura_id`
  - `monto`
  - `fecha_pago`
  - `metodo_pago`
  - `referencia`
  - `comprobante_nota`
  - `captura_comprobante` (URL en R2)
- `GET /api/v1/facturas/:id/abonos` devuelve los abonos de una factura.
- `GET /api/v1/estudiantes` y `GET /api/v1/facturas` permiten resolver estudiante/factura.
- `POST /api/v1/upload` sube el comprobante a R2.
- `Abono` no tiene hoy **idempotencia** ni un campo de **origen externo**.
- No existe un servidor MCP; habría que construirlo.
- Hay triggers de auditoría en `Abono` y `Factura`.
- `Estudiante.telefono` y `Representante.telefono` existen y pueden servir para mapear el número de WhatsApp.

**Implicación:** el MCP debe usar un usuario dedicado del bot (rol Cajero), no credenciales de una persona, y el registro debe ser idempotente.

---

## 5. Plan actual (v3)

### 5.1 Arquitectura

```
WhatsApp (Baileys, número dedicado)
        │  mensajes nuevos + imágenes/documentos
        ▼
Ingesta Node 24 en VPS
  · message_id, chat, remitente, texto, media, mensaje citado
        │
        ▼
Cola + Postgres (estado)  ·  R2 (comprobantes)
        │
        ▼
OCR worker (runonweb/ocr, Chromium headless)
        │  texto + líneas
        ▼
Estructuración
  · reglas/regex para monto, fecha, referencia, banco
  · LLM de texto para nombres/ambigüedad
  · opcional: runonweb/classify para preguntas cerradas
        │
        ▼
Resolver estudiante/factura + dedupe
        │
        ▼
Política de confianza / revisión humana
        │
        ▼
MCP (credenciales del bot)
  · subir comprobante
  · registrar_abono (idempotencia)
  · verificar lectura de vuelta
        │
        ▼
Baileys marca ✅ / responde
        │
        ▼
Auditoría + monitoreo
```

### 5.2 Integración de runonweb/ocr

La idea es usar exactamente el paquete de runonweb, pero en un proceso automatizado. Escalera de integración:

1. **Spike Node:** probar `runonweb/ocr` en Node 24 con WASM/ONNX sin DOM. Si funciona, se elimina el navegador.
2. **Worker headless:** Chromium (Playwright) con una página local que importa `runonweb/ocr` y expone `POST /ocr` por HTTP interno.
3. **Fallback nativo:** el mismo modelo PP-OCRv6 con ONNX Runtime en el servidor, si el worker falla o no rinde.
4. **Consola de revisión:** la misma página de runonweb para que un humano revise comprobantes dudosos con OCR local.

Consideraciones del worker:
- Un solo navegador caliente; cola con concurrencia 1–2.
- Modelo `medium` (139 MB) o `small` (31 MB); cachear el perfil.
- WebGPU en headless no garantizado; WASM/CPU como respaldo.
- Límite de tiempo por imagen; healthcheck; reinicio automático.
- Aislado: sin credenciales, sin base de datos, solo recibe imagen y devuelve texto.
- PDFs: convertir a imagen antes del OCR.

### 5.3 Estructuración del texto OCR

runonweb/ocr devuelve texto, no campos. Para obtener los datos del pago:

- **Reglas/regex:** montos (`150.000`, `150k`, `$150.000`), fechas, referencias, nombres de bancos (Nequi, Daviplata, Bancolombia, Davivienda, etc.).
- **LLM de texto:** recibe el texto del OCR + el mensaje + contexto; devuelve JSON con confianza por campo. No necesita ver la imagen.
- **runonweb/classify (opcional):** preguntas cerradas (“¿es pago?”, “¿qué banco?”, “¿efectivo o transferencia?”) con probabilidad.
- **Validación determinista:** suma, saldo de la factura, formato de referencia, fecha, moneda.
- **Confianza calibrada:** si un campo crítico es dudoso, no se registra; se revisa.

### 5.4 Deduplicación

Por capas:

1. `message_id` único: si ya se procesó, no se vuelve a registrar.
2. Idempotencia en la base: `canal + chat_id + message_id + abono_id` único, o `Idempotency-Key`.
3. Búsqueda por `factura + monto + fecha + referencia`.
4. Hash de la imagen del comprobante.
5. Coincidencia difusa (mismo monto, fecha ±1 día, misma persona) → revisión.

### 5.5 Verificación y marcado

1. `POST /abonos` devuelve `abono_id`.
2. `GET /facturas/:id/abonos` y comparación de monto, fecha, referencia, factura.
3. Solo si coincide, se marca.
4. Si el POST dio timeout: buscar por idempotencia antes de reintentar.
5. Marcar con reacción ✅ (Baileys) y/o respuesta citando el mensaje.
6. Si falla: ⚠️/❌ y aviso a un canal privado de administración.

### 5.6 MCP

Herramientas propuestas:

- `buscar_estudiante(nombre | teléfono)` → candidatos.
- `listar_facturas(estudiante_id)` → facturas y saldos.
- `consultar_abonos(factura_id, referencia?, monto?, fecha?)`.
- `subir_comprobante(archivo)` → URL en R2.
- `registrar_abono(...)` con clave de idempotencia.
- `verificar_abono(abono_id)`.

Credenciales:

- Usuario dedicado `bot-pagos`, rol **Cajero**, sin permisos de borrado.
- El MCP guarda sus credenciales y refresca el JWT; el agente/LLM nunca las ve.
- El agente se autentica contra el MCP con un token de servicio.
- Auditoría de cada acción con el usuario del bot.

### 5.7 Flujo de un pago

1. Entra el mensaje; se guarda `message_id` y contexto.
2. Si hay imagen, se descarga y se envía al OCR worker.
3. El worker devuelve texto y líneas.
4. Reglas + LLM extraen monto, fecha, banco, referencia, medio, pagador.
5. Se cruza el teléfono con representantes/estudiantes; si hay ambigüedad, se pregunta.
6. Dedupe.
7. Se sube el comprobante y se registra por MCP.
8. Se lee de vuelta; solo si coincide se marca ✅.
9. Si falla o hay baja confianza: ⚠️ y cola de revisión; no se registra.

---

## 6. Fases

| Fase | Qué se hace | Criterio de salida |
|---|---|---|
| **0. Spike OCR** | Probar `runonweb/ocr` en Node; si no, Chromium headless; medir 50–100 comprobantes reales (foto y documento), tamaños tiny/small/medium | Precisión aceptable, tiempo y memoria medidos |
| **1. Baileys read-only** | Número dedicado, grupo de prueba, ingesta, media, sesión persistente | 1 semana estable |
| **2. Sombra** | OCR + estructuración + dedupe, sin escribir | Métricas de campos y falsos positivos |
| **3. MCP staging** | Registro y verificación en `mergin_sim`, aprobación humana | 100% de registros aprobados |
| **4. Piloto** | Un grupo, montos bajos, auto solo alta confianza | 0 duplicados, 0 registros erróneos |
| **5. Producción** | Monitoreo, alertas, respaldo de sesión, plan de ban | Operación estable |

---

## 7. Riesgos

| Riesgo | Impacto | Mitigación |
|---|---|---|
| Ban de WhatsApp por Baileys | Pérdida del número/sesión | Número dedicado, sin envíos masivos, respaldo, plan de reemplazo; riesgo aceptado por escrito |
| OCR deficiente en fotos comprimidas | Montos/referencias mal leídos | Pedir comprobantes como documento; modelo medium; validación; revisión humana |
| Worker headless frágil | Cortes del OCR | Fallback PaddleOCR/ONNX nativo; healthcheck; reinicio |
| Registro duplicado | Doble cobro/abono | Idempotencia en base + dedupe + verificación |
| Estudiante/factura equivocados | Pago mal aplicado | Mapeo teléfono→representante, resolución por nombre, revisión en ambigüedad |
| Fraude/comprobante falso | Pérdida financiera | Límites, conciliación, revisión, no confiar solo en la imagen |
| Prompt injection desde el chat | Acciones no deseadas | El contenido es dato, no instrucción; herramientas validadas; sin SQL libre |
| Privacidad (datos de pagos) | Incumplimiento | Consentimiento, minimización, cifrado, retención, Ley 1581 |
| Notas de voz en español | No se transcriben con `stt` tiny.en | Whisper multilingüe en servidor o dejar fuera de alcance |

---

## 8. Decisiones abiertas

1. **Tamaño del OCR:** `medium` (139 MB, más preciso) vs `small` (31 MB, más rápido).
2. **PDFs:** ¿entran? Si sí, definir conversión a imagen.
3. **Notas de voz:** ¿entran? Si sí, runonweb `stt` no sirve para español.
4. **LLM de estructuración:** local (Qwen3-4B/8B) o API; solo ve texto, no imagen.
5. **Auto-registro:** primero aprobación humana; después auto solo alta confianza y monto bajo.
6. **Efectivo y moneda:** COP/Bs/USD; efectivo sin banco/referencia.
7. **Cambios de esquema/API** para idempotencia y origen externo: ¿autorizados?
8. **Alcance:** ¿solo registrar pagos, o también consultar deudas/estado de cuenta? (Se recomienda lo primero.)
9. **Grupo:** ¿es indispensable el grupo actual? ¿Cuántos miembros? ¿Se puede migrar a un grupo oficial ≤8 o a un número 1:1?

---

## 9. Preguntas para el otro LLM

1. ¿Es razonable usar `runonweb/ocr` en un worker headless, o conviene ejecutar el mismo modelo PaddleOCR con ONNX Runtime en el servidor?
2. ¿Cómo estructuraríais el texto OCR en campos con la menor tasa de error posible? ¿Reglas + LLM, VLM, o híbrido?
3. ¿Qué modelo de texto local/API recomendáis para estructurar comprobantes bancarios en español?
4. ¿Cómo garantizar idempotencia y verificación de extremo a extremo sin duplicar pagos?
5. ¿Cómo resolver la identidad del pagador (teléfono → representante/estudiante) con múltiples hijos o números desconocidos?
6. ¿Qué política de confianza y revisión humana recomiendan para no registrar falsos positivos?
7. ¿Cómo mitigar el riesgo de ban de Baileys y qué plan de contingencia es razonable?
8. ¿Qué riesgos de privacidad/legales hay que cubrir antes del piloto?
9. ¿Conviene un grupo oficial nuevo (≤8) en paralelo, o solo Baileys?
10. ¿Qué métricas y pruebas harían falta antes de pasar a auto-registro?

---

## 10. Referencias

- WhatsApp Groups API: <https://developers.facebook.com/documentation/business-messaging/whatsapp/groups>
- Groups API pricing: <https://developers.facebook.com/documentation/business-messaging/whatsapp/groups/pricing>
- “The API That Cannot Join a Group”: <https://github.com/openonion/connectonion/blob/692cd360f8f59806ca3d8fa74db224d9c488c470/docs/blog/2026-09-15-the-api-that-cannot-join-a-group.md>
- Tyxter, grupos no personales: <https://tyxter.com/docs/ai/docs/groups/not-personal-whatsapp-groups>
- Cómo conectar un agente a un grupo: <https://meirlabs.com/articles/how-to-connect-an-ai-agent-to-a-whatsapp-group>
- runonweb.ai: <https://github.com/midudev/runonweb.ai>
- runonweb — modelos y licencias: <https://github.com/midudev/runonweb.ai/blob/main/MODELS.md>
- runonweb — README del paquete: <https://github.com/midudev/runonweb.ai/blob/main/packages/runonweb/README.md>
- PaddleOCR — idiomas: <https://paddleocr.dev/languages>
- MCP 2026-07-28: <https://modelcontextprotocol.io/specification/2026-07-28/basic/index>
- MCP TypeScript SDK: <https://github.com/modelcontextprotocol/typescript-sdk>
- Baileys: <https://baileys.wiki/installation> · <https://github.com/WhiskeySockets/Baileys>
- Riesgo de ban: <https://squarecloud.app/en/learning/bots/whatsapp-bot-banned>
- Qwen3-VL (alternativa VLM): <https://github.com/QwenLM/Qwen3-VL>
- Gemma 3 (alternativa VLM): <https://huggingface.co/google/gemma-3-27b-it>
