---
Title: Ficha de proyecto
Description: Una ficha editable para documentar el objetivo y los siguientes pasos de un pequeño sitio de referencia.
Estado: Ejemplo editable
Language: es
Translations:
  en: "en/examples/project"
  es: "ejemplos/proyecto"
---

# Un sitio de referencia en archivos.

**Estado:** %meta.Estado%

Esta ficha es un ejemplo de contenido, no el estado oficial de Pico ni de GKS.
Puedes reutilizar su forma para describir un proyecto pequeño sin instalar una
herramienta de gestión. Conserva una fuente de verdad para el trabajo real:
si ya existe un roadmap, enlázalo en lugar de copiar sus estados en varias páginas.

## Objetivo

Reunir instrucciones que otra persona pueda seguir para instalar, editar y
cuidar una web sencilla. Cada explicación debe llevar a una acción comprobable:
encontrar el archivo, hacer un cambio y verificar su resultado en el navegador.

## Qué contendría una primera versión

- Una portada que explique para quién sirve el sitio.
- Una guía de instalación ajustada al hosting elegido.
- Una página de prueba con enlaces e imagen local.
- Una explicación de copia de seguridad y vuelta atrás.
- Una nota de límites y una vía real para comunicar errores.

## Siguientes acciones

1. Elegir una carpeta y una dirección de laboratorio independientes.
2. Preparar la instalación desde un ZIP cuyo hash se haya comprobado.
3. Escribir una página con palabras propias y observar qué resulta confuso.
4. Restaurar una copia y registrar el resultado sin dar por realizadas pruebas
   que todavía dependan de una persona.

## Cómo está hecha esta ficha

El archivo es `content/ejemplos/proyecto.md`. Su bloque YAML añade una clave
personalizada:

```yaml
Title: Ficha de proyecto
Description: Una ficha breve y editable.
Estado: Ejemplo editable
```

`Estado` no activa un flujo de trabajo. En el cuerpo hemos escrito
<code>**Estado:** &#37;meta.Estado&#37;</code>. Pico sustituye ese marcador escalar
antes de convertir Markdown a HTML; por eso el valor aparece al principio.
Los nombres de claves personalizadas conservan las mayúsculas.

Cambia el valor por `Primera prueba local`, guarda y vuelve a cargar. El texto
debería cambiar sin tocar Twig. Utiliza estos marcadores para contenido que
controlas y revisas; no son una barrera para datos de autores desconocidos.
Para estructuras anidadas o listas personalizadas, una plantilla Twig puede
leer los datos, pero este sustituidor de texto sólo inserta valores escalares
o nulos de primer nivel.

[Ver una entrada con fecha →](%base_url%?ejemplos/diario)
