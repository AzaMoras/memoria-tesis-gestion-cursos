# Evidencias técnicas de Aula Verde

Revisión `929e117`, 17 de diciembre de 2026. Los PNG muestran salidas de comandos obtenidas durante la revisión, presentadas en una página local para facilitar su lectura. Se incluyen las salidas originales.

| Evidencia | Fuente y alcance |
| --- | --- |
| `01-docker.png`, `docker.txt` | `docker compose -p aula-verde-demo-20261217 ps`. Estado y puertos de PHP, MariaDB, trabajador, Mailpit y Nginx. |
| `02-mariadb.png`, `mariadb.txt` | Conteos de datos ficticios en MariaDB 11.8.9, con las inscripciones confirmadas y cancelada. |
| `03-phpunit.png`, `phpunit-aislado.txt` | `php vendor/phpunit/phpunit/phpunit --do-not-cache-result --colors=never` en contenedor sin red, PHP 8.4.28 y SQLite en memoria. Resultado `OK (564 tests, 5087 assertions)`. |
| `04-concurrencia.png`, `concurrencia-mariadb.txt` | `php scripts/probar-concurrencia-cancelacion.php`. Conexiones independientes en una instancia MariaDB 11.8.9 desechable. |
| `integridad.txt` | Comparación de todas las llaves foráneas del esquema con sus filas padre. Las 57 relaciones tuvieron cero filas huérfanas. |
| `diccionario-columnas.csv`, `diccionario-llaves.csv` | Consultas a `information_schema.COLUMNS` y `information_schema.KEY_COLUMN_USAGE`. 358 columnas y 144 filas de detalle de llaves, incluyendo llaves compuestas. |
| `persistencia.txt` | Volúmenes propios de la demo. Se verificaron las inscripciones en nuevas sesiones. |
| `fuentes.md` | Referencias a rutas, controladores, modelos, servicios y middleware de la revisión. |

La instancia principal también respondió en `/`, `/up`, `/cursos` y la interfaz de Mailpit. Hostinger es el alojamiento previsto para producción.

## Seeder y conexi?n entre portales

- [Prueba enfocada con SQLite en memoria](pruebas-seeder.txt). Resultado OK (3 tests, 84 assertions).
- [Seeder ejecutado dos veces en MariaDB desechable](seeder-mariadb.txt). Segunda ejecuci?n sin duplicados ni asignaciones globales.
- [Consulta de los registros reales tras el recorrido](mariadb-portales.txt). El grupo 9 conserva la inscripci?n 4 en estado cancelada.
- [Suite con las pruebas del Seeder](phpunit-con-seeder.txt).
