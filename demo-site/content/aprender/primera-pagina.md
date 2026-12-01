---
Title: Tu primera página
Description: Crea hola.md, publica un cambio, comprueba la ruta y restaura tu copia sin aprender PHP ni Composer.
Language: es
Translations:
    en: en/learn/first-page
    es: aprender/primera-pagina
---

# Tu primera página, de principio a fin.

Haz este ejercicio en una **copia de laboratorio instalada**, después de seguir
la [guía de instalación](%base_url%?instalar). No edites el ZIP ni el repositorio
original: abre la carpeta extraída que sirve tu web. Si usas un hosting, edita
una copia local y sube el archivo al directorio equivalente mediante el medio
de transferencia que ya tengas configurado.

## 1. Reconoce la carpeta

Busca `content/index.md`. Esa es la portada. Ábrela con un editor de texto,
lee sus primeras líneas y guarda una copia fuera del directorio publicado.
Un procesador de textos que guarde un documento de Word no sirve para esta tarea:
el archivo debe seguir siendo texto UTF-8 con extensión `.md`.

## 2. Escribe `content/hola.md`

```markdown
---
Title: Mi primera página
Description: Una prueba de publicación con Pico.
---

# Hola desde mi carpeta.

Esta página la he escrito en **Markdown**.

## Lo que quiero probar

- Cambiar una frase.
- Volver a cargar la página.
- Restaurar mi copia.
```

Las dos líneas `---` encierran el bloque de metadatos. `Title` es el título que
el tema puede usar en la navegación y en la pestaña; `# Hola desde mi carpeta.`
es el encabezado visible dentro del artículo. Mantenerlos parecidos ayuda al
lector, pero son datos distintos.

Guarda el archivo. En Windows, comprueba que el nombre no sea `hola.md.txt`;
activa la visualización de extensiones si tu explorador las oculta.

## 3. Comprueba el resultado

Abre la raíz de tu sitio y después añade `?hola` a su dirección cuando
`rewrite_url` sea `false`. Si has configurado y verificado la reescritura, la
ruta será `/hola` respecto de esa raíz. En una instalación bajo `/pico/`, sería
`/pico/hola`, no `/hola` desde el dominio. Consulta
[rutas y enlaces](%base_url%?aprender/archivos-y-rutas) si tienes dudas.

El tema nativo muestra automáticamente las páginas visibles en su navegación.
El tema Lab agrupa la documentación por secciones; una página nueva también
puede alcanzarse por su enlace directo. Que un archivo aparezca en el menú es
una decisión del tema, no un paso necesario para que Pico lo publique.

Ahora sustituye una frase, guarda, vuelve a subir el archivo si corresponde y
recarga. No hay botón de publicar: el siguiente renderizado lee el archivo
disponible en el servidor. Si no cambia, comprueba primero que editas la copia
correcta y que no interviene una caché del hosting.

## 4. Deshaz y anota

Restaura el archivo anterior y comprueba la frase original. Para retirar la
página de prueba, mueve `hola.md` **fuera de `content` y del directorio público**.
Su dirección debería responder con la página 404; no basta con quitarla del menú.

Anota qué pasos has hecho sin ayuda, cuáles han requerido una explicación y qué
error apareció. Tu primera instalación técnica es una prueba real de uso, pero
no demuestra por sí sola la experiencia de una persona sin conocimientos técnicos.

[Siguiente: archivos y rutas →](%base_url%?aprender/archivos-y-rutas)
