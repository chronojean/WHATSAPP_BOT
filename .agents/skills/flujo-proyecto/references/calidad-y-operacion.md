# Calidad, seguridad y operación (transversal)

Contenido: Definition of Done · Pruebas · Seguridad (OWASP Top 10:2025) · Cadena de suministro · Accesibilidad · IA · CI/CD · Métricas DORA · Reglas para agentes

## Definition of Done (base; el proyecto puede endurecerla)
Una tarea o incremento está terminado cuando: cumple sus criterios de aceptación; tiene pruebas que pasan; no rompe pruebas previas; fue revisado por alguien distinto de quien lo escribió; la documentación afectada está actualizada; la evidencia quedó escrita en `07-verificacion.md`; no deja secretos ni datos reales en el repositorio; y está desplegable.

## Pruebas según riesgo
- Lógica con reglas de negocio, cálculos o transformaciones de datos: pruebas unitarias.
- Integraciones (base de datos, APIs, archivos): pruebas de integración con datos de ejemplo.
- Flujos de usuario críticos: pruebas de extremo a extremo, pocas y estables.
- Interfaces: revisión manual de accesibilidad básica (teclado, contraste, móvil).
- Mini: prueba manual documentada y un caso de datos reales. Completo: automatizar todo lo anterior en CI.
Una prueba nueva debe haber fallado antes de que exista el código que la hace pasar, al menos para los bugs corregidos.

## Seguridad por diseño
Sin esto no hay fase 4 (`04-arquitectura.md`; en nivel Completo `matriz-amenazas.md` con STRIDE):
- **Fase 1:** requisitos de privacidad, acceso por rol y datos personales (qué se guarda, cuánto tiempo).
- **Fase 4:** modelo de amenazas; decidir aquí, no en la fase 7.
- **Fase 6:** validar toda entrada, consultas parametrizadas, sin secretos en el código, mínimos privilegios, errores que no filtran datos.
- **Fase 7:** dependencias con vulnerabilidades conocidas, revisión contra el modelo de amenazas y la lista de abajo.
- **Fase 8:** secretos en el gestor del entorno, nunca en el repositorio.
- **Fase 9:** logs con lo necesario y sin datos sensibles; alertas para eventos de seguridad.

### OWASP Top 10:2025 como lista de verificación (fase 7)
| ID | Categoría | Qué se comprueba |
|---|---|---|
| A01 | Fallas de control de acceso | Cada endpoint y pantalla comprueba permiso en el servidor, no solo en la interfaz |
| A02 | Mala configuración de seguridad | Valores por defecto cerrados, cabeceras, depuración apagada, puertos y servicios mínimos |
| A03 | Fallas de la cadena de suministro | Dependencias fijadas, origen verificado, SBOM, procedencia de lo que se instala |
| A04 | Fallas criptográficas | TLS en todo tránsito, cifrado en reposo de datos sensibles, sin criptografía propia |
| A05 | Inyección | Consultas parametrizadas, escape por contexto, validación de entrada |
| A06 | Diseño inseguro | El diseño ya contempla abuso, límites y fallo seguro (no solo código correcto) |
| A07 | Fallas de autenticación | Contraseñas, sesiones, MFA, recuperación de cuenta y bloqueo por intentos |
| A08 | Fallas de integridad de software o datos | Firma/checksum de artefactos, actualizaciones verificadas, datos no confiables validados |
| A09 | Fallas de registro y alerta de seguridad | Eventos relevantes registrados y con alerta, sin datos personales en el log |
| A10 | Manejo inadecuado de condiciones excepcionales | Errores, timeouts, reintentos y agotamiento de recursos tratados; el fallo no deja el sistema en estado inconsistente |

Una categoría que no aplica se marca "no aplica" con una razón, no se omite en silencio.

## Cadena de suministro
- Fija versiones (lockfile) y revisa que el origen sea el paquete oficial: nombres parecidos y dependencias recién publicadas son un vector real.
- Genera y archiva un **SBOM** (por ejemplo CycloneDX) con cada release; permite responder "¿estamos afectados?" en minutos.
- Revisa licencias antes de adoptar una dependencia, no después de publicar.
- Automatiza la revisión de vulnerabilidades (SCA) en CI; un hallazgo alto se resuelve o se acepta por escrito.
- Actualizaciones automáticas sin revisión también son riesgo: el pipeline debe poder revertir.

## Accesibilidad
- Objetivo por defecto: **WCAG 2.2 nivel AA** (base de EN 301 549). En la UE es exigible desde el 28-jun-2025 para productos y servicios digitales cubiertos por la EAA.
- Verificación mínima de fase 7: recorrido completo con teclado, foco visible, contraste, etiquetas en formularios, imágenes con texto alternativo, y una pasada en móvil.
- La accesibilidad se diseña (fase 4) y se verifica (fase 7); no se "arregla" al final.

## Si el sistema usa IA
- **Evals:** un conjunto de casos guardado y repetible en el repositorio; es la única forma de saber si un cambio de modelo o de prompt empeoró algo.
- **Abstención:** el sistema debe poder decir "no sé" o pedir confirmación; un modelo obligado a responder siempre inventa.
- **Inyección de prompt:** trata el contenido del usuario y de terceros como datos, nunca como instrucciones; separa instrucciones del sistema y del contenido.
- **Costo y latencia:** medidos por 1.000 peticiones y con techo definido; un cambio de modelo puede multiplicarlos.
- **Datos:** define qué sale del sistema, a dónde y con qué base legal; versiona y fija el modelo.

## CI/CD
Desde el incremento 1: cada cambio dispara construcción y pruebas; el despliegue a un entorno previo es automático; a producción, con la puerta 🔒 de la fase 8. Entrega continua (preparar cada cambio validado para liberar) no es lo mismo que despliegue continuo (liberar solo, sin paso humano); elige según el riesgo. Trunk-based con ramas muy cortas y banderas de funcionalidad suele ser más simple que mantener ramas largas.

## Métricas DORA (nivel Completo, o si el usuario lo pide)
Frecuencia de despliegue, tiempo de entrega de cambios, tasa de fallos por cambio, tiempo de recuperación y tasa de retrabajo de despliegues. Define "despliegue" como un cambio que llegó a producción y quedó sano, no como cada sincronización a entornos intermedios. Sirven para ver si el flujo mejora, no para evaluar personas. Si el equipo usa IA para escribir código, mide además retrabajo y fallos: la evidencia de 2025 muestra más rendimiento y, sin controles, más inestabilidad.

## Reglas para agentes
- No marques "pasa" sin haber ejecutado la prueba y visto el resultado.
- No modifiques una prueba para que pase: corrige el código o discútelo.
- No hagas cambios fuera del alcance de la tarea; anótalos como tarea nueva.
- Si no puedes verificar algo en tu entorno, di exactamente qué no verificaste.
- No inventes versiones, precios, límites ni licencias: verifícalos o marca la evidencia como "sin verificar".
