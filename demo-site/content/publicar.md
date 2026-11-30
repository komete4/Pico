---
Title: Publicar
Description: Crea una página Markdown, guárdala y comprueba el resultado en Pico.
Language: es
Translations:
    en: en/publish
    es: publicar
---

# Una página que puedes tocar.

No hay un botón de publicar. El archivo es la página.

## 1. Haz una copia

Antes de editar, copia la carpeta de tu sitio a un lugar seguro. Mantén esa copia
fuera del directorio publicado.

## 2. Crea `hola.md`

En la carpeta `content`, crea un archivo de texto llamado `hola.md` y pega esto:

```markdown
---
Title: Mi primera página
Description: Una prueba escrita con mis propias palabras.
---

# Hola, mundo.

Acabo de publicar una página con **Markdown**.
```

Guárdalo como UTF-8. Comprueba que no se haya llamado `hola.md.txt`.

## 3. Abre tu página

Refresca la web. **Mi primera página** aparecerá en la navegación de este tema.
Desde la raíz de tu instalación abre `?hola` si `rewrite_url` es `false`.
Con reescritura configurada y comprobada, abre `hola` respecto de esa raíz:
en una copia bajo `/pico/` sería `/pico/hola`. La opción de configuración
no instala por sí sola las reglas del servidor.

Cambia una frase, guarda y vuelve a cargar la página. Para deshacer el cambio,
restaura tu copia. Para retirar una página, mueve su archivo fuera de `content`.

## Si trabajas con un agente

Pídele que escriba sólo el archivo que has elegido, que conserve los metadatos
y que muestre el cambio antes de aceptarlo. Los borradores y las notas privadas
deben permanecer fuera de la carpeta pública.

Pico no recibe claves ni llama a un modelo. El agente escribe Markdown;
Pico se ocupa de mostrarlo.

El ejercicio completo de [tu primera página](%base_url%?aprender/primera-pagina)
añade publicación, retirada, restauración y una nota de lo que has observado.
Puedes continuar con [Markdown](%base_url%?aprender/markdown),
[YAML](%base_url%?aprender/yaml) o los [ejemplos editables](%base_url%?ejemplos).

La [guía técnica de publicación](https://github.com/komete4/Pico/blob/revival/docs/revival/PUBLISHING.md)
conserva el contrato de rutas, metadatos, vista previa y restauración. Su prueba
con una persona sin experiencia sigue pendiente; no hay un tiempo de primera
publicación medido.

[Volver al inicio](%base_url%?es) · [Cómo cuidamos esta recuperación](%base_url%?proyecto)
