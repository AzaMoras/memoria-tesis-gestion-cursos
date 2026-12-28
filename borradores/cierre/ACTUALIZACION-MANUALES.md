# Cambios necesarios en los manuales

Para Judith. **No se modificó ningún manual.** Archivo: `capitulos/anexo-trazabilidad-manuales.tex`. Las líneas son las de ese archivo en esta misma rama.

Actualizado el 28 de diciembre para la revisión `3120304` del sistema. Está en `main`, pero todavía no en producción: el despliegue está previsto para el 29.

- **Obligatorio:** el texto actual quedaría incorrecto o faltaría una función que pide la rúbrica.
- **Conviene:** completa el manual, pero su falta no lo hace incorrecto.
- **Depende de:** PR que introdujo el cambio. Todos están en `main`, así que ya pueden aplicarse.

## Visitante y participante (Issue #36)

| Línea | Cambio | Prioridad | Depende de |
| --- | --- | --- | --- |
| 130, «Estudiar» | Antes de responder hay que pulsar **Iniciar intento**. Desde ese momento corre el tiempo, si lo hay, y el intento conserva sus preguntas aunque se publique otra versión. | Obligatorio | #75 |
| 131, «Constancia y cancelación» | Un intento iniciado también impide cancelar la inscripción, aunque no se haya enviado. | Obligatorio | #75 |
| 125, «Consultar la oferta» | La ficha indica qué curso, edición, grupo o módulo previo acepta cada requisito. Con la sesión iniciada muestra «Cumples este requisito» o «Todavía no cumples este requisito». Si hay varias opciones, basta con cumplir una. | Obligatorio | #80 |
| 128, «Inscribirse» | Un requisito puede cumplirse de dos formas: con una **evidencia** que revisa la institución, o con un curso o módulo **ya aprobado en Aula Verde** en la misma institución. En el segundo caso no se entrega nada; el sistema lo comprueba al inscribirse y al confirmar el pago. | Obligatorio | #80 |
| Mismo paso | *Errores comunes:* la inscripción previa está cancelada; se aprobó otra versión de la actividad que no está autorizada; o los módulos se aprobaron en grupos distintos, porque no se suman. Contactar a la institución. | Obligatorio | #80 |
| 129, «Lista de espera» | La oferta vence a las 24 horas. Si termina el plazo de inscripción, la solicitud vence y no se envía un aviso. | Conviene | #76 |
| 128, «Inscribirse» | Aclarar que el pago es ficticio y requiere aprobación. | Conviene | — |

## Coordinación académica

| Línea | Cambio | Prioridad | Depende de |
| --- | --- | --- | --- |
| 134 a 142 | Paso nuevo: **desactivar la oferta**. Abrir el detalle del registro, escribir el motivo, confirmar y pulsar Desactivar. Orden: grupo, edición, curso y categoría. | Obligatorio | #76 |
| Mismo paso | *Errores comunes:* quedan registros dependientes, incluidos borradores; hay reservas, solicitudes en espera o sesiones programadas; o la edición acompañada no ha terminado. No se puede reactivar desde la interfaz. | Obligatorio | #76 |
| 134 a 142 | Paso nuevo: **configurar un requisito interno**. En los requisitos del curso, escribir nombre y descripción, elegir el grupo de origen y, si corresponde, el módulo. Si aparece la opción de evidencia documental, elegir «No». Solo en cursos sin inscripciones. | Obligatorio | #80 |
| Mismo paso | **Añadir una alternativa** (otro grupo, botón «Autorizar alternativa») o admitir otras revisiones («Autorizar revisiones seleccionadas»), con el motivo. Puede hacerse aunque ya haya inscripciones, pero no se pueden retirar desde la interfaz. Publicar una versión nueva de una actividad no la autoriza. | Obligatorio | #80 |
| Mismo paso | *Errores comunes:* el grupo no tiene evaluación final publicada, es de otra institución o crea una dependencia circular; o el requisito se comparte con otro curso. | Obligatorio | #80 |
| 139 | Para cambiar una actividad publicada, usar **Preparar nueva versión**. No se pueden cambiar el módulo, el tipo ni la obligatoriedad. | Obligatorio | #75 |

## Instructor

| Línea | Cambio | Prioridad | Depende de |
| --- | --- | --- | --- |
| 144 a 150 | Cada entrega muestra la versión con la que se hizo y se califica con los criterios de esa versión. | Obligatorio | #75 |
| 144 a 150 | El instructor con permiso también puede preparar una versión nueva de las actividades de sus grupos. | Conviene | #75 |

## Administración institucional

| Línea | Cambio | Prioridad | Depende de |
| --- | --- | --- | --- |
| 152 a 160 | Remitir al paso de desactivación de coordinación; requiere `cursos.gestionar`. | Obligatorio | #76 |
| 159, «Reportes» | Los grupos inactivos o en borrador muestran 0 lugares disponibles; las entregas cuentan solo las enviadas; las fechas de los filtros están en UTC. Revisar también los nombres visibles. | Conviene | #71 y #78 |

## Superadministración

Sin cambios de procedimiento identificados. Actualizar solo las capturas, si se añaden.

## Técnico y despliegue

| Línea | Cambio | Prioridad | Depende de |
| --- | --- | --- | --- |
| 51 | Sustituir la línea base `d73659d` por el commit final (hoy, `3120304`). | Obligatorio | Commit final |
| 65 y 90 | De 46 a 51 migraciones. | Obligatorio | #73, #74, #75 y #80 |
| 71 | Cambiar 619 pruebas y 5873 aserciones por el resultado final (hoy, 648 y 6501). | Obligatorio | Suite final |
| 94 a 120, respaldo | Respaldar y ensayar la restauración antes de migrar. Con versiones guardadas, la migración del versionado no se puede revertir directamente; la de los requisitos internos, tampoco mientras haya alguno guardado. | Obligatorio | #75 y #80 |

## Matriz de trazabilidad

| Fila | Cambio | Depende de |
| --- | --- | --- |
| RF-05 | Añadir la desactivación. La prueba `GestionOfertaTest` ya figura. | #76 |
| RF-09 | Añadir el vencimiento por fin del plazo; `ListaEsperaHttpTest` ya figura. | #76 |
| RF-12 | Añadir el versionado. `RecorridoAcademicoTest` ya figura. | #75 |
| RF-18 | Añadir `AcreditacionesInternas` y la prueba `AcreditacionInternaInscripcionTest`. | #80 |
| RF-21 | Las correcciones de los reportes no cambian las pruebas citadas. | #78 |

## Capturas

Tomarlas una sola vez, con la interfaz final y datos ficticios. Mínimo propuesto: Iniciar intento, nueva versión, formulario de desactivación, reportes y avisos.

Para la Issue #36, preparar un curso con un requisito interno y capturar su ficha en tres casos: sin sesión, con una cuenta que lo cumple y con otra que no.

Las pantallas de los requisitos internos ya se revisaron el 28 de diciembre en una copia desechable: autorizar revisiones, añadir un grupo, ficha pública y vista móvil. Detalle en `evidencias/linea-base-3120304/15-revision-pantallas.txt`. Falta la comprobación documental de Judith: seguir cada paso del manual y confirmar los textos, en especial «Cumples este requisito» y «Todavía no cumples este requisito», que hasta ahora solo se comprobaron con pruebas automatizadas.

## Lista para cerrar la Issue #36

- [ ] Aplicar las filas obligatorias de «Visitante y participante».
- [ ] Comprobación documental de Judith: seguir cada paso en el entorno local actualizado a `3120304`.
- [ ] Tomar las capturas con datos ficticios.
- [ ] Compilar la memoria y abrir un PR vinculado a la Issue desde `docs/judith-manual-participante`, creada a partir de `docs/m0-linea-base`.
- [ ] Obtener una revisión real y esperar la autorización de Aza antes de integrar.

La Issue #36 solo cubre al visitante y al participante. Falta asignar los demás manuales.
