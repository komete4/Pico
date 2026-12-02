# Pico Local para Windows x64 — prototipo de revisión

[English](PICO-LOCAL.md) · [Issue #21](https://github.com/komete4/Pico/issues/21)

## Resultado en VM Windows limpia · 02/12/2026

El **ZIP completo privado exacto** de la receta `37cf249`, SHA-256
`04d16f84f939aa8918c91e0b77d463239b070e9ece345ad7f3030141f468f457`,
superó el primer arranque **con la red de la VM desconectada antes de abrirlo**.
Se instaló Windows 11 Enterprise Evaluation x64 26H2 desde cero, compilación
**26300.9457**. La [captura de winver](metrics/pico-local-clean-win11-20261202/windows-version.png)
corrobora edición/versión/build; la evidencia conserva las etiquetas antiguas
del registro y del build base del escritorio. No se activó la evaluación:
el escritorio indica «Windows License is expired». No se eludió la activación;
es una prueba temporal de esa imagen de evaluación, sin cobertura de Windows
retail ni de uso prolongado de la evaluación.
La cuenta estándar `pico` no tenía token administrador, PHP en
PATH ni `vcruntime140.dll` de sistema. Se observaron extracción con el Explorador,
doble clic, apertura automática de Edge, edición y guardado con Bloc de notas,
refresco y persistencia después de cerrar y volver a abrir Pico. No apareció
UAC, instalador de runtime ni aviso del cortafuegos. Sí aparecieron la bienvenida
inicial de Edge y el aviso de guardado automático del Bloc de notas.

El listener fue `127.0.0.1:8139`; PHP cargó el CRT de la carpeta del kit.
Contenido/configuración/vendor privados devolvieron 403; páginas inexistentes
query/directas, 404. El hash del Markdown editado fue idéntico tras reabrir.
Consulta la [evidencia reproducible](metrics/pico-local-clean-win11-20261202/result.json)
y las capturas del [guardado en Bloc de notas](metrics/pico-local-clean-win11-20261202/complete-notepad-saved.png)
y de la [web reabierta sin red](metrics/pico-local-clean-win11-20261202/complete-reopened-offline.png).

Para mantenedores, el [observador opcional exacto](metrics/pico-local-clean-win11-20261202/observe-windows.ps1)
usa Windows PowerShell/.NET y COM1 virtual a 115200 baudios. Se ejecuta como
cuenta estándar antes de Pico y registra JSONL en `Desktop/Pico-validation`
y en la consola serie. Sólo acepta `inventory`, `archives`, `checks` y
`close-observer`; no puede iniciar Pico ni editar contenido. Esos pasos GUI
se observaron por separado. Es herramienta de prueba, fuera de ambos ZIP.
El `SHA256SUMS` adjunto conserva los bytes de evidencia entre checkouts Git.

Tras restaurar la instantánea anterior a Pico, el **ligero publicado**
`70fa3ebc…cedd` rechazó correctamente el arranque por faltar el CRT de sistema
documentado. Mostró el enlace al instalador oficial Microsoft; Pico no lo
instaló ni solicitó elevación. Es un fallo de prerrequisito, no una prueba
satisfactoria de edición/reinicio offline del ligero. No se instaló CRT manualmente.

Los ZIP se transfirieron sin cambios mediante un medio virtual de sólo lectura,
se verificaron dentro de Windows y se extrajeron con el Explorador en rutas
del usuario con espacios. Esto **no** prueba descarga en navegador/Mark-of-the-Web,
ruta con acentos en esta VM, uso por un principiante ni todas las ediciones o
políticas Windows. Las pruebas anteriores del equipo preparado siguen separadas.
Se conservan la VM apagada y las instantáneas limpia y del completo validado.

**Publicación del completo: pendiente.** Queda acreditada la condición offline
en esta imagen; siguen sin resolverse [la licencia del distribuidor CRT y la
vía de fuentes/relink LGPL](PICO-LOCAL-RUNTIME.md#complete-format-checked-materials-and-publication-conditions).
El éxito funcional no acredita derechos de redistribución.

## Publicación experimental del ligero autorizada

El propietario autorizó publicar **Pico Local 0.1.0-alpha.1 para Windows x64**
sin VM limpia, indicando expresamente esa limitación. Sólo el perfil ligero:
misma beta nativa, lanzador MIT y avisos de las librerías, sin binarios PHP ni
Microsoft dentro del ZIP original. El primer uso sigue necesitando Internet
y CRT x64 compatible instalado. Al publicarlo no había prueba en VM limpia;
el resultado posterior de arriba registra el CRT ausente. Sigue sin comprobarse
un reinicio satisfactorio del ligero sin red en una imagen limpia que cumpla
su prerrequisito.

Desde el **commit integrado** limpio, conserva el hash nativo fijado y usa una
salida nueva:

```powershell
python scripts/build-local-alternative.py --experimental `
  --native C:\pico-inputs\pico-revival-0.1.0-beta.1.zip `
  --output artifacts\pico-local-public
```

Genera `pico-local-0.1.0-alpha.1-windows-x64-light.zip`, con licencias/avisos en
la raíz e instrucciones EN/ES experimentales, y rechaza builds sucios.
Conservamos el modo privado y los candidatos históricos congelados. Completo
PHP/CRT y WASM siguen privados hasta cumplir sus requisitos independientes.

## Revisión anterior de dos candidatos · 02/12/2026

**PHP nativo es la vía Windows; la publicación queda para revisión del dueño.**
El [registro de los dos candidatos](metrics/pico-local-native-candidates/decision.json)
identifica ZIPs privados, tamaños de descarga/disco y comprobaciones. Los
paquetes anteriores de `2923215` y `0327e6f` conservan sus nombres, hashes y
evidencias; los candidatos nuevos no se atribuyen sus resultados.

| Candidato | Primer uso | Requisito/límite |
| --- | --- | --- |
| Ligero | Descomprimir, doble clic en Iniciar Pico; descarga y verifica PHP automáticamente una vez. | CRT de sistema compatible ya instalado e Internet inicial. No instala Microsoft automáticamente. |
| Completo | Descomprimir, doble clic en Iniciar Pico; incluye PHP y CRT local fijado. | Se prepara para probar el primer arranque sin red en Windows 11; siguen pendientes esa prueba limpia y los requisitos de redistribución CRT/LGPL. |

Ambos conservan la misma beta nativa, tema, siete librerías y configuración
local inicial. No reinician `web`. El ligero comprueba primero el puerto y
recupera su descarga parcial marcada tras una interrupción; verifica SHA-256
completo antes de extraer. Rechaza carpetas ajenas o sin marcador en vez de
borrarlas. Si el proceso termina justo entre crear su carpeta y escribir el
marcador, conserva esa carpeta por seguridad; hace falta extraer un kit nuevo
y trasladar la copia de `web`. No se promete recuperar cualquier interrupción.

**Recomendación:** revisar primero el ligero para publicación experimental,
tras aceptar su requisito CRT y comprobar Windows limpio. Evita redistribuir
PHP/CRT desde Pico. No presentarlo como universalmente libre de prerrequisitos
o ayuda administrativa. El completo se acerca al objetivo inicial sin conexión,
pero debe seguir privado hasta resolver redistribución y validación limpia.
Este seguimiento no publica ninguno de los dos ZIP nativos.

Equipo actual: Windows 11 Pro x64 `10.0.26300`, cuenta `WIN11-WORK\komet`, sin
elevar y sin SID Administradores en el token. CRT `14.44.35211.0` ya presente;
no sabemos si venía de fábrica. Al preparar esos candidatos no había VM limpia
ni inventario de runtimes de fábrica. Consulta el
[registro del equipo y aceptación](metrics/pico-local-native-candidates/host.json).

## Revisión anterior de publicación

**Publicación pendiente.** El ZIP autocontenido sigue privado. La
[revisión actualizada del runtime](PICO-LOCAL-RUNTIME.md) separa las condiciones
de las licencias de lo que falta acreditar: la licencia y condiciones de
redistribución del titular para Microsoft CRT, y una vía completa y utilizable
de fuentes/relink LGPL. LGPL no exige siempre objetos ni una reconstrucción
idéntica byte a byte. El titular o su asesor deben resolver esas preguntas
concretas; no se concluye que PHP no pueda redistribuirse ni que sea obligatorio
comprar Visual Studio.

Manu [confirmó el arranque a la primera en otro portátil Windows](metrics/pico-local-publication/owner-laptop.json):
descomprimir y hacer doble clic, sin instalar nada adicional. **No** editó
Markdown en ese portátil. No conocemos su versión de Windows, un hash medido
del ZIP ni el runtime que tenía previamente. Es evidencia de arranque
comunicada por el propietario, distinta de las 25 pruebas del equipo de
desarrollo y de una validación sobre Windows limpio.

El perfil **con descarga oficial** distribuye
sólo Pico y las fuentes de lanzador/preparador. Obtiene el PHP fijado directamente
desde su origen HTTPS oficial en la máquina del usuario y utiliza un runtime
Microsoft x64 compatible existente en System32. No redistribuye esos binarios,
no copia DLL del sistema ni ejecuta o acepta el instalador de Microsoft. Si
falta el requisito, el usuario debe obtener el instalador oficial, revisar sus
términos y posiblemente pedir aprobación de administrador. Por tanto, es un
perfil para un equipo preparado, no la promesa universal original de
descomprimir/arrancar sin prerrequisitos ni administrador.

Consulta sus instrucciones [EN](../../distribution/local/ALTERNATIVE-START.md) /
[ES](../../distribution/local/ALTERNATIVE-LEEME.md) y el
[registro anterior de decisión y evidencias](metrics/pico-local-publication/decision.json).
Ese ZIP también sigue privado: el éxito en un equipo preparado no valida la
instalación del requisito ausente ni el flujo completo de Windows limpio,
descarga HTTPS, extracción con Explorador y edición con Bloc de notas. Este
seguimiento no declara publicable la alternativa.

### Reproducir el candidato separado con descarga oficial

Desde su commit de receta limpio, usa Python 3.12+ y Git en el equipo de
mantenimiento. El único archivo de entrada es el ZIP nativo publicado de la
beta, con SHA-256
`d7b859648a19dc108c164652e0559ae23f7468f5bb223bb1d54b7a75d726f811`:

```powershell
python scripts/build-local-alternative.py --internal-prototype `
  --native C:\pico-inputs\pico-revival-0.1.0-beta.1.zip `
  --output artifacts\local-official-review
python tests/local-windows.py --profile official-download `
  --archive artifacts\local-official-review\pico-local-official-inputs-candidate-0.1.0-beta.1-windows-x64.zip `
  --sha256 <hash-del-ZIP-en-SHA256SUMS> `
  --output artifacts\local-official-review\windows-test.json
```

Elige una carpeta de salida nueva para cada build/prueba. La prueba Windows
necesita una sesión x64 sin elevar, CRT compatible **ya instalado** y el puerto
8139 libre. La primera preparación descarga realmente PHP por HTTPS; las
siguientes verifican los archivos existentes sin necesitar el ZIP en caché.
Comprueba un hash incorrecto, destino modificado, perfil inválido/ausente,
25 respuestas HTTP, edición de contenido/configuración, persistencia y cierre
seguro. La automatización por terminal no acredita Explorador, Bloc de notas,
SmartScreen ni la instalación de un CRT ausente. El registro de decisión fija
el ZIP probado, commit limpio, reproducibilidad y pasos manuales pendientes;
el ZIP no se adjunta a la PR ni a CI.

Para el primer arranque automático, fallo e interrupción de descarga y
reintento del ligero:

```powershell
python tests/local-download-failures.py `
  --archive artifacts\local-official-review\pico-local-official-inputs-candidate-0.1.0-beta.1-windows-x64.zip `
  --sha256 <hash-del-ZIP-en-SHA256SUMS> `
  --output 'artifacts\fallos descarga á'
```

Un proxy CONNECT local deniega la preparación o transmite el TLS oficial sin
modificarlo, despacio para interrumpir una descarga real. No cambia proxy de
sistema, URL/hash, certificados ni adaptadores. El siguiente **Iniciar Pico**
recupera el parcial propio y sirve la web; después arranca preparado sin nuevas
peticiones al proxy denegador. Son pruebas de fallo/reintento, no una prueba
del equipo completamente desconectado.

El completo se construye con el comando existente
`scripts/build-local.py --internal-prototype` indicado más abajo y se prueba
con `tests/local-windows.py --profile self-contained`. Conserva fuentes,
avisos y CRT local; no ejecuta descargador ni instalador y sigue privado.

### Protocolo Windows limpio y cobertura restante

El [inventario anterior](metrics/pico-local-publication/host.json) no encontró
VM limpia local/cloud. La prueba posterior autorizada en Proxmox figura arriba.
Para otras imágenes y la cobertura pendiente, quien revise debe:

1. Registrar edición/build/x64 de Windows, usuario normal y CRT presente.
   Descargar el **candidato exacto** por HTTPS privado autenticado, medir su
   SHA-256 y registrar los avisos de descarga/SmartScreen sin saltárselos.
2. Guardar una instantánea **antes de ejecutar ambos candidatos** y registrar
   el CRT de fábrica de esa imagen. Extraer con Explorador en una ruta editable
   con espacios y acentos.
3. Ligero: con Internet, doble clic en **Iniciar Pico**, sin preparación manual
   de PHP. Registrar descarga, hash, avisos y navegador listo. Si falta CRT,
   comprobar el mensaje y el flujo oficial Microsoft/términos/UAC y registrar
   por separado la ayuda de administrador que haga falta.
4. Editar `web/content/index.md` con Bloc de notas, guardar UTF-8 y refrescar.
   Crear `web/content/notes/day.md` (sin `.txt`) y abrir `/?notes/day`.
5. Parar con Intro, **desconectar la red de la VM**, reabrir y comprobar que
   permite editar/guardar/refrescar, conserva contenido/configuración y no
   descarga otra vez. Para el completo, restaurar la instantánea original,
   disponer del ZIP verificado sin instalar runtimes y desconectar Internet
   **antes del primer arranque**. Repetir edición y comprobaciones de rutas.
6. Confirmar 404 en página inexistente query/directa, 403 para contenido/
   configuración privados y error de puerto ocupado sin detener la otra app.
7. Conservar hashes, capturas, acciones/tiempos reales, ayuda y errores. El
   aprobado requiere observar el flujo GUI y conservar los archivos editados;
   HTTP por sí solo no basta. Mantener #21 y el ZIP privados hasta revisar.

Usar la **misma cuenta estándar e imagen de fábrica**, restaurando la
instantánea entre pruebas. Registrar edición/build de Windows, cuenta/grupos/
elevación, ausencia/versión de CRT de fábrica, hash del candidato, acciones
manuales, bytes descargados/disco, avisos UAC/SmartScreen/políticas, estado del
adaptador desconectado y cada resultado. El resultado de arriba ya acredita
permisos estándar y primer arranque offline del completo en una imagen limpia;
no debe extrapolarse a la cobertura restante.

Para el perfil autocontenido, este procedimiento no sustituye los requisitos
Microsoft/LGPL pendientes. Elegir un perfil público con prerrequisitos también
supone aceptar expresamente esa diferencia respecto al objetivo portátil.

## Prototipo interno autocontenido original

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
**no equivale a probar un Windows x64 limpio**. El resultado posterior de arriba
añade una imagen limpia; siguen pendientes ZIP descargado/SmartScreen, políticas
corporativas, una sesión independiente con un principiante y la autorización de
redistribución del completo.

Esta PR no modifica la web, el README general, el roadmap, ninguna release ni
cierra la issue. Primero corresponde revisar el código y las evidencias.
