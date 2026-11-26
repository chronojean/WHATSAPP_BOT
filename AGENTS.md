# Bot de pagos por WhatsApp

Instrucciones para los agentes que trabajen en este repositorio.

Este repositorio contiene **dos softwares separados** que se comunican por API:

- `docs/plan-bot-pagos-whatsapp-10.md` — la APP (bot de WhatsApp): flujo, marcas, trust, panel operativo.
- `docs/System-10.md` — el sistema externo de facturación y pagos: endpoints, persistencia, reportes.
- Índice: `docs/README.md`. Vista del estado: `tablero-flujo-bot-pagos-whatsapp.html`.

<!-- flujo-proyecto:inicio -->
## Flujo de proyecto (`flujo-proyecto`)

Este proyecto se gobierna con el flujo `flujo-proyecto` (11 fases, 0-10) y su estado vive en `docs/ESTADO.md`.

- Antes de trabajar: lee `docs/ESTADO.md` (fase actual, puertas, decisiones, siguiente paso).
- No escribas código de producto antes de la puerta 5; los spikes de la fase 2 son la excepción y se marcan descartables.
- No cierres una fase sin evidencia escrita en su entregable; la verificación va en `docs/07-verificacion.md`.
- Si el proyecto ya tiene `docs/`, no lo rehagas: continúa desde `ESTADO.md` y actualízalo al terminar cada fase, cambiando solo tu sección.
- Toda decisión difícil de revertir se registra como ADR en `docs/adr/`.
<!-- flujo-proyecto:fin -->
