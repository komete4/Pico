# Pico Local — candidato con descarga oficial

**Candidato privado, no aprobado para publicación.** Es un perfil distinto del
ZIP interno autocontenido. Incluye Pico y el lanzador, **no los binarios de PHP
ni del runtime de Microsoft**. No copies sus archivos encima de otro kit.

## Antes de empezar

Necesitas Windows 11 x64, Windows PowerShell 5.1 y una carpeta que puedas editar.
Debe estar instalado un runtime Microsoft Visual C++ x64 compatible. El mínimo
conservador probado es `VCRUNTIME140.dll` **14.44.35211.0** en System32; eso no
afirma cuál es la versión más antigua que PHP podría admitir.

Si falta, obtén el runtime directamente desde las
[descargas oficiales de Visual C++ de Microsoft](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist?view=msvc-170).
Revisa tú sus términos. El instalador puede pedir aprobación de administrador.
Pico no lo instala, no acepta su licencia ni copia sus DLL. Si hace falta,
consulta a quien administre tu equipo. Este perfil **no** promete funcionar
en todo Windows recién instalado sin preparación ni ayuda de administrador.

## Preparar PHP, una vez

1. Extrae el ZIP completo en una carpeta nueva donde puedas escribir.
2. Con Internet, haz doble clic en **Obtener PHP.cmd**. Descarga el archivo
   oficial fijado de PHP **8.4.28 NTS VS17 x64** desde `downloads.php.net` y
   comprueba su SHA-256 antes de extraer los archivos seleccionados. No instala
   PHP en el sistema ni cambia el PATH. Conserva los avisos y el recibo de `runtime/php`.
3. Después haz doble clic en **Iniciar Pico.cmd**. Mantén su ventana abierta.

El SHA-256 del archivo de PHP es
`c1f9280588b7b6ad7b518969022f0b0175f106fab9d0639ad0e4ce7cd47ac1ed`.
PHP se obtiene directamente de su proveedor, no de un espejo de Pico. Si falla
la descarga o la comprobación, detente y lee el error; no omitas la validación
del certificado ni sustituyas el hash. Preparar PHP no sobrescribe tu web.

## Escribir y ver

El navegador se abre cuando Pico responde en **http://127.0.0.1:8139/**.
Edita `web/content/index.md` con el Bloc de notas, guarda en UTF-8 y refresca.
Para otra página, crea `web/content/hola.md` con este contenido:

```markdown
---
Title: Hola
---

# Mi primera página

Estas son mis palabras.
```

Abre `http://127.0.0.1:8139/?hola`. Para `web/content/notas/dia.md`, usa
`http://127.0.0.1:8139/?notas/dia`. El router también admite rutas directas.
En Guardar como del Bloc de notas, selecciona **Todos los archivos** para
evitar que el nombre termine en `hola.md.txt`.

Las imágenes van en `web/assets`: escribe
`![Describe la imagen](%assets_url%/foto.jpg)`. Cambia `site_title` en
`web/config/config.yml` para dar nombre al sitio. El tema inicial es `default`;
los temas opcionales compatibles van en `web/themes` y requieren sus pruebas.

Para detenerlo, pulsa **Intro** en la ventana del lanzador. Si el puerto 8139
está ocupado, informa del error y no detiene la otra aplicación. Sólo escucha
en este equipo y nunca reinicia tus Markdown ni configuración. No expongas
este servidor de desarrollo a Internet.

Después de preparar PHP, los arranques normales no necesitan descargarlo.
Respalda o traslada toda la carpeta `web` con Pico detenido. Para un hosting PHP
compatible, copia `web`, configura su `base_url` pública y sigue `web/INSTALL.md`
para protegerla. Mantén el runtime y el preparador fuera de la raíz pública.
Para probar otro kit local, extráelo aparte y mueve una copia de tu carpeta
`web` existente completa; nunca extraigas contenido de ejemplo sobre tu trabajo.

Este flujo se evalúa por separado del objetivo portátil original. Consulta
las evidencias del candidato: un equipo de desarrollo preparado no es un
Windows limpio. Siguen pendientes, mientras no se observen, el ZIP descargado/
SmartScreen, la extracción con el Explorador, la edición con Bloc de notas y
reinicio por un usuario normal en una imagen limpia, y la instalación cuando
falta el CRT.
