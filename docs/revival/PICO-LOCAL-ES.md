# Pico Local para Windows x64 — prototipo de revisión

[English](PICO-LOCAL.md) · [Issue #21](https://github.com/komete4/Pico/issues/21)

El kit funciona como **prototipo interno para revisión**, no como una versión
portátil publicada. Siguen sin acreditarse los derechos de redistribución de
Microsoft CRT ni la evidencia de reconstrucción/relink LGPL. El empaquetador
exige `--internal-prototype` y no tiene modo público. Consulta el
[registro del runtime y sus licencias](PICO-LOCAL-RUNTIME.md).
No subas el ZIP a Releases, artefactos de Actions ni otro alojamiento público.

Reutiliza el paquete nativo **0.1.0-beta.1** de `1c9f353` y PHP oficial
**8.4.28 NTS VS17 x64**, con el tema nativo y las siete librerías existentes.
Sólo inicializa `base_url` en `web/config/config.yml` con
`http://127.0.0.1:8139/`. El motor se conserva. `runtime/preview.php` es el router
del repositorio, con la corrección del 404 de las rutas directas.

## Probar la copia interna

Las instrucciones sencillas van dentro del ZIP:
[LEEME](../../distribution/local/LEEME.md) y [START](../../distribution/local/START.md).
Extrae todo en una carpeta que puedas editar y haz doble clic en **Iniciar
Pico.cmd**. El navegador se abre cuando el PHP propio responde 200. Edita
`web/content/index.md`, guarda y refresca. Para detenerlo, pulsa Intro en la
ventana del lanzador. Un Job Object de Windows también cierra el PHP propio
si termina el lanzador; nunca selecciona procesos PHP ajenos por su nombre.

El usuario necesita Windows x64 con Windows PowerShell 5.1/.NET. El kit no exige
instalar PHP, Composer, Git, Docker ni usar permisos de administrador. El
`.cmd` usa una opción de PowerShell para ese proceso, sin cambiar la política
del equipo. Las políticas de una organización pueden impedirlo. No las debilites
ni expongas este servidor de desarrollo a la red.

El acceso normal usa el puerto fijo 8139. Si está ocupado o reservado, muestra
un error; no elige otro puerto ni detiene la aplicación existente. Mantén la
ventana del lanzador abierta mientras editas. Los logs quedan fuera de la raíz
web, en `runtime/state`. El lanzador no sobrescribe contenido ni configuración.

Las URL documentadas son `/`, `/?hola` y `/?notas/dia`; el router también
admite `/hola` y `/notas/dia`. Una página inexistente devuelve 404 en ambos
formatos. Los archivos de contenido/configuración/PHP/Twig/manifiesto están
protegidos. Las imágenes van en `web/assets`. Puedes respaldar o trasladar
`web` independientemente del runtime; antes de publicarla en un hosting PHP,
cambia `base_url` y sigue `web/INSTALL.md` para proteger el servidor.

## Reconstruir el kit interno

Quien construye el paquete sí necesita **Python 3.12+ y Git**; quien lo usa,
no. Parte del commit limpio que registre el manifiesto del candidato y reúne
en una carpeta privada los archivos originales exactos:

- `pico-revival-0.1.0-beta.1.zip` publicado, SHA-256 `d7b859648a19dc108c164652e0559ae23f7468f5bb223bb1d54b7a75d726f811`.
- ZIP oficial de PHP, ZIP de sus fuentes, fuente de libiconv y SBOM SPDX,
  fijados por URL y hash en `scripts/build-local.py` y el registro del runtime.
- `vcruntime140.dll` y el `license.rtf` inglés original extraídos del instalador
  oficial de Microsoft registrado. Se comprueban los bytes extraídos; el builder
  no descarga, ejecuta ni acepta ese instalador. El hash del DLL es diferente
  al del instalador. La procedencia no acredita derechos de redistribución.

El [comando completo](PICO-LOCAL.md#reproduce-the-internal-package) usa
`scripts/build-local.py --internal-prototype` y esos siete archivos. El destino
debe ser nuevo. Verifica todos los hashes antes de leer ZIPs o crear la salida;
no descarga ni instala nada. Incluye los avisos y fuentes PHP/libiconv sin
declarar resueltos los requisitos LGPL. El SBOM original describe todo el ZIP
de PHP, no sólo los binarios seleccionados para este kit.

Dos construcciones con la misma receta, entradas e implementación de compresión
deben producir los mismos bytes. El manifiesto registra el commit de origen,
las recetas y todos los archivos; `SHA256SUMS` verifica ZIP y manifiesto. El
modo `--allow-dirty` deja expresamente marcada una previsualización interna.

## Pruebas y pendientes

Ejecuta contra **el mismo ZIP revisable**, con su hash real:

```powershell
python tests/local-windows.py --archive artifacts\local-review\pico-local-internal-0.1.0-beta.1-windows-x64.zip --sha256 SHA256_REAL_DEL_ZIP --output artifacts\local-check\evidence.json
```

Comprueba el manifiesto completo, usuario sin elevación, PATH sin PHP/Composer/
Git/Docker, variables INI/proxy externas, espacios y acentos, listener loopback
y DLL CRT cargado desde el kit, edición de Markdown y configuración, páginas
anidadas/con acentos, imágenes, eliminación, archivos privados, 404 query/directo,
puerto ocupado, parada con Intro y terminación abrupta. Reabre y compara todos
los hashes editados de `web`. El doble clic y la apertura real del navegador
se observan aparte. Los tiempos del script miden disponibilidad HTTP/lanzador,
no el tiempo de instalación de una persona.

La [evidencia del candidato](metrics/pico-local/candidate.json) identifica el ZIP
interno congelado y lo comprobado realmente. Aislar el PATH en el equipo actual
**no equivale a probar un Windows x64 limpio**. Quedan pendientes esa imagen
limpia, ZIP descargado/SmartScreen, políticas corporativas, una sesión
independiente con un principiante y la autorización de redistribución pública.

Esta PR no modifica la web, el README general, el roadmap, ninguna release ni
cierra la issue. Primero corresponde revisar el código y las evidencias.
