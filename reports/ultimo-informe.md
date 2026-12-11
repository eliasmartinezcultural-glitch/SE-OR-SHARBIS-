# SEÑOR SHARBIS — Estado del observatorio y base territorial
**Corte documental:** 11 de diciembre de 2026  
**Última ejecución verificada antes de esta ampliación:** GitHub Actions #55, exitosa, con 11/11 canales anteriores respondiendo.  
**Estado de la nueva arquitectura:** cambios cargados en main; pendiente la primera ejecución programada de los 21 canales y del nuevo validador/analizador.

## Inventario estructurado
- 21 canales RSS temáticos de descubrimiento (Google News; no son 21 medios independientes).
- 40 fuentes documentales registradas: municipio, Provincia, INDEC, COPADE, boletines, medios y entidades.
- 37 hechos territoriales con fuente, fecha, tipo de evidencia, confianza y límites.
- 8 oportunidades de investigación con alternativas existentes, usuarios, riesgos y próximos pasos.
- 25 registros institucionales históricos o semilla, sujetos a verificación actual.
- 24 indicadores con unidad, año, geografía y estado.
- 19 proyectos y obras con etapa y próximo control.
- 8 actores productivos, emprendimientos y espacios.
- 7 sectores económicos, 6 referencias territoriales y 16 dominios de investigación.
- 19 tareas priorizadas de investigación.
- 7 dimensiones de evaluación: evidencia, problema, alternativas, usuarios, economía, tecnología e impacto territorial.

## Cambios técnicos incorporados
1. Los 21 canales RSS se consultan en paralelo para reducir la duración del ciclo.
2. GitHub Actions mantiene la programación de 15 minutos en los minutos 7, 22, 37 y 52 UTC, evitando el minuto exacto de inicio de hora.
3. Se desactivó la cancelación automática de una ejecución activa por otra del mismo grupo.
4. El workflow ejecuta pruebas unitarias, valida relaciones entre fuentes/hechos/proyectos/indicadores/oportunidades/tareas, ejecuta vigilancia y calcula métricas.
5. El nuevo analizador genera conteos temáticos, series de 12 meses, actividad de 30 días, principales publicadores e inventario.
6. Se agregan snapshots diarios de hasta 365 días; el sistema no debe crear un commit cada 15 minutos si no cambian los datos.
7. La portada se simplifica a cuatro accesos y la base avanzada queda plegada para que la complejidad no abrume a quien consulta.

## Nuevas señales territoriales incorporadas
- **Polo hortícola bajo cubierta:** la Provincia informó en octubre de 2026 una iniciativa presentada para evaluación de 4,4 hectáreas, con estimaciones de 860 toneladas anuales y 65 puestos permanentes. Son proyecciones del proyecto, no superficie construida, producción real ni empleos creados.
- **Centro Deportivo Comunitario:** adjudicación informada en octubre de 2026; 1.500 m² y plazo contractual de 365 días. Inicio y ejecución física pendientes de verificar.
- **Cordón cuneta Barrio Jardín:** Decreto provincial 1843/2026, aporte no reintegrable de hasta $484.380.661,23. Transferencia, contratación y avance físico pendientes.
- **Turismo regional:** primera Feria Regional Sabores y Amigos y primer Consejo Regional de Turismo Vaca Muerta y Comarca documentados en 2026. Su continuidad y resultados deben investigarse.

## Prioridades de investigación
1. Microempresas y proveedores: mapear un pedido real desde cotización hasta cobro y verificar si hay un problema repetible por el que alguien pagaría.
2. Chacra, sala de alimentos y nuevos proyectos hortícolas: comprobar operación, agua, turnos, certificaciones, trazabilidad y sistemas ya elegidos.
3. Parque Industrial Verde y servicios a pymes: obtener convenio, expediente, aprobación, mensura, servicios y etapas.
4. Turismo y cultura: verificar si la coordinación regional se sostiene y qué información falta a prestadores y visitantes.
5. SANPI y servicios públicos: auditar brechas complementarias sin construir un chatbot paralelo.

## Límites y garantías metodológicas
- Un RSS detecta una publicación, no confirma la verdad del contenido.
- Un proyecto presentado no equivale a una obra aprobada o terminada.
- Las proyecciones no se contabilizan como producción ni empleos realizados.
- La cantidad de noticias no mide gravedad, prevalencia ni demanda.
- No se declara que una solución no existe sin auditoría específica.
- No se generan puntajes de demanda cuando faltan datos.
- No se recopilan datos personales, historias clínicas, padrones ni información comercial confidencial.
- El motor actual utiliza reglas Python y análisis descriptivo; no utiliza IA generativa ni una API paga.

## Infraestructura y frecuencia
GitHub Pages publica la interfaz estática. GitHub Actions ejecuta el motor en máquinas temporales; no se contrató ni configuró un servidor permanente. La frecuencia de 15 minutos es una programación, no una garantía de inicio exacto: GitHub puede demorar o perder ejecuciones por carga. Cada parte de ejecución se conserva como artifact durante siete días; las métricas históricas se consolidan diariamente.

**Decisión:** consolidar primero la confiabilidad de la vigilancia y la calidad de los datos. No desarrollar software comercial hasta comprobar problema, usuario, comprador, alternativas existentes, disposición a pagar y mantenimiento.
