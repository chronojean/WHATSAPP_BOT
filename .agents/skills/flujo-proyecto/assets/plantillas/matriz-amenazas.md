# Matriz de amenazas (nivel Completo)

Desarrolla el modelo STRIDE de `04-arquitectura.md`. Una amenaza sin mitigación ni aceptación escrita es un riesgo abierto, no una tarea pendiente.

## Activos
| ID | Activo | Por qué importa | Dónde vive |
|---|---|---|---|

Datos personales, credenciales, pagos, reputación, disponibilidad, propiedad intelectual.

## Actores y superficies de ataque
| Actor | Motivación / capacidad | Superficie (endpoint, panel, cola, CLI, dependencia) |
|---|---|---|

## Amenazas por STRIDE
| ID | Componente | Categoría (S/T/R/I/D/E) | Amenaza concreta | Mitigación | Requisito | Estado |
|---|---|---|---|---|---|---|

S = suplantación · T = manipulación · R = repudio · I = divulgación · D = denegación de servicio · E = elevación de privilegios.

## Cadena de suministro (OWASP A03:2025)
| Dependencia o servicio | Versión fijada | Origen verificado | Riesgo | Mitigación |
|---|---|---|---|---|

## Datos y privacidad
| Dato | Sensibilidad | Base legal / consentimiento | Retención | Cifrado en tránsito / reposo | Quién accede |
|---|---|---|---|---|---|

## Abuso y condiciones excepcionales (OWASP A10:2025)
| Escenario | Qué pasa hoy | Qué debería pasar | Control |
|---|---|---|---|

Fallos de dependencias, entradas límite, agotamiento de recursos, errores que filtran información, bucles de reintento, colas que se atascan.

## Riesgos aceptados
| ID | Amenaza | Por qué se acepta | Quién lo aceptó | Fecha de revisión |
|---|---|---|---|---|
