# Recorrido entre portales

17 de diciembre de 2026. Instancia Docker aislada en 8580, imagen del sistema 929e117, Chrome de escritorio a 2880 ? 2000 p?xeles. Los datos mostrados en las capturas son ficticios.

| Captura | Ruta | Comprobaci?n |
| --- | --- | --- |
| [01-borrador-gestion.png](01-borrador-gestion.png) | /gestion/2/cursos?q=Lectura%20cr%C3%ADtica%20de%20fuentes%20digitales | El administrador ve el curso guardado en borrador. |
| [02-borrador-no-publico.png](02-borrador-no-publico.png) | /cursos?q=Lectura%20cr%C3%ADtica%20de%20fuentes%20digitales | La misma búsqueda pública devuelve cero resultados antes de publicar. |
| [03-publicacion-gestion.png](03-publicacion-gestion.png) | /gestion/2/grupos | El administrador abrió la edición y el grupo desde los formularios de Gestión. |
| [04-mismo-curso-catalogo.png](04-mismo-curso-catalogo.png) | /cursos?q=Lectura%20cr%C3%ADtica%20de%20fuentes%20digitales | El catálogo muestra el mismo identificador de curso publicado. |
| [05-inscripcion-participante.png](05-inscripcion-participante.png) | /mis-cursos | La inscripción gratuita confirmada aparece en Mis cursos. |
| [06-materiales-en-aula.png](06-materiales-en-aula.png) | /mis-cursos/4/aula | La inscripción habilita el aula del titular con tres módulos y enlaces. |
| [07-inscripcion-en-gestion.png](07-inscripcion-en-gestion.png) | /gestion/2/grupos/9 | La misma inscripción se consulta en el listado administrativo del grupo. |
| [08-cuenta-instructor.png](08-cuenta-instructor.png) | /mi-cuenta | Instructor validado puede iniciar sesión y consultar Mi cuenta. |
| [09-restriccion-instructor.png](09-restriccion-instructor.png) | /gestion/2/panel | El servidor devuelve HTTP 403 para la gestión institucional al instructor. |
| [10-restriccion-titularidad.png](10-restriccion-titularidad.png) | /mis-cursos/4/aula | El servidor devuelve HTTP 404 cuando otro participante intenta acceder a la inscripción. |
| [11-cancelacion-gestion.png](11-cancelacion-gestion.png) | /gestion/2/grupos/9?estado=cancelada | La gestión conserva la misma inscripción con estado cancelada. |
| [12-historial-participante.png](12-historial-participante.png) | /mis-cursos | Mis cursos refleja la cancelación sin eliminar el registro. |
| [13-acceso-cancelado.png](13-acceso-cancelado.png) | /mis-cursos/4/aula | El aula anterior devuelve HTTP 403 y deja de mostrar materiales. |

El grupo 9 y la inscripci?n 4 se leen desde el panel institucional y el portal del participante. Los registros de la base confirman que PORTALES-G01 qued? con una inscripci?n cancelada. Consulte [MariaDB despu?s del recorrido](../../../tecnicas/demo-20261217/mariadb-portales.txt) y [las comprobaciones HTTP](../portales-http.txt).
