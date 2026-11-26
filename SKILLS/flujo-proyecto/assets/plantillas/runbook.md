# Runbook de operación (nivel Completo)

## Datos del servicio
| Qué | Dónde |
|---|---|
| Nombre y URL | |
| Panel de logs | |
| Panel de métricas y alertas | |
| Gestor de secretos | |
| Repositorio y rama desplegada | |

## Fallos conocidos
| ID | Síntoma | Cómo se diagnostica | Acción | ¿Requiere aprobación? |
|---|---|---|---|---|

## Procedimientos

### Desplegar
<pasos, quién, cuánto tarda, cómo se confirma que quedó sano>

### Revertir (rollback)
<pasos; fecha en que se probó; qué se pierde>

### Restaurar un respaldo
<pasos; dónde está el respaldo; fecha de la última restauración probada>

### Rotar un secreto
<pasos; qué servicios hay que reiniciar; cómo se evita el tiempo muerto>

### Escalar
| Nivel | Cuándo | A quién | Cómo |
|---|---|---|---|

## Ventanas y mantenimiento
<qué se puede tocar y cuándo; qué requiere aviso previo>

## Puerta: el runbook se probó
- [ ] Un rollback se ejecutó al menos una vez en un entorno previo
- [ ] Una restauración de respaldo se ejecutó al menos una vez, con fecha
- [ ] Alguien distinto de quien escribió siguió el runbook sin ayuda
