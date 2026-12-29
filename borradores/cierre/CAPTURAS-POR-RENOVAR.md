# Capturas por renovar después del despliegue

29 de diciembre de 2026. Contrasta las figuras de la memoria provisional con las vistas y estilos de `3120304`. La última comprobación del servidor, del 26 de diciembre, registró `d73659d`. **Todas las capturas de esta lista quedan pendientes** hasta estabilizar la interfaz y completar el despliegue.

## Antes de empezar

- Tomarlas en una sola sesión, cuando el despliegue esté comprobado y no queden cambios de interfaz.
- Las de producción (A) se toman en `aulaverde.tech`, sin iniciar sesión. Las demás, en la demostración local con la misma revisión, para no crear datos de prueba en producción.
- Usar solo cuentas y cursos ficticios. No deben verse correos reales, códigos, enlaces de invitación, folios ni códigos de verificación de constancias.
- Guardarlas en carpetas nuevas con la fecha. No sobrescribir las actuales.
- Al sustituir una figura, cambiar también la fecha y la revisión de su pie.

## A. Producción: sustituir

Carpeta actual: `imagenes/evidencias/produccion-20261218/`. Se muestran en el anexo de la instalación pública (`anexo-entrega.tex`, líneas 12 a 17).

| Captura | Motivo | Prioridad |
| --- | --- | --- |
| `ficha.png` | La ficha muestra ahora qué curso o módulo previo acepta cada requisito (#80) y cambian los estilos (#71). | Obligatoria |
| `ingreso.png` | Estilos de #71. También se usa en `capitulo3.tex`, línea 971, como «Pantalla publicada». | Obligatoria |
| `registro.png`, `recuperacion.png` | Estilos de #71. | Conviene |
| `inicio.png`, `catalogo.png` | Títulos y márgenes de #71; el contenido no cambia. | Conviene |

Si se renueva una, conviene renovar las seis: comparten el pie con la fecha y la versión.

## B. Demostración local: sustituir

Carpeta actual: `imagenes/demostracion/`. Proceden de una versión candidata con cambios locales sobre `929e117`, sin un commit comprobado. Al sustituirlas, revisar también la fuente «Demostración local» al inicio del capítulo 4.

| Captura | Dónde se usa | Motivo | Prioridad |
| --- | --- | --- | --- |
| `ocupacion-json.png` | `capitulo4.tex`, 117 | El indicador dice ahora «grupos abiertos con capacidad definida» y cambió el tablero (#78). | Obligatoria |
| `resultados-participante.png` | `capitulo3.tex`, 986 | La pantalla cambió con el versionado (#75). | Obligatoria |
| `avisos-academicos.png` | `capitulo4.tex`, 87 | Cambiaron los márgenes (#71). | Conviene |
| `agenda-instructor.png`, `inscripcion-confirmada.png` | `capitulo4.tex`, 79 y 51 | La pantalla no cambió; solo los estilos generales. | Conviene |

`resultados-participante.png`, `avisos-academicos.png` e `inscripcion-confirmada.png` son pantallas del participante. Conviene acordar con Judith quién las toma, para no repetirlas.

## C. Nuevas para los manuales de Aza

Los manuales no incluyen capturas. Estas son las que más ayudan; las seis primeras cubren funciones nuevas o pasos que faltaban.

| Manual | Pantalla | Qué debe verse |
| --- | --- | --- |
| Coordinación | Requisitos del curso | Grupo y módulo de origen, y una alternativa autorizada con su motivo |
| Coordinación | Preparar nueva versión | Formulario abierto y número de versión publicada |
| Coordinación | Desactivar registro | Motivo y casilla de confirmación |
| Instructor | Ver entregas | Intento, versión, criterios y formulario de calificación |
| Administración | Inscripciones del grupo | Activar acceso académico y Emitir constancia interna |
| Administración | Evidencias de requisitos | Archivo ficticio, motivo y las dos decisiones |
| Administración | Pagos simulados | Reserva pendiente y aviso de que el pago es ficticio |
| Administración | Usuarios y accesos | Detalle de una cuenta ficticia con sus roles |
| Coordinación y Administración | Reportes | Filtros y las cinco tablas |
| Superadministración | Instituciones | Detalle de una institución ficticia y Designar administrador |
| Superadministración | Usuarios | Detalle de una cuenta ficticia con las opciones de estado y rol global |

Para el manual técnico basta con salidas de texto del servidor actualizado: `migrate:status` con 51 migraciones, los cinco servicios activos y la respuesta de `/up`. Quitar antes nombres de host, direcciones y rutas privadas.

## D. Conservar como evidencia histórica

No sustituir. Su texto y su pie indican la fecha o la revisión en que se tomaron.

- `imagenes/evidencias/recorridos-20261219/`: recorridos en producción del 19 de diciembre (`anexo-infraestructura.tex`, 331 a 393).
- `imagenes/evidencias/funcionales/demo-20261217/` y `tecnicas/demo-20261217/`: demostración del 17 de diciembre con `929e117` (`capitulo3.tex`, 1456 a 1507).
- `imagenes/bocetos/`: prototipos iniciales.

## E. A cargo de Judith (Issue #12)

Iniciar intento y la ficha con un requisito interno en tres casos: sin sesión, con una cuenta que lo cumple y con otra que no. Detalle en [ACTUALIZACION-MANUALES.md](ACTUALIZACION-MANUALES.md).
