# SHARBIS · Arquitectura de inteligencia adaptativa

## Propósito

SHARBIS es un observatorio territorial y un sistema de apoyo analítico para San Patricio del Chañar. Debe poder incorporar un tema que no estaba previsto, desde una interrupción de servicios hasta un incendio rural, una amenaza sanitaria, una contingencia ambiental o una oportunidad económica emergente.

No es un centro oficial de emergencias, no reemplaza a Defensa Civil, Bomberos, Salud, SMN, AIC ni organismos competentes. No despacha recursos, no ordena evacuaciones y no emite alertas públicas.

## Arquitectura en capas

1. **Fuentes y sensores documentales:** fuentes locales, provinciales, nacionales, satelitales, científicas y comparativas internacionales. Cada fuente tiene dominio, alcance, fecha, latencia y limitaciones.
2. **Captura continua:** RSS y portales consultados por tareas programadas. El intervalo programado no garantiza que cada fuente publique o responda cada 15 minutos.
3. **Normalización:** fecha de publicación, fecha de detección, emisor, URL canónica, ubicación explícita, tema, tipo de fuente y huella para evitar duplicados.
4. **Detección de eventos:** categorías conocidas más una bandeja de señales nuevas o ambiguas. No descartar automáticamente una señal porque no encaje en la taxonomía.
5. **Correlación:** agrupar publicaciones que probablemente describen el mismo hecho; contar fuentes independientes, no cantidad bruta de artículos.
6. **Verificación:** fuente primaria, corroboración independiente, fecha/hora, lugar, alcance y estado de confirmación. Una señal no equivale a hecho.
7. **Análisis territorial:** exposición de población, barrios, caminos, servicios, instituciones, producción y conectividad, solo cuando existan capas confiables.
8. **Escenarios y dependencias:** identificar posibles efectos en cadena como corte eléctrico → pérdida de bombeo/telecomunicaciones → afectación de agua y comunicación. Son hipótesis hasta verificarse.
9. **Ficha de situación:** qué sabemos, qué no sabemos, qué cambió, fuentes, confianza, área afectada confirmada, posibles impactos y preguntas críticas.
10. **Aprendizaje y recuperación:** registrar cronología, decisiones publicadas por autoridades, consecuencias verificadas, tiempos de restablecimiento y lecciones.

## Regla para lo desconocido

Cuando aparece un evento no clasificado, SHARBIS debe:
- abrir una categoría provisional;
- conservar el texto original y el enlace;
- registrar por separado hora del hecho, publicación y detección;
- identificar términos, lugares, actores e infraestructura mencionados;
- buscar duplicados y fuentes independientes;
- proponer categorías tentativas sin forzar una clasificación;
- listar vacíos de información;
- pedir revisión humana;
- actualizar el expediente conforme aparecen datos;
- no inventar gravedad, víctimas, perímetros, causas ni instrucciones.

## Escala de evidencia

- **E0 · señal:** publicación o reporte sin verificar.
- **E1 · corroboración inicial:** más de una referencia, aún sin fuente primaria suficiente.
- **E2 · fuente primaria:** comunicación o dato del organismo responsable, con fecha y alcance.
- **E3 · corroboración independiente:** evidencia primaria más otra fuente independiente o medición consistente.
- **E4 · cierre documentado:** evolución y resultado confirmados por fuentes competentes.

El nivel de evidencia no es un nivel de severidad.

## Prioridad de revisión

La prioridad ordena el trabajo del analista. No declara gravedad ni reemplaza niveles oficiales. La clasificación automática actual es preliminar y por palabras clave.

## Continuidad operativa

- Si una fuente falla, conservar el último dato con fecha y etiqueta de vencido.
- No interpretar la falta de datos como ausencia de amenaza.
- Mantener exportaciones imprimibles y copias locales de mapas/directorios.
- Preparar una ficha simple que funcione con baja conectividad.
- No depender de una única fuente, API, proveedor o canal.
- Evitar publicar teléfonos privados, datos médicos o vulnerabilidades de infraestructura.

## Qué falta para una verdadera autonomía operativa

La automatización actual usa GitHub Actions y fuentes públicas. Para operar como un centro de inteligencia robusto se requieren acuerdos de datos, acceso formal a tableros institucionales cuando estén restringidos, APIs validadas, estaciones/observaciones locales, responsables humanos, pruebas de continuidad y protocolos acordados con organismos competentes. GitHub Pages por sí solo no es un backend de misión crítica ni garantiza disponibilidad o latencia en tiempo real.
