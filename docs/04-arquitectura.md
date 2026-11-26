# 04 · Arquitectura y diseño 🔒

## Contexto del sistema
<usuarios, sistemas externos, fronteras; diagrama o lista>

## Componentes y responsabilidades
| Componente | Responsabilidad | Depende de |
|---|---|---|

## Modelo de datos
<entidades, relaciones, claves, retención>

## Contratos de interfaz
<entradas, salidas y errores por endpoint, evento o función pública>

## Flujos críticos
1. <flujo>: paso a paso, incluido el camino de error

## Modelo de amenazas
| Activo | Amenaza (STRIDE) | Mitigación | Requisito |
|---|---|---|---|

En nivel Completo, el desarrollo completo (activos, actores, STRIDE, cadena de suministro, datos y condiciones excepcionales) vive en `matriz-amenazas.md`; aquí va el resumen y las mitigaciones que condicionan el diseño.

## Configuración y secretos
<dónde viven, cómo rotan>

## Trazabilidad requisito → diseño
| Requisito | Componente / decisión que lo cumple |
|---|---|

## Puerta 4 (aprobación humana)
- [ ] Todo requisito mapea a un componente; ningún componente sin requisito
- [ ] Todo RNF tiene una decisión de diseño que lo sostiene
- [ ] Solo se fijó lo costoso de revertir
- [ ] Aprobado por: <nombre/fecha>
