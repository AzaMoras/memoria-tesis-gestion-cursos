# Cambios en los manuales

Archivo: `capitulos/anexo-trazabilidad-manuales.tex`. Actualizado el 29 de diciembre para la revisión `3120304`, que está en `main` pero todavía no en producción. Ese día se ensayó con éxito en Hostinger, en un entorno aislado, la migración de una copia de producción. `3120304` puede no ser el candidato definitivo.

## Reparto y estado

| Manual | Responsable | Estado |
| --- | --- | --- |
| Técnico, con despliegue y respaldo | Aza | Redactado; falta la revisión de Aza |
| Coordinación académica | Aza | Redactado; falta la revisión de Aza |
| Instructor | Aza | Redactado; falta la revisión de Aza |
| Administración institucional | Aza | Redactado; falta la revisión de Aza |
| Visitante y participante | Judith | Pendiente, Issue #12 de la memoria |
| Superadministración | Aza | Redactado; falta la revisión de Aza |
| Matriz de trazabilidad | Aza | Alineada con `3120304`; las figuras históricas se conservan |

Los manuales de Aza y la matriz se contrastaron con las vistas, los servicios y las guías del sistema, no recorriendo cada pantalla. Después del despliegue hay que actualizar el párrafo «Funciones aún no publicadas», el párrafo «Estado» del manual de despliegue y las figuras de [CAPTURAS-POR-RENOVAR.md](CAPTURAS-POR-RENOVAR.md).

## Visitante y participante (Issue #12)

Para Judith. **Esta sección del manual no se modificó.** Los cambios numerados de #71 a #80 son PR del repositorio del sistema, ya integrados. «Obligatorio» indica que el texto actual quedaría incorrecto o incompleto; «Conviene», que lo completa.

| Paso | Cambio | Prioridad | PR |
| --- | --- | --- | --- |
| «Estudiar» | Antes de responder hay que pulsar **Iniciar intento**. Desde ese momento corre el tiempo, si lo hay, y el intento conserva sus preguntas aunque se publique otra versión. | Obligatorio | #75 |
| «Constancia y cancelación» | Un intento iniciado también impide cancelar la inscripción, aunque no se haya enviado. | Obligatorio | #75 |
| «Consultar la oferta» | La ficha indica qué curso, edición, grupo o módulo previo acepta cada requisito. Con la sesión iniciada muestra «Cumples este requisito» o «Todavía no cumples este requisito». Si hay varias opciones, basta con cumplir una. | Obligatorio | #80 |
| «Inscribirse» | Un requisito puede cumplirse de dos formas: con una **evidencia** que revisa la institución, o con un curso o módulo **ya aprobado en Aula Verde** en la misma institución. En el segundo caso no se entrega nada; el sistema lo comprueba al inscribirse y al confirmar el pago. | Obligatorio | #80 |
| Mismo paso | *Errores comunes:* la inscripción previa está cancelada; se aprobó otra versión de la actividad que no está autorizada; o los módulos se aprobaron en grupos distintos, porque no se suman. Contactar a la institución. | Obligatorio | #80 |
| «Lista de espera» | La oferta vence a las 24 horas. Si termina el plazo de inscripción, la solicitud vence y no se envía un aviso. | Conviene | #76 |
| «Inscribirse» | Aclarar que el pago es ficticio y requiere aprobación. | Conviene | — |

## Capturas de la Issue #12

Tomarlas una sola vez, con la interfaz final y datos ficticios: Iniciar intento y la ficha con un requisito interno. Para la ficha, preparar un curso con un requisito interno y capturarla en tres casos: sin sesión, con una cuenta que lo cumple y con otra que no.

Las pantallas de los requisitos internos ya se revisaron el 28 de diciembre en una copia desechable: autorizar revisiones, añadir un grupo, ficha pública y vista móvil. Detalle en `evidencias/linea-base-3120304/15-revision-pantallas.txt`. Falta la comprobación documental de Judith: seguir cada paso del manual y confirmar los textos, en especial «Cumples este requisito» y «Todavía no cumples este requisito», que hasta ahora solo se comprobaron con pruebas automatizadas.

## Lista para cerrar la Issue #12

- [ ] Aplicar las filas obligatorias de «Visitante y participante».
- [ ] Comprobación documental de Judith: seguir cada paso en el entorno local actualizado a `3120304`.
- [ ] Tomar las capturas con datos ficticios.
- [ ] Compilar la memoria y abrir un PR vinculado a la Issue desde `docs/judith-manual-participante`.
- [ ] Obtener una revisión real y esperar la autorización de Aza antes de integrar.
