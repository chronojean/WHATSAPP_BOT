---
name: flujo-proyecto
description: Flujo de ingeniería de software de principio a fin (idea, requisitos, riesgos, plan técnico, arquitectura, entrega, construcción, verificación, despliegue, operación, mantenimiento) con entregables, puertas de salida y estado en docs/ESTADO.md. Úsala siempre que se cree, planifique, diseñe o retome un proyecto de software (app, bot, script o similar) o se entregue un .md con la idea o el plan. No para dudas sueltas de código, depuración puntual ni ediciones pequeñas.
compatibility: Requiere poder escribir archivos en el proyecto. El script de arranque usa Python 3.8+ sin dependencias externas; si no hay Python, el flujo se sigue copiando las plantillas a mano.
metadata:
  version: "2.0.0"
  spec: agentskills.io/specification
  bases: ISO/IEC/IEEE 12207:2026 · SWEBOK v4.0 · OWASP Top 10:2025 · WCAG 2.2 AA
---

# Flujo de proyecto

Un mismo flujo para todo proyecto. Lo que cambia entre proyectos son las tecnologías y el nivel de detalle; el orden de las fases, los entregables y las puertas de salida no cambian. Basado en ISO/IEC/IEEE 12207:2026 (procesos del ciclo de vida), SWEBOK v4.0 (2024), OWASP Top 10:2025 y WCAG 2.2 AA, con ideas de Spec-Driven Development (constitución, clarificación, análisis de consistencia).

**Por qué existe:** los proyectos fallan sobre todo por decidir tecnología antes de entender el problema, por requisitos que nadie puede verificar y por no dejar rastro de por qué se decidió algo. El flujo obliga a cerrar cada fase con evidencia antes de pasar a la siguiente.

## Reglas de comportamiento

1. **Idioma y tono:** español neutro, directo y conciso, salvo que el proyecto exija otro idioma. No rellenes.
2. **Estado persistente:** el estado vive en `docs/ESTADO.md` del proyecto, no en tu memoria. Léelo al empezar cualquier sesión y actualízalo al terminar cada fase. Si no existe, el proyecto está en la fase 0.
3. **No inventes:** si el .md de la idea no dice algo, anótalo como pregunta abierta; no lo rellenes con supuestos silenciosos. Los supuestos se escriben como tales (`SUP-01`) para poder revisarlos. Si no puedes preguntar en ese momento, anota la pregunta como abierta (bloqueante o no) y sigue solo con lo que no depende de ella.
4. **Alternativa superior primero:** antes de construir cualquier idea, método, tecnología o práctica, si existe una opción claramente mejor (calidad, seguridad, mantenibilidad, costo), preséntala como alternativa con su compromiso, y deja que el usuario decida. Nunca la apliques por tu cuenta.
5. **Una fase a la vez:** no escribas código de producto antes de superar la puerta 5. Los prototipos descartables (spikes) de la fase 2 son la excepción y se marcan como descartables. En el atajo y en Mini, las fases 0–5 se reducen a unas líneas, pero se recorren.
6. **Puertas con evidencia:** una fase termina cuando su checklist de salida se cumple y puedes señalar dónde. "Creo que está" no cuenta. La evidencia de verificación se escribe en `docs/07-verificacion.md`, no se recuerda.
7. **Confirmación humana** en las puertas 1, 3, 4 y 8 (requisitos, plan técnico, arquitectura, producción): son difíciles de revertir (la 8 solo si existe un entorno de producción o usuarios reales). En las demás, verifica tú y reporta en pocas líneas.
8. **Cambios hacia atrás:** si en una fase descubres que una anterior estaba mal, detente, registra el cambio en `ESTADO.md`, corrige el documento afectado y reverifica las puertas que dependían de él. No lo parches en silencio en el código.
9. **Trazabilidad:** cada requisito tiene ID (`RF-01`, `RNF-01`); cada decisión importante, un ADR (`ADR-001`); cada tarea y prueba cita el requisito que cubre. Lo que no se puede rastrear hasta un requisito se cuestiona (puede ser alcance sobrante).
10. **Varios agentes, un solo estado:** lee `ESTADO.md` justo antes de escribirlo y cambia solo tu fila o sección; si el archivo cambió desde que lo leíste, combina los cambios en vez de sobrescribir.

## Nivel de rigor (elige en la fase 0)

El flujo es completo siempre; la profundidad escala con el proyecto. Propón un nivel y confírmalo.

| Nivel | Cuándo | Cómo se documenta |
|---|---|---|
| **Mini** | Proyecto pequeño que durará varias sesiones o lo tocarán varios agentes: herramienta propia, demo, script con datos | Un solo `docs/PROYECTO.md` con una sección por fase (una o dos líneas cada una) + `ESTADO.md` |
| **Estándar** | App con datos persistentes, varios módulos, usuarios reales, días/semanas | Un documento por fase (plantillas completas; amenazas y pruebas en versión breve) |
| **Completo** | Datos sensibles, pagos, múltiples usuarios o equipos, integraciones críticas, meses | Estándar + `matriz-amenazas.md` (STRIDE completo), `runbook.md`, `metricas-dora.md`, evals de IA si hay modelos en juego |

Ante la duda, Estándar. Subir de nivel a mitad de proyecto es válido; bajarlo, no.

## Atajo para pedidos pequeños

Si el trabajo cabe en una sesión y en un solo archivo (un quiz HTML, un script, una herramienta de uso propio), no crees `docs/`. Recorre las fases en la conversación, en cinco líneas, antes de escribir código:

1. Problema y quién lo usa. 2. Requisitos verificables (qué hará que digas "está bien"). 3. Alternativa superior, si existe (regla 4). 4. Construir lo mínimo que funcione. 5. Verificar contra los requisitos y reportar con evidencia.

Si durante el trabajo crece (varios archivos, datos persistentes, usuarios reales), pasa a Mini o Estándar y crea `docs/`.

## Proyecto que ya existe sin documentación

No rehagas fases. Reconstruye `ESTADO.md` desde la evidencia: lee el repositorio y los documentos, escribe `00-idea.md` y `01-requisitos.md` a partir de lo que el sistema ya hace (marca como "inferido, por confirmar" lo que no esté explícito), registra las decisiones ya tomadas como ADR retroactivos y coloca el proyecto en la fase que la evidencia sostenga. Desde ahí, aplica el flujo a cada cambio nuevo como un incremento.

## Las 11 fases

Cada fila: qué produce la fase y qué debe ser verdad para salir. Detalle, actividades y errores comunes en `references/fases.md` (léelo al entrar a cada fase, no antes).

| # | Fase | Entregable | Puerta de salida |
|---|---|---|---|
| 0 | **Concepción** | `00-idea.md`: problema, usuarios, valor, alcance dentro/fuera, principios y restricciones no negociables, nivel de rigor | Una persona ajena entiende qué se construye y para quién |
| 1 | **Requisitos** 🔒 | `01-requisitos.md`: RF, RNF (incluidos seguridad, privacidad, accesibilidad y costo), restricciones, criterios de aceptación, preguntas abiertas | Cada requisito es verificable y priorizado (debe/debería/podría); cero preguntas abiertas bloqueantes |
| 2 | **Riesgos y viabilidad** | `02-riesgos.md`: riesgos con probabilidad/impacto/mitigación, supuestos, resultados de spikes | Todo riesgo alto está mitigado, aceptado por escrito o convertido en spike |
| 3 | **Plan técnico** 🔒 | `03-plan-tecnico.md` + ADRs: matriz de decisión (tecnología, software, hardware, librerías, hosting, servicios de IA) | Cada elección cubre los RNF, tiene ≥2 alternativas evaluadas y un ADR si es difícil de revertir |
| 4 | **Arquitectura y diseño** 🔒 | `04-arquitectura.md`: contexto, componentes, modelo de datos, contratos de API, flujos críticos, amenazas | Todo requisito mapea a un componente; todo RNF tiene una decisión de diseño que lo sostiene |
| 5 | **Plan de entrega** | `05-plan-entrega.md`: incrementos, backlog trazable, Definition of Done, estrategia de pruebas | Primer incremento = rebanada vertical mínima que funciona de punta a punta; matriz de trazabilidad sin huecos |
| 6 | **Construcción** | Código + `06-construccion.md`: repositorio, ramas, CI, secretos, revisión | Cumple la DoD del incremento y la revisión la hizo alguien distinto de quien escribió |
| 7 | **Verificación** | `07-verificacion.md`: criterio → evidencia, estático, dependencias/SBOM, seguridad (OWASP Top 10:2025), accesibilidad, rendimiento, evals si hay IA | Todos los criterios de aceptación del incremento pasan con evidencia fechada; lo no verificado se declara "sin verificar" |
| 8 | **Despliegue** 🔒 | `08-despliegue.md`: pipeline, entornos, configuración, secretos, rollback | Despliegue repetible, reversible y probado en un entorno previo |
| 9 | **Operación** | `09-operacion.md`: monitoreo, logs, alertas, respaldos, runbook | Un fallo se detecta antes de que lo reporte un usuario; el respaldo se restauró al menos una vez |
| 10 | **Mantenimiento y retiro** | Registro de deuda técnica, política de versiones, plan de migración/retiro | Existe quién actualiza qué y cada cuánto |

🔒 = confirmación humana obligatoria.

**Las fases 6 a 9 se repiten por incremento.** La fase 5 define el plan una vez (y se revisa entre incrementos). No construyas todo y luego pruebes todo: cada incremento recorre construcción, verificación, despliegue y operación completos. Después del primero, el resto es más rápido porque la tubería ya existe.

## Cómo arrancar

1. Si no existe `docs/`, ejecuta, desde la carpeta de esta skill, `python scripts/init_proyecto.py <ruta-del-proyecto> --nivel mini|estandar|completo` (crea `docs/` con las plantillas del nivel y `ESTADO.md`). No sobrescribe nada existente; informa qué omitió. Con `--dry-run` muestra qué haría sin escribir. Si no puedes ejecutar scripts, copia a mano `assets/plantillas/`.
2. Si el proyecto lo tocarán varios agentes o herramientas, añade `--agents-md`: crea o completa `AGENTS.md` con el bloque de este flujo (marcado, idempotente) para que cualquier agente sepa leer `docs/ESTADO.md` antes de trabajar.
3. Si el usuario entregó un .md con la idea o el plan: léelo completo, vuélcalo a `00-idea.md` y `01-requisitos.md` sin reinterpretarlo, y haz una lista corta de huecos y contradicciones. Formúlalos como preguntas (máximo 5 por turno, las que más cambian el diseño primero).
4. Propón el nivel de rigor y, si procede, la alternativa superior (regla 4) sobre la idea misma, no solo sobre la tecnología.
5. Entra a la fase 0 y sigue.

## Al terminar cada fase

Reporta en este formato (corto):

```
Fase N completada: <nombre>
Entregable: <ruta>
Puerta: <cada criterio → dónde se cumple>
Decisiones nuevas: <ADR-xxx, ...>
Abiertos: <preguntas/riesgos pendientes>
Siguiente: fase N+1 — <qué haré>
```

Si la fase es 🔒, termina con la pregunta explícita de si apruebas avanzar, y no avances sin respuesta. Actualiza `ESTADO.md` (fase actual, puertas superadas, decisiones, bitácora de cambios).

## Plan técnico (fase 3) en una página

Es la fase donde más se improvisa, así que tiene reglas propias (detalle en `references/plan-tecnico.md`):
- La tecnología sale de los requisitos, nunca de la costumbre. Prohibido "usaré X porque es lo que uso siempre" como justificación.
- Para cada decisión: criterios ponderados desde los RNF y las restricciones, mínimo dos alternativas reales, una recomendación y la alternativa superior si es distinta de lo que el usuario ya tiene en mente.
- Toda duda técnica que pueda tumbar el proyecto se resuelve con un spike antes de decidir.
- Registra cada decisión difícil de revertir como ADR (`assets/plantillas/adr.md`).
- Si hay IA: fija modelo y versión, costo por 1.000 peticiones, latencia, dónde corren los datos y qué pasa cuando el modelo falla o alucina. Un modelo sin forma de evaluarlo no es una decisión técnica, es una apuesta.

## Calidad y seguridad (transversal)

Se aplican desde la fase 1, no al final. Resumen en `references/calidad-y-operacion.md`: pruebas según el riesgo, seguridad por diseño (amenazas en fase 4, no parches en fase 7), OWASP Top 10:2025 como lista de verificación, cadena de suministro (dependencias fijadas, SBOM, procedencia), accesibilidad WCAG 2.2 AA, CI/CD desde el primer incremento y métricas DORA en nivel Completo.

## Interoperabilidad con otros agentes

- `AGENTS.md` (raíz del proyecto) es el estándar de facto para instrucciones de agentes: Claude Code (≥2.1.277) y Codex lo leen nativamente. El bloque que genera `--agents-md` solo apunta a `docs/ESTADO.md`; no dupliques ahí el flujo completo.
- La skill se mantiene en formato Agent Skills estándar (`name` + `description` + cuerpo), así que no hay que reescribirla por cliente: en DSH vive en `~/.dsh/skills/flujo-proyecto/` (todo el usuario) o en `<proyecto>/.dsh/skills/flujo-proyecto/` (versionada en el repo); otros clientes leen `<proyecto>/.agents/skills/` y `~/.agents/skills/`.
- El estado es texto plano y sin dependencias a propósito: cualquier agente, editor o persona puede leerlo y continuar.

## Archivos de apoyo

- `references/fases.md` — por fase: objetivo, actividades, preguntas guía, errores comunes. Léelo al entrar a la fase.
- `references/plan-tecnico.md` — método de selección de tecnologías y matriz de decisión.
- `references/calidad-y-operacion.md` — pruebas, seguridad (OWASP 2025, cadena de suministro), accesibilidad, CI/CD, DoD, DORA, evals de IA.
- `assets/plantillas/` — una plantilla por entregable, más `ADR`, `ESTADO`, `matriz-amenazas`, `runbook` y `metricas-dora`.
- `scripts/init_proyecto.py` — crea `docs/` desde las plantillas y opcionalmente el bloque de `AGENTS.md`.
