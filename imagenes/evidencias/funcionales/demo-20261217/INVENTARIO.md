# Evidencias funcionales de Aula Verde

Revisión 929e117, 17 de diciembre de 2026, composición Docker de demostración local. Chrome. Las pantallas de escritorio usan 1440 × 1000 píxeles CSS y las móviles usan 390 × 844. Se capturaron a escala 2 para impresión. Los correos de cuentas se enmascararon en las imágenes.

| Archivo | Función | Ruta y respuesta | Tema y resolución |
| --- | --- | --- | --- |
| [01-portal.png](01-portal.png) | Portada | / (200) | Claro, 2880 × 2000 |
| [02-catalogo.png](02-catalogo.png) | Catálogo con seis cursos | /cursos (200) | Claro, 2880 × 2000 |
| [03-filtros.png](03-filtros.png) | Búsqueda y filtro de modalidad | /cursos?q=Linux&modalidad=autogestionado (200) | Claro, 2880 × 2000 |
| [04-ficha.png](04-ficha.png) | Ficha de curso | /cursos/5 (200) | Claro, 2880 × 2000 |
| [05-registro.png](05-registro.png) | Formulario de registro | /register (200) | Claro, 2880 × 2000 |
| [06-login.png](06-login.png) | Formulario de inicio de sesión | /login (200) | Claro, 2880 × 2000 |
| [07-activacion.png](07-activacion.png) | Formulario de activación sin código | /activar-cuenta (200) | Claro, 2880 × 2000 |
| [08-mailpit.png](08-mailpit.png) | Bandeja de cuatro invitaciones en Mailpit | / (200) | Claro, 2880 × 2000 |
| [09-usuarios.png](09-usuarios.png) | Usuarios y accesos | /gestion/2/usuarios (200) | Claro, 2880 × 2000 |
| [10-panel-institucional.png](10-panel-institucional.png) | Panel institucional | /gestion/2/panel (200) | Claro, 2880 × 2000 |
| [11-historial-institucional.png](11-historial-institucional.png) | Historial institucional | /gestion/2/historial (200) | Claro, 2880 × 2000 |
| [12-global.png](12-global.png) | Superadministración | /administracion-global (200) | Claro, 2880 × 2000 |
| [13-historial-global.png](13-historial-global.png) | Historial global | /administracion-global/historial (200) | Claro, 2880 × 2000 |
| [14-oferta.png](14-oferta.png) | Gestión de oferta | /gestion/2/cursos (200) | Claro, 2880 × 2000 |
| [15-modulos.png](15-modulos.png) | Módulos publicados en la oferta | /gestion/2/cursos/5/contenido (200) | Claro, 2880 × 2000 |
| [16-inscripciones.png](16-inscripciones.png) | Detalle de grupo con inscripciones | /gestion/2/grupos/3 (200) | Claro, 2880 × 2000 |
| [17-aula.png](17-aula.png) | Aula y materiales | /mis-cursos/1/aula (200) | Claro, 2880 × 2000 |
| [18-cancelacion.png](18-cancelacion.png) | Confirmación de cancelación | /mis-cursos/1/cancelar (200) | Claro, 2880 × 2000 |
| [19-historial.png](19-historial.png) | Historial de una inscripción cancelada | /mis-cursos (200) | Claro, 2880 × 2000 |
| [20-mis-cursos.png](20-mis-cursos.png) | Mis cursos con inscripción vigente | /mis-cursos (200) | Claro, 2880 × 2000 |
| [21-catalogo-movil.png](21-catalogo-movil.png) | Catálogo móvil en modo claro | /cursos (200) | Claro, 780 × 1688 |
| [22-aula-movil-oscuro.png](22-aula-movil-oscuro.png) | Aula móvil en modo oscuro | /mis-cursos/1/aula (200) | Oscuro, 780 × 1688 |
| [23-error-404.png](23-error-404.png) | Página de error 404 | /cursos/999999 (404) | Claro, 2880 × 2000 |
| [24-error-403.png](24-error-403.png) | Página de error 403 | /administracion-global (403) | Claro, 2880 × 2000 |
| [25-ficha-con-costo.png](25-ficha-con-costo.png) | Ficha de edición con precio | /cursos/8 (200) | Claro, 2880 × 2000 |
| [26-instructor.png](26-instructor.png) | Mi cuenta del Instructor | /mi-cuenta (200) | Claro, 2880 × 2000 |

## Comprobaciones

- Los registros administrativos completaron cuatro invitaciones en Mailpit. La consulta verificó remitente, MIME y enlace directo. La captura muestra la bandeja y conserva los mensajes cerrados.
- El caso web comprueba el acceso por titularidad, la confirmación gratuita, el rechazo por falta de cupo, la cancelación y la reasignación a otro participante. Consulte la salida de pruebas HTTP.
- En las vistas capturadas se observaron cero respuestas 5xx y cero desbordes horizontales mayores de 2 px.
- Las lecturas externas se verificaron por HTTPS. El archivo de resultados incluye los reintentos cuando el primer servidor no respondió.
- La ficha con precio muestra el importe. La base de la demostración conserva cero pagos y no se realizaron transacciones.

Las capturas incorporan contenido ficticio. Las evidencias son adelantos locales de la [Issue #7](https://github.com/AzaMoras/memoria-tesis-gestion-cursos/issues/7).

[Salida HTTP](pruebas-http.txt) · [Verificación de enlaces](enlaces-https.txt) · [Inventario de cursos](oferta.md)

## Recorrido adicional entre portales

[13 capturas de la publicaci?n, inscripci?n, acceso y cancelaci?n](portales/INVENTARIO.md).
