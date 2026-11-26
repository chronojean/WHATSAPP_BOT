# Detalle por fase

Contenido: 0 Concepción · 1 Requisitos · 2 Riesgos · 3 Plan técnico · 4 Arquitectura · 5 Plan de entrega · 6 Construcción · 7 Verificación · 8 Despliegue · 9 Operación · 10 Mantenimiento

Lee solo la sección de la fase en curso. En nivel Mini, cada sección se reduce a 1–2 líneas dentro de `PROYECTO.md`.

---

## 0. Concepción
**Objetivo:** que el problema y el alcance queden por escrito antes de pensar en soluciones.
**Actividades:** volcar la idea del usuario; identificar usuarios y su problema; definir qué entra y qué NO entra; fijar principios y restricciones no negociables (presupuesto, plazo, plataformas, idioma, privacidad, hardware disponible); elegir nivel de rigor.
**Preguntas guía:** ¿Quién sufre el problema y cómo lo resuelve hoy? ¿Qué haría que este proyecto fuera un éxito, en una frase medible? ¿Qué NO se hará en la primera versión?
**Errores comunes:** describir la solución en vez del problema; alcance sin "fuera de alcance"; decidir tecnologías aquí (se decide en la fase 3; las preferencias del usuario se anotan como restricción o preferencia, no como decisión).

## 1. Requisitos 🔒
**Objetivo:** lista verificable de qué debe hacer y qué cualidades debe tener el sistema.
**Actividades:** derivar RF (qué hace) y RNF (rendimiento, seguridad, disponibilidad, accesibilidad, costo, mantenibilidad, privacidad, compatibilidad); escribir criterios de aceptación con forma "Dado / Cuando / Entonces" o medidas concretas; priorizar (debe/debería/podría); listar preguntas abiertas y cerrar las bloqueantes.
**Verificable significa** que dos personas distintas llegan al mismo veredicto. "Rápido" no lo es; "responde en menos de 2 s con 100 filas" sí.
**Errores comunes:** RNF ausentes (luego deciden toda la arquitectura); requisitos que son soluciones ("usar base de datos X"); todo es "debe".
**Con el .md de la idea:** mapea cada frase del documento a un ID; lo que no encaje en ninguno va a preguntas abiertas.
**Seguridad, accesibilidad e IA también son requisitos:** deja escrito qué datos personales se guardan y cuánto, qué roles acceden a qué, si la interfaz debe cumplir WCAG 2.2 AA (base de EN 301 549, exigible en la UE desde el 28-jun-2025) y, si hay modelos, los RIA: calidad evaluable, capacidad de decir "no sé", costo y latencia máximos, inyección de prompt.

## 2. Riesgos y viabilidad
**Objetivo:** descubrir pronto lo que puede tumbar el proyecto.
**Actividades:** registrar riesgos (técnicos, de datos, legales, de dependencias externas, de tiempo, de conocimiento) con probabilidad, impacto (alto/medio/bajo) y mitigación; listar supuestos; convertir las incógnitas técnicas altas en **spikes**: experimentos acotados en tiempo, descartables, con una pregunta concreta y una respuesta escrita.
**Errores comunes:** spike que termina siendo código de producción; riesgos genéricos ("puede fallar"); ignorar dependencias de terceros (APIs, cuotas, términos de uso, licencias, procedencia de los paquetes).

## 3. Plan técnico 🔒
Ver `plan-tecnico.md`. Entradas: RNF, restricciones y riesgos. Salida: matriz de decisión + ADRs.

## 4. Arquitectura y diseño 🔒
**Objetivo:** estructura suficiente para construir sin improvisar lo difícil de cambiar.
**Actividades:** diagrama de contexto (qué rodea al sistema) y de componentes con sus responsabilidades; modelo de datos; contratos de interfaces/API (entradas, salidas, errores); flujos críticos paso a paso; modelo de amenazas (activos, atacantes, mitigaciones; STRIDE como guía); manejo de errores, configuración y secretos.
**Tabla obligatoria:** requisito → componente que lo cumple. Un requisito sin componente es un hueco; un componente sin requisito es alcance sobrante.
**Errores comunes:** sobrediseño (microservicios para un script); diagramas sin decisiones; seguridad pospuesta.
**Proporción:** se fija solo lo costoso de revertir (datos, interfaces públicas, autenticación); el detalle de lo fácil de cambiar se difiere.
**Amenazas:** aquí se decide; en nivel Completo el desarrollo completo (STRIDE, actores, cadena de suministro, datos, condiciones excepcionales) va en `matriz-amenazas.md` y las mitigaciones que condicionan el diseño vuelven a esta tabla.

## 5. Plan de entrega
**Objetivo:** convertir el diseño en trabajo ejecutable en incrementos pequeños.
**Actividades:** definir el **incremento 1 como rebanada vertical** (esqueleto andante: toca todas las capas, hace una cosa real de punta a punta y ya es desplegable); partir el resto en incrementos que entreguen valor; backlog de tareas pequeñas (≤ medio día) con el requisito que cubren; Definition of Done; estrategia de pruebas por riesgo; matriz de trazabilidad requisito → tarea → prueba.
**Errores comunes:** incremento 1 que solo hace "la base de datos"; tareas sin criterio de terminado; pruebas "para después".

## 6. Construcción
**Actividades:** repositorio con historial desde el primer commit; ramas cortas; commits pequeños que citan la tarea; pruebas junto al código; revisión por alguien (o un agente) distinto de quien escribió; configuración y secretos fuera del código; no avanzar con la tarea anterior fallando.
**Registro:** repo, CI, secretos y revisión del incremento quedan en `06-construccion.md`.
**Regla:** si construir revela que el diseño no alcanza, vuelve a la fase 4 (regla de cambios hacia atrás); no improvises.

## 7. Verificación
**Actividades:** ejecutar las pruebas definidas; verificar cada criterio de aceptación contra el sistema corriendo, no contra el código; análisis estático y de dependencias vulnerables con **SBOM**; revisión de seguridad contra las amenazas de la fase 4 y la lista OWASP Top 10:2025 (A01–A10); accesibilidad WCAG 2.2 AA si hay interfaz; prueba de rendimiento solo si hay RNF de rendimiento; evals si hay modelos; prueba con usuario real si hay interfaz.
**Dónde queda:** todo el resultado va en `07-verificacion.md`, con la forma criterio → cómo se verificó → resultado → fecha → evidencia.
**Regla:** reporta lo que pasó y lo que falló, con evidencia. Un criterio no verificado se declara "sin verificar", nunca "pasa".

## 8. Despliegue 🔒
**Actividades:** pipeline automatizado (construir, probar, desplegar); al menos un entorno previo a producción; configuración por entorno; gestión de secretos; migraciones de datos reversibles o con respaldo; plan de rollback probado; lista de verificación posterior al despliegue.
**Errores comunes:** desplegar a mano; rollback nunca probado; producción sin respaldo previo.

## 9. Operación
**Actividades:** logs útiles (sin datos sensibles); métricas básicas (disponibilidad, errores, latencia, costo); alertas accionables; respaldos automáticos **con una restauración probada**; runbook con fallos conocidos y su solución; canal para que los usuarios reporten.
**En nivel Completo:** procedimientos, escalado y pruebas de rollback/restauración viven en `runbook.md`; las métricas en `metricas-dora.md`.

## 10. Mantenimiento y retiro
**Actividades:** registro de deuda técnica; revisión periódica de dependencias, versiones, licencias y **SBOM**; política de soporte; cómo se migran o exportan los datos si el sistema se retira; fecha de la próxima revisión.
