# Plan técnico: método de selección

Contenido: Entradas · Qué se decide · Método por decisión · Spikes · Alternativa superior · ADR · Errores comunes

## Entradas (sin ellas no se empieza)
RNF y restricciones de la fase 1, riesgos de la fase 2, recursos reales del usuario (hardware, presupuesto, conocimientos, plataformas, conectividad, hosting disponible). Si falta una de estas, pregúntala.

## Qué se decide (solo lo que aplique)
Lenguaje y runtime · framework o ausencia de framework · almacenamiento de datos · hosting/infraestructura · hardware · librerías clave · autenticación · servicios de terceros e IA (local vs. API) · herramientas de pruebas y CI/CD · observabilidad. Decide lo costoso de revertir ahora; lo demás, con la opción más simple y reversible.
En la accesibilidad se decide aquí: que la pila elegida permita cumplir WCAG 2.2 AA sin reescribir los flujos críticos.

## Método por decisión
1. Formula la decisión en una frase: "Necesitamos <capacidad> con <restricción clave>".
2. Extrae criterios de los RNF y restricciones (4–6 máximo) y pondéralos (1–5).
3. Lista ≥2 alternativas reales, **incluyendo la opción más simple posible** (a veces "ningún framework", "un archivo", "hoja de cálculo").
4. Puntúa cada alternativa por criterio con evidencia (documentación, versión vigente, licencia, procedencia, mantenimiento, comunidad, costo). Verifica con búsqueda web que versiones, precios, límites y estado de mantenimiento están vigentes; no uses datos de memoria para esto. Si no tienes búsqueda web, marca la evidencia como "sin verificar" y dilo en la puerta 3.
5. Recomienda una y di qué sacrificas con ella.
6. Si la tecnología que el usuario ya tenía en mente no es la mejor, dilo con la razón, sin imponerla (regla 4 del SKILL.md).

Plantilla: `assets/plantillas/03-plan-tecnico.md`.

## Si se decide IA
Elegir un modelo es una decisión técnica como cualquier otra, con dos diferencias: caduca rápido y no se puede juzgar "a ojo".
- **Evals antes que elección:** arma 15–30 casos reales con la salida esperada y pruébalos con al menos dos opciones. Sin esa prueba, la elección es una apuesta, no una decisión.
- **Modelo y versión fijos:** el mismo nombre de modelo cambia de comportamiento con el tiempo; registra el identificador exacto y vuelve a pasar las evals al actualizar.
- **Local vs. API:** compara costo por 1.000 peticiones, latencia, calidad en tus casos, privacidad (¿los datos salen del sistema?), cuotas y disponibilidad. Un modelo local barato que falla el 20% de los casos no es barato.
- **Techo de costo:** define el máximo aceptable y qué pasa al alcanzarlo (degradar, encolar, negar).
- **Plan de salida:** el proveedor debe poder cambiarse (capa propia, prompts versionados); si no, la decisión es difícil de revertir y va a un ADR.

## Spikes
Si una alternativa depende de algo que no sabes si funciona (rendimiento, una API, compatibilidad de hardware, un modelo local), haz un spike: pregunta concreta, tiempo máximo, resultado escrito, código descartado. La decisión se toma con el resultado.

## Alternativa superior
Aplica a tecnología, método y práctica. Preséntala **antes** de empezar a construir, en este orden: qué se iba a hacer → qué opción es superior y en qué (calidad, seguridad, mantenibilidad, costo) → qué cuesta adoptarla → recomendación. El usuario decide. Si la elige, queda en un ADR.

## ADR
Un ADR por decisión difícil de revertir o que afecta varias partes: contexto, decisión, alternativas descartadas con su motivo, consecuencias. Una página como máximo. Un ADR aceptado no se edita: se reemplaza por otro que lo marca como "reemplazado por".

## Errores comunes
Elegir por moda; elegir lo conocido sin comparar; ignorar costo de operación; ignorar el costo por uso de IA; depender de un modelo sin evals ni plan de salida; no revisar licencias ni procedencia; dependencia de un servicio sin plan de salida; decidir sin verificar versiones y licencias vigentes; matriz con puntajes sin evidencia.
