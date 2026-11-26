# 06 · Construcción (por incremento)

## Repositorio y ramas
<dónde vive el repositorio; ramas cortas; qué se protege y quién integra>

## Pipeline (CI)
| Etapa | Qué corre | Bloqueante | Dónde se ve |
|---|---|---|---|
| construir | | sí | |
| pruebas | | sí | |
| análisis estático | | sí | |
| dependencias (SCA) | | sí | |

## Secretos y configuración
<gestor de secretos por entorno; nada de claves en el repositorio ni en el historial de git>

## Revisión
<quién revisa, qué se mira, cómo se resuelve un desacuerdo>

## Bitácora de incrementos
| # | Alcance | Requisitos | Ramas / PR | Fecha | Estado |
|---|---|---|---|---|---|
| 1 | | | | | en curso |

## Puerta 6
- [ ] La DoD del incremento se cumple y es demostrable
- [ ] Las pruebas viven junto al código y están en verde
- [ ] Sin secretos, datos reales ni artefactos generados en el repositorio
- [ ] Revisión hecha por alguien distinto de quien escribió
- [ ] La evidencia de este incremento quedó en `07-verificacion.md`
