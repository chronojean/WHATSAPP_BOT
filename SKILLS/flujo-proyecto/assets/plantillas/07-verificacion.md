# 07 · Verificación (por incremento)

> Sin evidencia no está verificado. Escribe el resultado real, incluidos los fallos.

## Criterio de aceptación → evidencia
| Requisito | Criterio | Cómo se verificó (comando o manual) | Resultado | Fecha | Evidencia (log, captura, ruta) |
|---|---|---|---|---|---|

Resultados posibles: **pasa · falla · sin verificar**. "Sin verificar" es una respuesta válida; "pasa" sin evidencia no lo es.

## Pruebas ejecutadas
| Tipo (unitaria / integración / e2e / manual) | Alcance | Resultado | Dónde se ve |
|---|---|---|---|

## Análisis estático y dependencias
- [ ] Análisis estático ejecutado; hallazgos altos resueltos o justificados
- [ ] Dependencias revisadas contra vulnerabilidades conocidas (SCA); hallazgos altos resueltos o aceptados por escrito
- [ ] Dependencias fijadas (lockfile) y **SBOM** generado y archivado
- [ ] Origen de lo instalado verificado (paquete oficial, firma/checksum, sin paquetes homónimos)

## Revisión de seguridad (OWASP Top 10:2025)
| Categoría | Aplica | Control verificado | Evidencia |
|---|---|---|---|
| A01 Fallas de control de acceso | | | |
| A02 Mala configuración de seguridad | | | |
| A03 Fallas de la cadena de suministro | | | |
| A04 Fallas criptográficas | | | |
| A05 Inyección | | | |
| A06 Diseño inseguro | | | |
| A07 Fallas de autenticación | | | |
| A08 Fallas de integridad de software o datos | | | |
| A09 Fallas de registro y alerta de seguridad | | | |
| A10 Manejo inadecuado de condiciones excepcionales | | | |

## Accesibilidad (si hay interfaz)
- [ ] Recorrido completo con teclado, foco visible y orden lógico
- [ ] Contraste y tamaño de texto según WCAG 2.2 AA (base de EN 301 549)
- [ ] Probado en móvil y con lector de pantalla al menos una vez

## Rendimiento (solo si hay RNF de rendimiento)
| Escenario | Umbral del RNF | Medido | Resultado |
|---|---|---|---|

## Evals de IA (solo si el sistema usa modelos)
| Caso | Entrada | Comportamiento esperado | Resultado | Modelo y versión |
|---|---|---|---|---|

- [ ] Conjunto de casos guardado y repetible (sirve de regresión al cambiar de modelo o de prompt)
- [ ] Probados los casos de "no sé" y de rechazo, no solo el camino feliz
- [ ] Costo y latencia medidos por 1.000 peticiones
- [ ] Inyección de prompt: una entrada del usuario no puede cambiar las reglas del sistema

## Puerta 7
- [ ] Todo criterio "debe" del incremento tiene evidencia o está declarado "sin verificar"
- [ ] Lo que falló quedó registrado como tarea, no borrado del informe
- [ ] Revisión de seguridad contra el modelo de amenazas de la fase 4
