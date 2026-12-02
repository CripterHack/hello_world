# HELLO WORLD · 2021

![Vista previa del calendario sintético HELLO WORLD de 2021](hello-world.svg)

**Arte generado con fechas históricas; no representa trabajo realizado en 2021.**

El diseño activo contiene **98 commits vacíos**, uno por píxel, desde el **domingo 7 de febrero de 2021** hasta el **miércoles 1 de diciembre de 2021**, siempre a las **12:00 UTC**. Las letras ocupan cinco filas (domingo a jueves) y caben completamente en el calendario de 2021. El SVG es una vista previa independiente, no una captura del perfil de GitHub.

## Estado

- `dates.json`, `hello-world.svg` y `generate.py` describen la versión activa `hello-world-2021-02-07-v1`.
- Ocho pruebas validan las 98 fechas, la geometría, las fechas y la identidad de autor y committer, la copia exacta del archivo de 2015, la prevención de duplicados y los bloqueos de seguridad (árbol sucio, rama equivocada, rama atrasada, sin remoto, identidad ausente).
- Antes de publicar, una consulta GraphQL devolvió **0 contribuciones en 2021**. Los 98 commits de 2021 se generaron sobre el commit de migración y se publicaron con un push fast-forward sin `--force`; el calendario de 2021 ya devuelve **98 contribuciones en 98 días** (detalle en «Verificación en GitHub»).
- La versión fallida de 2015 se conserva en el historial y su SVG queda archivado byte a byte en `archive/hello-world-2015.svg` (blob `4230e87`).

## Por qué se sustituyó 2015

No fue posible conseguir que GitHub mostrara la figura de 2015, aun después de más de 45 días. La comprobación técnica dejó estos hechos:

- Los 98 commits de 2015 están publicados en `master`, en este repositorio público e independiente.
- GitHub atribuye al usuario `CripterHack` tanto el autor como el committer del [último píxel de 2015](https://github.com/CripterHack/hello_world/commit/df4276605e348229f67dde8b28ed052904290950), y sus fechas Git son `2015-12-02T12:00:00Z`.
- La consulta actual del calendario de contribuciones de 2015 devolvió solo **una** contribución, en `2015-02-07`; no devolvió los 98 píxeles publicados.

No hay una causa definitiva verificable expuesta por GitHub para este caso, por lo que este repositorio no afirma una. GitHub documenta que los commits cuentan cuando usan un correo asociado a la cuenta, pertenecen a un repositorio independiente y están en la rama predeterminada o `gh-pages`; en el perfil se usa la fecha de autor y su zona horaria.[1] GitHub también indica que una actualización normal puede tardar hasta 24 horas y enumera las vías de diagnóstico para contribuciones ausentes.[2]

Se eligió 2021 porque es posterior a la creación de la cuenta y una consulta GraphQL del 2 de diciembre de 2026 devolvió **0 contribuciones** en ese año. El generador usa la misma identidad Git configurada localmente y fija **ambas** fechas (`GIT_AUTHOR_DATE` y `GIT_COMMITTER_DATE`) a las 12:00 UTC para cada píxel. Así, la autoría y la fecha de commit quedan coherentes con 2021; GitHub usa la fecha de autor para el perfil.[1]

## Archivos

- `dates.json`: manifiesto de 98 fechas y coordenadas de la versión activa; domingo = `0` y la cuadrícula comienza el 27/12/2020.
- `generate.py`: generador Python sin dependencias de terceras partes ni llamadas de red; requiere Git. En Windows localiza Git nativo; `GIT_EXECUTABLE` permite indicar una ruta alternativa si hace falta.
- `test_generate.py`: verifica calendario, artefactos generados, copia exacta del archivo de 2015, preservación de historial, bloqueos de seguridad y detección de duplicados.
- `hello-world.svg`: vista previa generada para 2021.
- `archive/hello-world-2015.svg`: copia byte a byte de la vista previa anterior; el manifiesto y los commits de 2015 siguen disponibles en el [commit de preservación](https://github.com/CripterHack/hello_world/tree/39d3de62313678e140f4e6d6b97c39fb34f9596c).

## Pruebas y vista previa

Se requiere Python 3 y Git:

```sh
python3 -m unittest -v test_generate.py
python3 generate.py --output /tmp/hello-world-2021-preview
```

La carpeta de salida no debe contener ya `dates.json` o `hello-world.svg`: el generador rechaza sobrescribir esos artefactos.

## Publicar los commits de 2021

La operación añade únicamente commits vacíos, **sin firma** (`commit.gpgsign=false` para estos commits, igual que todos los commits existentes del repositorio), y nunca publica por sí sola. Antes de ejecutarla confirma que `master` es la rama predeterminada, que `git config user.email` es un correo asociado a `CripterHack` y que los cambios del repositorio están **confirmados**: el generador rechaza un árbol con cambios pendientes, una rama distinta de `master`/`main`, la ausencia de `origin/<rama>` o una rama local atrasada respecto del remoto.

```sh
git switch master
git pull --ff-only
python3 -m unittest -v test_generate.py
python3 generate.py --append-history "$PWD"
git log -98 --format='%h %aI %cI %G? %s'
git push origin master
```

Si Git falla a mitad de la generación, el script imprime el HEAD original y el comando `git reset --hard <HEAD original>` para deshacer solo esa ejecución; nada se publica automáticamente. El generador rechaza repetir `hello-world-2021-02-07-v1`, incluso si detecta solo una parte de sus commits. Revisa el `git log` antes del push y no uses `--force`.

## Verificación en GitHub

Comprobado el 2 de diciembre de 2026, inmediatamente después del push fast-forward `39d3de6..08a2ff5` (sin esperar las 24 horas):

- La punta de `master` en GitHub es el último píxel, [`08a2ff5`](https://github.com/CripterHack/hello_world/commit/08a2ff5463858c1a070eef6dd09a34a5cb57d854); el primero es [`ae5b151`](https://github.com/CripterHack/hello_world/commit/ae5b1515623200178d0b833247ac469b203d3ff4).
- La API REST devuelve **98 commits** en `master` con fecha de commit en 2021; los 98 tienen a `CripterHack` como autor y como committer, con fecha de autor igual a la del manifiesto (`2021-02-07T12:00:00Z` … `2021-12-01T12:00:00Z`).
- El calendario de contribuciones GraphQL de 2021 devolvió **98 contribuciones en 98 días distintos**, con el mismo conjunto de fechas que `dates.json` y un commit por día.
- Control: el calendario de 2015 sigue devolviendo **1 contribución** (`2015-02-07`) con los 98 commits de 2015 publicados y atribuidos a la cuenta; no cambió con el tiempo.

La vista del perfil combina cualquier otra actividad de la cuenta en 2021; si aparece, puede alterar los colores o añadir puntos ajenos al SVG. La interfaz puede tardar hasta 24 horas en refrescar el grafo aunque la API ya lo refleje.[2]

## Sources

[1] https://docs.github.com/en/account-and-profile/reference/profile-contributions-reference — GitHub Docs: Profile contributions reference
[2] https://docs.github.com/en/account-and-profile/how-tos/contribution-settings/troubleshooting-missing-contributions — GitHub Docs: Troubleshooting missing contributions
