# 01 · Requisitos 🔒

## Requisitos funcionales
| ID | Requisito | Prioridad (debe/debería/podría) | Criterio de aceptación |
|---|---|---|---|
| RF-01 | | | Dado… cuando… entonces… |

## Requisitos no funcionales
| ID | Categoría | Requisito medible | Prioridad |
|---|---|---|---|
| RNF-01 | rendimiento | | |
| RNF-02 | accesibilidad | Los flujos críticos cumplen WCAG 2.2 AA | debería |
| RNF-03 | seguridad | | |
| RNF-04 | costo | | |
<!-- Revisar: rendimiento, seguridad (OWASP Top 10:2025), privacidad y retención de datos,
     disponibilidad, accesibilidad (WCAG 2.2 AA / EN 301 549), costo (incluido el costo por uso de IA),
     compatibilidad, mantenibilidad, observabilidad -->

## Requisitos de IA (solo si el sistema usa modelos)
| ID | Requisito | Cómo se verifica |
|---|---|---|
| RIA-01 | Calidad mínima por tipo de tarea (conjunto de casos de evaluación) | |
| RIA-02 | El modelo no inventa cuando no sabe: se le permite decir "no sé" | |
| RIA-03 | Costo y latencia máximos por 1.000 peticiones | |
| RIA-04 | Entradas del usuario no pueden alterar las reglas del sistema (inyección de prompt) | |

## Restricciones
- <heredadas de 00-idea.md>

## Supuestos
- SUP-01: <supuesto> — se revisará en: <fase>

## Preguntas abiertas
- [ ] <pregunta> — bloqueante: sí/no

## Puerta 1 (aprobación humana)
- [ ] Todo requisito es verificable y priorizado
- [ ] Sin preguntas bloqueantes abiertas
- [ ] Hay RNF (no solo RF), incluidos seguridad, privacidad y accesibilidad
- [ ] Si hay IA, existen RIA con forma de verificarlos (no "que responda bien")
- [ ] Aprobado por: <nombre/fecha>
