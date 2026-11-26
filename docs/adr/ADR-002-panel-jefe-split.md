# ADR-002: Panel del jefe en split (operativo en la APP, reportes en el sistema)

- **Estado:** aceptado
- **Fecha:** 2026-11-25
- **Requisitos que lo motivan:** previo a la fase 1; deriva de §9 y §12.4 del plan v9 (la cola de pendientes y el detalle del override van al plan técnico de la APP) y de §8.6 (la reversión manual vive en el sistema).

## Contexto

§24 del plan v8 dejaba la ubicación del panel del jefe "a decidir en arquitectura" y señalaba al sistema como candidato natural. Pero las piezas ya estaban repartidas: pendientes, overrides, sobrantes y escalados son decisiones que nacen en la APP, mientras la reversión se ejecuta en el sistema. Un solo panel en un solo sitio obligaba a mover una de las dos mitades.

## Decisión

**Split:** el panel **operativo** (cola de pendientes, overrides de ventana y cierre de ráfaga, sobrantes, escalados, aclaraciones post-OK) vive en la **APP** y consulta los endpoints del sistema para decidir con datos; el panel de **reportes** (estado de cuenta, historial, duplicados de serial, tasas) y la **reversión manual** viven en el **sistema** (§32).

## Alternativas descartadas

- **Todo en el sistema** — descartado: separa al jefe de la cola de pendientes y los overrides, que son estado de la APP; obligaría a sincronizar esa cola con el sistema en tiempo real.
- **Todo en la APP** — descartado: la reversión es del sistema (§8.6) y la APP no tiene por qué conocer su modelo de datos de facturación.

## Consecuencias

**Positivas:** un solo lugar para decidir el día a día; la reversión queda donde están los datos; cada pieza vive con su dueño.
**Negativ / costos:** el jefe usa dos interfaces; la APP necesita consumir endpoints de consulta para mostrar contexto al decidir (contrato que de todos modos existe).
**Cómo se revierte:** consolidar en un solo panel es posible, pero exige mover la cola de pendientes y los overrides fuera de la APP (alto).

