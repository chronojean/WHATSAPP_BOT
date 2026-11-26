# 08 · Despliegue 🔒

## Entornos
| Entorno | Propósito | Cómo se despliega | Datos |
|---|---|---|---|
| previo | validar antes de producción | automático | de ejemplo |
| producción | | tras aprobación | reales |

## Pipeline
<construir → probar → desplegar previo → aprobar → producción>

## Configuración y secretos por entorno
<dónde se guardan, quién accede>

## Migraciones de datos
<reversibles o con respaldo previo>

## Rollback
<pasos; fecha en que se probó>

## Verificación posterior
- [ ] <comprobación 1>

## Puerta 8 (aprobación humana)
- [ ] Despliegue repetible y probado en entorno previo
- [ ] Rollback probado
- [ ] Respaldo previo a la migración
- [ ] Aprobado por: <nombre/fecha>
