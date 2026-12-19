# Inventario de evidencias funcionales del portal público

Bloque 01 de la Issue #7 de AzaMoras/memoria-tesis-gestion-cursos.

## Verificación del 16 de diciembre de 2026

La copia local del sistema estaba en `main`, commit `929e1174b5ef3873c98e2af47b31e73a4d458c8e`. El entorno previsto era Aula Verde en Docker local, con el portal en `127.0.0.1:8080` según `compose.yaml`. Las solicitudes GET a `/` y `/cursos` no establecieron conexión. El motor de Docker Desktop tampoco respondió. Por ello, el commit solo pudo verificarse en Git y la versión servida quedó sin comprobar.

Se revisaron `tesis.tex`, los capítulos 3 y 4 y `capitulos/anexos.tex`. El capítulo 3 describe el portal público y el capítulo 4 registra pruebas previas sobre catálogo y oferta. Los resultados históricos quedan como referencia documental.

## Imágenes registradas

0 archivos PNG. No hubo sesión de captura ni imágenes para revisar por legibilidad o privacidad. La carpeta prevista para las capturas es `01-portal-publico/`. Cada imagen deberá registrar archivo, funcionalidad, ruta pública sin datos sensibles, fecha, commit servido, resolución, tema y entorno.

## Funcionalidades sin evidencia visual

| Funcionalidad | Ruta | Verificación en el código de referencia |
| --- | --- | --- |
| Inicio | `/` | `InicioController` consulta cursos con oferta para la sección de destacados. |
| Catálogo y estado vacío | `/cursos` | La vista del catálogo contempla resultados y un estado vacío. |
| Filtros del catálogo | `/cursos` | La vista contiene un formulario GET de búsqueda y filtros. Falta observar sus resultados. |
| Ficha de un curso publicado | `/cursos/{curso}` | La ruta de detalle y su vista contemplan descripción, objetivos y requisitos. |
| Oferta disponible o ficha sin oferta | `/cursos/{curso}` | La ficha contempla ediciones y grupos, así como el aviso cuando no hay ediciones abiertas. |

Las capturas previstas son de 1440 × 900 en escritorio, preferentemente en tema claro, y de 390 × 844 para inicio y catálogo en móvil. La disponibilidad de cursos representativos quedó sin determinar. Si el portal vuelve a estar disponible y se confirma que faltan, se propone revisar previamente un entorno aislado con el mismo commit, un puerto y volúmenes propios, base separada y datos ficticios identificables. Los casos propuestos son un curso publicado con oferta vigente y otro publicado sin ediciones abiertas. No se creó ningún entorno ni se cargaron datos.
