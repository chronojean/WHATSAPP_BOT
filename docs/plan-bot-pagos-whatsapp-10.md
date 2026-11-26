# APP — Bot de WhatsApp (plan consolidado) — v10

Este documento contiene el plan general del bot ya cerrado, más las directivas, plugins y decisiones de proyecto aprobadas después del cierre.

- **Parte 1 — Plan general (cerrado):** idéntico al `.md` original. No se modifica.
- **Parte 2 — Nuevas directivas para la APP:** decisiones aprobadas después del cierre.
- **Parte 3 — Plugins del bot:** funcionalidades adicionales instalables a voluntad (el **plugin C** de la Parte 6 es **obligatorio en la v1**).
- **Parte 4 — Decisiones de proyecto (25-nov-2026):** alcance, canal, remitentes, éxito, panel, infraestructura.
- **Parte 5 — Decisiones de la segunda ronda (25-nov-2026):** fuente de estado, nivel de rigor, retención, monedas y medios, panel del jefe, reversión, orden de contratos, modo sombra y suite §11.
- **Parte 6 — Compra/venta de divisas (Plugin C) (26-nov-2026):** alcance del cambio, dos piernas en la contabilidad, tasa efectiva, cuenta destino y timeout, cancelación, facturación por confianza, monedas y medios (refinamiento de §31), riesgos provisionales y suite ampliada (§38–§45).

---

## Parte 1 — Plan general (cerrado)

## Plan general — cierre consolidado

### Arquitectura general del bot de WhatsApp

```mermaid
flowchart TB
    WA["**WhatsApp**<br/>Grupos, mensajes, capturas, respuestas y reacciones"]

    subgraph APP["Aplicación independiente del bot"]
        direction TB

        subgraph MODULES[" "]
            direction LR
            IW["**Integración WhatsApp**<br/>Acceso y gestión de conversaciones"]
            MO["**Motor de operaciones**<br/>Reglas, confianza y decisiones"]
            LO["**LLM / OCR**<br/>Interpretación y extracción"]
            GP["**Gestión de pendientes**<br/>Intervención del jefe"]
        end

        DB["**Base de datos propia**<br/>Mensajes · Evidencias · Operaciones · Decisiones · Trazabilidad"]

        IW ~~~ MO
        LO ~~~ GP
        MODULES ~~~ DB
    end

    API["**API externa de facturación y pagos**<br/>Consulta de facturas y registro de operaciones"]

    WA <--> APP
    APP <--> API

    classDef whatsapp fill:#e9eefc,stroke:#e9eefc,color:#111827;
    classDef module fill:#edf1fa,stroke:#edf1fa,color:#111827;
    classDef database fill:#e4f5ef,stroke:#e4f5ef,color:#111827;
    classDef external fill:#e4f5ef,stroke:#e4f5ef,color:#111827;

    class WA whatsapp;
    class IW,MO,LO,GP module;
    class DB database;
    class API external;

    style APP fill:#ffffff,stroke:#3978f6,stroke-width:1.5px,color:#111827;
    style MODULES fill:transparent,stroke:transparent;
```
 
<!-- DIAGRAMA 1 · Mapa general -->
**Diagrama 1 — Mapa general del plan.**
 
```mermaid
mindmap
  root((Plan general))
    Flujo de la ráfaga
    Apertura de ráfaga
    Marcas en el chat
    Estados de confianza
    Reparto y sobrante
    Aclaración de pagador
    Efectivo
    Confirmación y trazabilidad
    Escalado y override
    Resultados mixtos
    Resultados esperados
    Plan técnico pendiente
    Plan cerrado
```
<!-- /DIAGRAMA 1 -->
 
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
<!-- DIAGRAMA 2 · Flujo de la ráfaga -->
**Diagrama 2 — Flujo de la ráfaga.**
 
```mermaid
flowchart TD
  A["Mensaje entrante"] --> B["Se evalúa al instante: ruido, hint, detalle o evidencia"]
  B --> C{"¿La operación ya tiene pagador, monto y medio?"}
  C -->|Sí| R["Se procede"]
  C -->|No| W["Se espera 5 min (configurable)"]
  W --> W2{"¿El remitente completa la información?"}
  W2 -->|Sí| R
  W2 -->|No| P["Se pregunta al remitente"]
  P --> R
  R --> API["Se registra en la API"]
  API --> OK{"¿OK de la API?"}
  OK -->|Sí| CL["Se cierra la ráfaga: marca principal en el ancla y respuesta con ID"]
  OK -->|No| NO["No se marca; se consulta antes de reintentar"]
  B -.-> N["No se responde al remitente de inmediato"]
  CL --> NEW["Todo mensaje posterior se trata como ráfaga nueva o mensaje nuevo"]
  ESC["Caso escalado"] --> OUT["Fuera del contador de 5 min; lista de pendientes del jefe"]
```
<!-- /DIAGRAMA 2 -->
 
---
 
## 2. Reglas de apertura de ráfaga
 
| Caso                                                                                           | Comportamiento                                                             |
| ---------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------- |
| **Remitente distinto** (chat de grupo)                                                         | Se trata como **ráfaga nueva** y se pone en cola.                          |
| **Mismo remitente**, misma conversación o grupo, **más de 5 minutos** desde la ráfaga anterior | Se trata como **ráfaga nueva** y se pone en cola.                          |
| **Mismo remitente**, **dentro de los 5 minutos** de la ráfaga anterior                         | Se considera **parte de la ráfaga en curso**.                              |
| **Ráfaga ya cerrada por OK**                                                                   | Cualquier mensaje posterior abre **ráfaga nueva**, sin importar el tiempo. |
 
**Nota:** hay **un solo contador** de 5 minutos, configurable. Ese mismo contador rige la apertura de ráfaga y la espera antes de preguntar por información faltante.
 
<!-- DIAGRAMA 3 · Apertura de ráfaga -->
**Diagrama 3 — Apertura de ráfaga y el contador único.**
 
```mermaid
flowchart TD
  M["Mensaje entrante"] --> R{"¿Mismo remitente?"}
  R -->|No, chat de grupo| N["Ráfaga nueva, en cola"]
  R -->|Sí| C{"¿La ráfaga ya está cerrada por OK?"}
  C -->|Sí| N
  C -->|No| T{"¿Más de 5 min desde la ráfaga anterior, en la misma conversación o grupo?"}
  T -->|Sí| N
  T -->|No| A["Parte de la ráfaga en curso"]
  T -.->|Consulta| Q["Contador único: 5 min por defecto, configurable (también rige la espera por información faltante, sección 1)"]
```
<!-- /DIAGRAMA 3 -->
 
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
<!-- DIAGRAMA 4 · Marcas en el chat -->
**Diagrama 4 — Marcas en el chat y confirmación.**
 
```mermaid
sequenceDiagram
  autonumber
  participant R as Remitente
  participant W as WhatsApp
  participant M as Motor
  participant A as API
  M->>A: Registra la operación
  alt OK de la API
    A-->>M: OK
    M->>W: Marca principal en el ancla (✅, cita o etiqueta)
    M->>W: Marca menor en los relacionados
    M->>W: Respuesta con el ID de la transacción
  else API ambigua o timeout
    A-->>M: Sin OK
    Note over M,W: No se marca, se consulta antes de reintentar
  end
  Note over M,W: La marca principal solo se pone tras el OK<br/>La marca menor nunca es independiente
  Note over M: Dos operaciones en una ráfaga: dos anclas, dos marcas y dos IDs
```
<!-- /DIAGRAMA 4 -->
 
---
 
## 4. Estados de confianza
 
| Nombre                                      | Qué hace                                     | Efectivo             | Multi-factura                        | Sobrante                                                             |
| ------------------------------------------- | -------------------------------------------- | -------------------- | ------------------------------------ | -------------------------------------------------------------------- |
| **La secretaria en la sombra** (Zero trust) | Prepara expediente; no registra sin el jefe. | Escala al jefe.      | Escala con lista y propuesta.        | Escala al jefe.                                                      |
| **La secretaria resolutiva** (Trust)        | Registra si pasan reglas duras.              | Según configuración. | Reparte automáticamente y deja nota. | Configurable; **por defecto igual que Zero trust** (escala al jefe). |
 
**Reglas comunes:** reglas duras bloquean siempre; el LLM solo propone; el motor valida y ejecuta; nada se marca sin OK de la API.
 
<!-- DIAGRAMA 5 · Estados de confianza -->
**Diagrama 5 — Zero trust frente a Trust.**
 
```mermaid
flowchart TB
  M["Modo de confianza"] --> Z["Zero trust: la secretaria en la sombra"]
  M --> T["Trust: la secretaria resolutiva"]
  Z --> Z1["Efectivo: escala al jefe"]
  Z --> Z2["Multi-factura: escala con lista y propuesta"]
  Z --> Z3["Sobrante: escala al jefe"]
  T --> T1["Efectivo: según configuración (límite y reglas duras)"]
  T --> T2["Multi-factura: reparte y deja nota"]
  T --> T3["Sobrante: configurable; por defecto escala al jefe"]
  RD["Reglas duras"] --> RD2["Bloquean siempre"]
  LLM["LLM"] --> LLM2["Solo propone"]
  MOT["Motor"] --> MOT2["Valida y ejecuta"]
  MOT2 --> OK["Nada se marca sin OK de la API"]
```
<!-- /DIAGRAMA 5 -->
 
---
 
## 5. Reparto multi-factura y sobrante
 
### 5.1 Reparto (Trust)
 
1. Identifica al titular de la factura y ordena sus facturas vigentes (orden configurable).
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
<!-- DIAGRAMA 6 · Reparto y sobrante -->
**Diagrama 6 — Reparto multi-factura y sobrante.**
 
```mermaid
flowchart TD
  S["Pago recibido"] --> M{"¿Modo de confianza?"}
  M -->|Zero trust| Z["Escala con lista y propuesta"]
  M -->|Trust| I["Identifica al titular de la factura"]
  I --> O["Ordena sus facturas vigentes (orden configurable)"]
  O --> P["Paga la primera"]
  P --> Q{"¿El pendiente es menor que el pago?"}
  Q -->|Sí| N["Completa la factura y sigue con la siguiente"]
  Q -->|No| G["Deja nota del reparto en los pagos y en el chat"]
  N --> R{"¿Quedan facturas y monto?"}
  R -->|Sí| P
  R -->|No| G
  G --> SB{"¿Sobró monto?"}
  SB -->|No| FIN["Reparto completo"]
  SB -->|Sí| E2["Configurable; por defecto escala al jefe"]
  E2 --> J["El jefe decide: crédito a favor, devolución, otra factura u otra acción"]
  J --> G2["Nota del sobrante en pagos y en WhatsApp"]
```
<!-- /DIAGRAMA 6 -->
 
---
 
## 6. Aclaración de pagador
 
1. Si no se identifica al pagador, **no se registra**.
2. Se pregunta al remitente: “¿A nombre de quién es el pago? (titular de la factura)”.
3. La respuesta se asocia a la **operación pendiente**, no crea una nueva.
4. Si hay varios candidatos, se pregunta de nuevo con la lista.
5. Si no responde dentro de la ventana configurada, la operación queda pendiente y se avisa al jefe.
6. **La aclaración solo ocurre antes del OK.** Una operación ya registrada no se reabre por una aclaración del remitente.
<!-- DIAGRAMA 7 · Aclaración de pagador -->
**Diagrama 7 — Aclaración de pagador.**
 
```mermaid
flowchart TD
  P["Pago recibido"] --> Q{"¿Pagador identificado?"}
  Q -->|Sí| OK["Continúa la operación"]
  Q -->|No| N["No se registra"]
  N --> A["Pregunta: ¿A nombre de quién es el pago?"]
  A --> T{"¿Responde dentro de la ventana configurada?"}
  T -->|No| ESC["Queda pendiente y se avisa al jefe"]
  T -->|Sí| R["La respuesta se asocia a la operación pendiente"]
  R --> C{"¿Hay varios candidatos?"}
  C -->|Sí| A2["Se pregunta de nuevo con la lista"]
  A2 --> R
  C -->|No| OK
  OK --> REG["Operación registrada con OK; no se reabre por una aclaración"]
```
<!-- /DIAGRAMA 7 -->
 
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
<!-- DIAGRAMA 8 · Trazabilidad y corrección -->
**Diagrama 8 — Trazabilidad y corrección posterior.**
 
```mermaid
sequenceDiagram
  autonumber
  participant R as Remitente
  participant W as WhatsApp
  participant M as Motor
  participant D as Base de datos del motor
  participant A as API
  M->>D: Registra la traza completa
  Note over M,D: Mensajes, operaciones, evidencias, decisiones y pagos, con ID relacionado
  M->>A: Registra la operación
  A-->>M: OK
  M->>D: Transacción exitosa con su ID
  M->>W: Marca en el ancla y respuesta con el ID
  Note over W,M: Después: borra la ráfaga<br/>y envía "perdón, era esta la captura correcta"
  W->>M: Nueva evidencia o mensaje corregido
  M->>M: Escala al jefe con la referencia registrada y la referencia corregida
  Note over M,A: La API del bot no revierte, el jefe revierte manualmente en el sistema externo
```
<!-- /DIAGRAMA 8 -->
 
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
5. Detalle del contador único de 5 minutos (apertura de ráfaga y espera por información faltante).
6. Mecanismo de override del jefe (cómo lo ejerce, cómo se registra).
7. Cómo se detecta una corrección posterior a un OK (borrado + nuevo mensaje) y cómo se vincula con la transacción previa.
 
---
 
## 13. Estado del plan general
 
El plan general queda **cerrado** en sus decisiones de flujo, reglas, trust, marcas, escalado y resultados esperados. Lo que sigue es el **plan técnico**, que no se redacta en esta conversación.

---

## Parte 2 — Nuevas directivas para la APP (posteriores al cierre)

Estas directivas se suman al plan general. No reabren las decisiones ya cerradas en la Parte 1.

### 14. Modo de configuración por campo

- **Configurable por cada campo** del JSON de operación.
- **Estricto:** si un campo obligatorio está ambiguo o faltante, **se rechaza**.
- **Flexible:** si un campo obligatorio está ambiguo o faltante, **se solicita por chat** la información faltante o la aclaración.
- La directiva es de la APP, no del sistema externo.

### 15. Registro de flujo de caja / efectivo

- La APP registra el flujo de caja en efectivo y lo envía al sistema externo mediante el endpoint correspondiente.
- El envío se rige por lo ya definido en el plan general para efectivo (Zero trust / Trust) y por las reglas de marcas y trazabilidad.

### 16. Endpoints consumidos por la APP

- **Todos los endpoints que use la APP son configurables desde su JSON.**
- Los **contratos (rutas, métodos, payloads, auth, timeouts, retry)** pertenecen al **sistema externo**.
- La APP solo los declara y consume.

### 17. Serial del billete (frontera)

- El serial **no es una directiva base de la APP**.
- Se gestiona en el **plugin** correspondiente (Parte 3).
- El sistema externo **solo lo almacena e informa duplicados**.

---

## Parte 3 — Plugins del bot (instalables a voluntad)

> Los plugins A y B son **opcionales** (prioridad podría). El **Plugin C** (compra/venta de divisas, definido en la Parte 6 §38) es **obligatorio en la v1** — prioridad **debe**, decisión del 26-nov-2026.

Los plugins son funcionalidades adicionales que se instalan o no según se requiera. No forman parte del núcleo del plan general.

### Plugin A — Serial de billete en efectivo

- Define en su propio JSON de configuración la captura del serial.
- Define obligatoriedad por moneda (por defecto, **USD obligatorio**); ampliable a otras monedas.
- Realiza la extracción (OCR / LLM) y el envío al sistema externo.
- No decide reglas de duplicado: solo recibe la respuesta del sistema y la usa según lo ya definido para efectivo.

### Plugin B — Lector de grupo de WhatsApp de tasas por moneda

- Lee del grupo la tasa por moneda en **compra y venta**.
- Envía al sistema externo la **última tasa** detectada.
- El sistema guarda la última tasa enviada y la usa para consolidación.

---

## 18. Frontera APP / Sistema (resumen)

| Objetivo                                  | APP                  | Plugin         | Sistema                       |
| ----------------------------------------- | -------------------- | -------------- | ----------------------------- |
| Modo estricto/flexible por campo          | Dueño                | —              | —                             |
| Serial de billete                         | Consume config       | Dueño          | Almacena e informa duplicados |
| Flujo de caja / efectivo                  | Dispara registro     | —              | Persiste                      |
| Estado de cuenta en una moneda            | —                    | —              | Dueño                         |
| Tasas por moneda                          | —                    | Lector / envío | Guarda última tasa            |
| Saldo del titular (multi-factura, abonos) | Consulta y reparte   | —              | Dueño del cálculo             |
| Endpoints                                 | Configura en su JSON | —              | Dueño del contrato            |

---

## Parte 4 — Decisiones de proyecto (25-nov-2026)

Estas decisiones no cambian las Partes 1–3: fijan el alcance, el canal, los remitentes y el criterio de éxito del proyecto. Si alguna pareciera contradecir una decisión cerrada, gana la Parte 1; aquí solo se añade contexto de proyecto.

### 19. Alcance: dos sistemas propios

La APP y el sistema externo los construye el mismo equipo. Los contratos siguen siendo del sistema (§16) y se documentan como si fueran externos —versión, compatibilidad, cambios avisados— para que un cambio del sistema no rompa el bot en silencio.

### 20. Canal de WhatsApp

Cuenta personal con librería no oficial. El posible bloqueo del número se acepta como riesgo de proyecto; su mitigación se decide en la fase de riesgos, no aquí.

### 21. Remitentes

Cualquiera puede enviar capturas: un particular, un negocio o un grupo de negocios, en chat privado o de grupo. El remitente no es de confianza por defecto: nada se registra por confianza en quien escribe, solo por el OK de la API (§8).

### 22. Éxito de la versión 1

**80 %** de las capturas que llegan se registran sin intervención del jefe. Es una meta de arranque, revisable cuando haya datos reales.

### 23. Aclaraciones

Interpretan lo ya cerrado; no lo cambian.

- El contador de 5 minutos corre **desde el primer mensaje de la ráfaga** (§1, §2).
- Un **serial de billete repetido solo se informa**: puede ser el mismo billete que volvió al negocio. La APP no bloquea por duplicado.
- La **configuración** (endpoints, umbrales, límites, contador) la edita el **goduser**: una sola persona que gobierna APP y sistema.

### 24. Panel del jefe

Existe una interfaz para que el jefe decida pendientes, overrides y sobrantes. Su ubicación —APP o sistema— se decide en arquitectura; el sistema es el candidato natural, porque §8 ya sitúa ahí la reversión manual.

**Resuelto en §32 (Parte 5):** el panel operativo va en la APP y el de reportes con la reversión en el sistema.

### 25. Infraestructura

Servidor de 4 GB sin GPU, modelos gratuitos y locales. La comparación con OCR/Classify de RunOnWeb se resuelve en el plan técnico con evidencia verificada, no de memoria.

### 26. Lo que sigue cerrado

Nada de la Parte 1 se reabre por esta Parte 4. Los pendientes técnicos (§12 y `System-10.md` §7; recuento actualizado en la Parte 6 §44) se resuelven en las fases de riesgos, plan técnico y arquitectura.

---

## Parte 5 — Decisiones de la segunda ronda (25-nov-2026)

Decisiones tomadas en la revisión de consistencia entre este plan, `System-10.md`, `docs/README.md` y el tablero. **No reabren la Parte 1** ni sus decisiones de flujo, trust, marcas o escalado; complementan lo ya cerrado. Si alguna pareciera contradecir la Parte 1, gana la Parte 1.

### 27. Fuente de estado

- El estado del proyecto vive en **`docs/ESTADO.md`**, en texto plano: fase por parte, puertas, decisiones y siguiente paso.
- El tablero `tablero-flujo-bot-pagos-whatsapp.html` es **una vista** que se refleja desde `ESTADO.md` al cerrar cada fase; no es una fuente independiente.

### 28. Estado por parte

- Un solo tablero, con **una pista de fase por parte**: bot (APP) y sistema. Se ve de un vistazo quién bloquea a quién.
- Ambas partes comparten las 11 fases del flujo; cada una lleva su propio recorrido de puertas.

### 29. Nivel de rigor: estándar

- Un documento por fase, con amenazas y pruebas en versión breve. Sin matriz STRIDE completa, runbook ni métricas DORA (son del nivel Completo).
- La suite §11 y los simuladores de WhatsApp y API son **exigencia propia de este proyecto** (§36), no del nivel de rigor.

### 30. Retención de las capturas

- **Trazabilidad completa** (captura, mensaje, extracción, decisión e IDs relacionados) retenida **1 año** y consultable **solo por el goduser**, con borrado automático al vencimiento.
- Entra como requisito no funcional en la fase 1.

### 31. Monedas y medios de la v1

- La v1 entra con **varias monedas y todos los medios** de pago.
- El sistema consolida multi-moneda y multi-medio desde el inicio (`System-10.md` §9); el plugin de serial mantiene su obligatoriedad por moneda (USD por defecto, ampliable) y el lector de tasas es relevante desde el día 1.

### 32. Panel del jefe: operativo en la APP, reportes en el sistema

- **APP — panel operativo:** cola de pendientes, overrides (ventana de 5 minutos y cierre de ráfaga), sobrantes, escalados y aclaraciones post-OK; consulta los endpoints del sistema para decidir con datos. Es la pieza clave del jefe.
- **Sistema — panel de reportes:** estado de cuenta, historial de operaciones, duplicados de serial y tasas, más la reversión manual.
- Resuelve §24 sin reabrir la Parte 1: la reversión sigue en el sistema (§8.6).

### 33. Reversión: se decide en la APP, se ejecuta en el sistema

- Cuando el jefe decide revertir, el panel de la APP **registra la decisión** con quién, por qué y las referencias (transacción registrada y evidencia corregida), y deja la operación marcada.
- La **ejecución es manual en el sistema**, sin enlace automático entre paneles: el jefe abre el sistema por su cuenta.
- La API del bot sigue sin realizar reversiones ni correcciones (§8.6).

### 34. Orden de trabajo: paralelo con borrador de contratos v1

- Bot y sistema avanzan en **paralelo**, con un **borrador provisional** de contratos (rutas, payloads, auth, timeouts, códigos).
- El borrador se trata como provisional hasta que el plan técnico del sistema cierre los contratos definitivos; §16 sigue en pie: **el contrato es del sistema** y la APP solo lo declara y consume.

### 35. Arranque en modo sombra

- Las primeras semanas el bot **solo propone** (Zero trust puro) y el jefe decide; se mide la coincidencia y Trust se activa por tipo de operación cuando sea alta.
- Es una decisión de despliegue (fases 5 y 8); no cambia el flujo cerrado de la Parte 1.

### 36. La tabla §11 es la suite de aceptación

- Sus **17 filas** se convierten en casos **Dado / Cuando / Entonces** ejecutables, con WhatsApp y API simulados: los mismos simuladores que hacen falta para construir sin quemar el número real.
- **Regla:** cada fila implementada queda automatizada antes de dar un incremento por terminado. Al final, las 17 corren solas en cada cambio y su salida es la evidencia de la fase 7.

### 37. Supuestos

- **`SUP-01` — más de 200 capturas/día:** estimación del cliente; el número exacto lo reserva el cliente y el flujo es alto, puede ser mayor. Sirve como base de los RNF de volumen de la fase 1 y se confirma con datos reales cuando existan.

---

## Parte 6 — Compra/venta de divisas (Plugin C) (26-nov-2026)

Decisiones de la tercera ronda. **No reabren las Partes 1–5**: añaden alcance como plugin, bajo la misma regla de las Partes 4 y 5 — **si algo contradice la Parte 1, gana la Parte 1**.

> **Principio rector:** lo propuesto en esta parte es **provisional hasta consolidarse en la parte técnica** (fases 3 y 4), donde se escoge el software de WhatsApp, se cierran las fórmulas y se firman los contratos. Nada de aquí se trata como cerrado antes de esa consolidación.

### 38. Alcance del plugin C

- El plugin cierra una **compra/venta de divisas** entre el negocio y un cliente mediante **dos transacciones de dinero** (piernas): **entrada** (el cliente entrega una moneda al negocio) y **salida** (el negocio entrega otra moneda al cliente), enlazadas a un mismo **ID de operación** (§8.3).
- **Puede iniciarlo el cliente o el negocio**; en ambos casos hay **dos partes**: quién paga y quién recibe.
- No es el flujo habitual del bot (recibir pagos), así que va como **plugin** (unidad instalable, Parte 3), **pero con prioridad debe: es obligatorio en la v1** (decisión del 26-nov-2026); no es directiva base.
- **Ejemplo guía:** el cliente compra 15.000 VES → se factura 50.000 COP → el negocio entrega los VES y envía el detalle por WhatsApp → el cliente paga la captura de 50.000 COP → el pago se aplica a sus facturas pendientes por §5.1 (con dos facturas de 50.000 y un pago de 80.000: una queda pagada y 20.000 siguen pendientes en la otra).

### 39. Las dos piernas entran en la contabilidad

- **Ambos movimientos son reales y ambos se registran:** el **ingreso** de la moneda que entra (los 50.000 COP) y el **egreso** de la moneda que sale (los 15.000 VES).
- Cada pierna es **un movimiento propio en su moneda**, **enlazado al mismo ID de operación**, y **ambas alimentan estados de cuenta y reportes**.
- La pierna de salida se registra como **gasto** o como **pago de operación** (configurable), visible en los reportes del sistema.
- La **consolidación a la moneda de visualización** muestra las dos caras del cambio **sin contar el valor dos veces**; la fórmula exacta es **pendiente técnico** (`System-10.md` §7).
- **`SUP-02` — orden de las piernas:** el orden habitual es primero la **entrada** del cliente y después la **salida** del negocio. Si llega **invertido o simultáneo**, el caso **se escala al jefe**: no se decide solo.
- **Cierre de la operación:** el cambio **se cierra cuando las dos piernas están registradas**; la factura sigue su ciclo por separado (emitida → pagada o pendiente en cuentas por cobrar).

### 40. Tasa efectiva: tasa del grupo ± margen del cliente

- Hay **tasa de compra y tasa de venta por moneda** (Plugin B → `PUT /tasas/{moneda}`).
- Cada cliente guardado en el sistema tiene un **margen configurable por moneda y por lado** (compra/venta). **Tasa efectiva** = tasa más reciente del grupo **± margen**. Ejemplo: tasa de compra de bolívares (COP→VES) 3.6 con margen +0.2 → 3.8; con −0.2 → 3.4. *(Si el cliente aún no está registrado en el sistema, ver §42.)*
- **Sentido económico:** la casa de cambio **compra barato y vende caro**; el signo del margen se aplica según el negocio **venda o compre** al cliente. **La convención exacta por lado y la fórmula se documentan por escrito en el panel y en el plan técnico** (`System-10.md` §7) para que no haya ambigüedad con dinero.
- El margen lo fija el **jefe/goduser** por cliente; el bot no inventa tasas.

### 41. Cuenta destino, mensajes salientes y cancelación

- **La captura es la fuente de verdad de la transacción** (monto, moneda, referencia).
- **La cuenta destino de la salida sale del mensaje del cliente** ("quiero comprar 20.000 pesos, envíenlo a mi nequi yyyyyyy"), que puede ser su número, el de un familiar o cualquier cuenta. El **teléfono de WhatsApp es dato de contacto, no la cuenta**.
- **Nequi:** el número de cuenta (un celular) se guarda **como cuenta**, **separado** del teléfono de contacto: no se confunden ni se inventa el contacto.
- **Origen de los datos por defecto:** transacción → **captura**; cuenta destino → **mensaje de compra**; teléfono → **contacto de WhatsApp** (remitente si el mensaje es entrante, destinatario si es saliente).
- **Si falta la cuenta destino:** aplica la ventana de espera de §6 → el bot pregunta → tras un **timeout configurable** → **escala al jefe con una lista de cuentas sugeridas** (por moneda, ordenadas por frecuencia o recencia de uso, que el sistema consulta).
- **Mensajes salientes:** el bot procesa mensajes propios del negocio **solo dentro de este plugin** (comprobante de salida y detalle del cambio).
- **Cancelación:** el cliente puede **anular la compra antes del registro**; la ráfaga se anula **sin operación** (coherente con §8.1: nada se registra sin OK).

### 42. Facturación y confianza por cliente

- **El plugin emite la factura del cambio** (los 50.000 COP) mediante un **contrato nuevo del sistema** (p. ej. `POST /facturas`, TBD, con borrador v1 en paralelo — §34): la facturación sigue siendo **dueña del sistema**; el bot solo la **solicita y consume** (§16).
- **Trust:** si el cambio cumple las reglas duras, **el bot crea la factura** y el flujo cierra sin intervención. **Zero trust:** el cambio **se escala al jefe**; él aprueba y el bot procede.
- **Cliente sin registrar:** en **Trust** el bot **pide los datos faltantes por chat y da de alta al cliente por endpoint antes de registrar** la operación; en **Zero trust** **escala al jefe**, que autoriza el alta o la registra manualmente. Nunca se registra una operación con el cliente sin dar de alta.
- El **pago posterior entra por el flujo normal** (§5.1): la captura del cliente se reparte entre sus facturas pendientes.
- **Pago anterior a la factura:** si un pago del cambio llega **antes de emitirse la factura**, **se escala al jefe** siempre; nunca se aplica a ciegas.
- **Confianza por cliente:** atributo **decidido por el jefe y configurable**; permite facturar sin pago previo y operar de forma consecutiva. El sistema expone **cuentas por cobrar** para ver quién debe y cuánto.
- **Evidencia de la pierna de salida:** el **comprobante que el negocio envía por WhatsApp** al cliente. *Propuesta provisional: cómo se lee y se adjunta se consolida en la fase técnica al escoger el software.*

### 43. Monedas y medios de la v1 (refinamiento de §31)

- **Monedas: COP, USD y VES**, en **digital y efectivo**. La lista de §31 ("varias monedas") se **concreta** aquí; el catálogo sigue ampliable por configuración del goduser.
- **Medios: catálogo configurable** por el goduser: se pueden **agregar medios personalizados**; cada medio declara **sus campos** — p. ej. nombre completo, número de cuenta, número de referencia y monto; **cédula y teléfono, opcionales**. Los bancos distintos piden cosas distintas; la lista real llegará después y **el catálogo la absorbe sin tocar código**.
- Esta sección **refina §31**, no la reabre: multi-moneda y multi-medio desde la v1 siguen en pie (`System-10.md` §9.3).

### 44. Riesgos y pendientes nuevos del plugin

- **Riesgo clave — a debatir en la fase técnica al escoger el software:** leer los **mensajes propios** de la cuenta con una librería no oficial para usar el comprobante de salida como evidencia. *Provisional hasta consolidarse en la parte técnica.*
- **Riesgos para la fase 2:** egresos sin control (se mitigan con **límites por operación y por día**, configurables — requisito **RF-BOT-25**), **una pierna registrada y la otra no** (estado intermedio que debe poder consultarse y cerrarse) y **doble evidencia** (captura + comprobante saliente).
- **Pendientes técnicos nuevos** (se suman a §12 y `System-10.md` §7; total ahora **17**: §12 = 7, `System-10.md` §7 = 10): convención de cotización y fórmula del margen por lado; fórmula de consolidación de las dos piernas sin doble valor; tratamiento contable de la dirección en que el negocio **compra** divisas; catálogo real de bancos y campos por medio.

### 45. Suite ampliada (complementa §36)

- La suite automatizada pasa de **17 a 28 casos**: las **17 filas de §11** (CA-01–CA-17), más **CA-18–CA-20** (catálogo de medios, estricto/flexible y campos opcionales) y **CA-21–CA-28** (plugin C: núcleo, Zero trust, inicio por el negocio, alta de cliente y límites). Detalle en `docs/01-requisitos.md`.
- **ADR-005 no se modifica:** sus 17 filas siguen intactas. La **misma regla** aplica a los casos nuevos: automatizados antes de dar un incremento por terminado.
