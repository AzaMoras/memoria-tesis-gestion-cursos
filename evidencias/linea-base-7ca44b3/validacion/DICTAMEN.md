# Validación aislada de Aula Verde

**Dictamen favorable para el candidato integrado.** Ensayo del 27 de diciembre de 2026 sobre `main` `7ca44b304e5ec8f50fbedcba49e2bcd953f0f95a`, con el árbol `82c6b985d4698f081f6b62abfe29ff3643defa95`. El resultado corresponde al entorno aislado.

## Identidad y pruebas

- `main` contiene los merges y los commits de los PR #71 a #76. La corrección `87201cd0be65d6640ba8f1d11811e8ef72c29985` del #73 está en su ascendencia. El modelo y la prueba de regresión coinciden con ese commit.
- Una ejecución completa de PHPUnit con PHP 8.4.25 y SQLite `:memory:` dio `OK (635 tests, 6283 assertions)` en 2 min 17 s. Los 108 paquetes usados coincidieron por versión y referencias con `composer.lock`. Laravel `13.48.0` y PHPUnit `12.5.39`. Pasó el chequeo de requisitos de plataforma de Composer.
- En MariaDB `11.8.9-MariaDB-ubu2404`, el script existente `scripts/check-mariadb.php` instaló desde cero las 50 migraciones. Verificó el seeder, la unicidad de correo, el rechazo de referencias huérfanas y los permisos de la cuenta de aplicación acotados al esquema.

## Restauración y conservación

El dump `mariadb.sql` de `normalizacion-local-20261225-8f905e2` coincidió con el SHA-256 y el tamaño de su manifiesto. La restauración conservó los conteos de las 44 tablas de datos, el historial de las 46 migraciones y los nombres de los tres disparadores documentados en la huella del origen.

Se aplicaron las migraciones `2026_12_23_000001_normalizar_institucion_cursos`, `2026_12_23_000002_normalizar_curso_actividades`, `2026_12_23_000003_normalizar_destinatario_invitaciones` y `2026_12_24_000001_versionar_actividades_academicas`.

Las 44 huellas de filas se conservaron y las tres relaciones lógicas conservaron sus valores antes y después. El cotejo trata aparte las columnas normalizadas y comprueba la institución de cada curso, el curso resuelto de cada actividad y el destinatario resuelto de cada invitación. Se conservó el historial de las 46 migraciones de origen. El respaldo contenía 10 cursos, 13 usuarios y 6 inscripciones. Tenía cero filas en actividades, invitaciones, entregas, evaluaciones, constancias y lista de espera. Los ensayos con datos sintéticos complementan esa cobertura.

| Inventario | Respaldo restaurado | Restauración actualizada | Instalación limpia |
| --- | ---: | ---: | ---: |
| Tablas | 45 | 49 | 49 |
| Migraciones | 46 | 50 | 50 |
| Claves foráneas | 63 | 68 | 68 |
| Disparadores | 3 | 23 | 23 |

La instalación limpia y la restauración actualizada coinciden en tablas, columnas, índices, claves foráneas y definiciones de disparadores. El cotejo de las 68 claves foráneas detectó cero referencias huérfanas en ambos esquemas finales. Las cuatro tablas añadidas son `actividad_versiones`, `actividad_preguntas`, `actividad_opciones` y `entrega_respuestas`.

## Interacciones verificadas

Se aprovechó la cobertura de la suite completa sobre normalización, recorrido académico, gestión de oferta y lista de espera. El escenario adicional sobre MariaDB comprobó en una misma transacción los siguientes cinco resultados.

1. El curso y la institución se resuelven a partir del contexto, y `whereHas` y `withCount` consultan correctamente la actividad.
2. Una revisión posterior conserva la versión del intento y MariaDB rechaza cambiar la referencia de ese intento.
3. Una solicitud activa bloquea la desactivación del grupo sin dejar cambios parciales.
4. Al cerrar el plazo, la espera vence, se desactiva la oferta y se conserva la inscripción confirmada.
5. Después de la baja, el inscrito puede entregar y obtener su resultado con la versión y las respuestas de su intento original.

Los datos sintéticos se retiraron al revertir la transacción del escenario. La MariaDB de ensayo funcionó sin red externa ni puertos publicados, con almacenamiento temporal. El contenedor y sus auxiliares se retiraron al finalizar. `git status --short` quedó sin salida en la copia principal.

## Evidencias

- [Identidad de Git](identidad-git.txt) y [dependencias verificadas](dependencias.txt).
- [Salida de PHPUnit](suite-completa.log), [reporte JUnit](suite-junit.xml) y [casos de los módulos relevantes](cobertura-suite-integrada.txt).
- [Instalación limpia](mariadb-limpia.log), [verificación del respaldo](respaldo-verificado.txt), [cotejo con la huella de origen](cotejo-huella-origen.txt) y [ejecución de las cuatro migraciones](mariadb-actualizacion.log).
- [Cotejo de conservación](cotejo-conservacion.json), [inventario anterior](inventario-antes.json), [inventario de la restauración actualizada](inventario-restaurada-migrada.json) e [inventario de la instalación limpia](inventario-instalacion-limpia.json).
- [Interacciones en MariaDB](mariadb-interacciones.log), [aislamiento](aislamiento.txt) y [retiro del laboratorio](limpieza-mariadb.txt).
- [Instrumentación del cotejo](auditar-mariadb.php), [escenario integrado](interacciones-mariadb.php) y [manifiesto SHA-256](SHA256SUMS).
