---
Title: Entender YAML
Description: Aprende la sintaxis YAML usada por Pico, sus tipos de datos y los errores más frecuentes del front matter.
Language: es
Translations:
    en: en/learn/yaml
    es: aprender/yaml
---

# Se llama YAML.

YAML es un formato de datos legible. Su nombre se escribe **YAML**, no YALM.
En Pico aparece en dos lugares: los archivos de configuración y el bloque
inicial de metadatos de cada página. Se parece a una lista de propiedades,
pero la sangría, los tipos y las comillas tienen significado.

## El bloque inicial de una página

```markdown
---
Title: Mi guía de Pico
Description: Aprender a publicar archivos de texto.
Hidden: false
---

# Aquí empieza el artículo.
```

La primera línea del archivo debe abrir el bloque con `---`; otra línea igual
lo cierra. No pongas un párrafo antes. El bloque se llama *front matter*: no
aparece como texto del artículo. En cambio, `config/config.yml` contiene YAML
sin esos delimitadores y no lleva cuerpo Markdown.

Cada propiedad usa `clave: valor`. Deja un espacio después de los dos puntos.
Las claves conocidas son, por ejemplo, `Title`, `Description` y `Hidden`, con
esa escritura. Pico las convierte en `meta.title`, `meta.description` y
`meta.hidden` para el tema. Las claves personalizadas conservan su nombre y
sólo producen un efecto si una plantilla o extensión las utiliza.

## Textos y comillas

```yaml
Title: 'Pico: una web en archivos'
Description: "Una guía breve para mi primera instalación."
Author: 'Redacción del sitio'
```

Un texto sencillo puede ir sin comillas. Usa comillas cuando contenga una
secuencia ambigua, como dos puntos seguidos de espacio, o cuando quieras
conservarlo claramente como texto. Dentro de comillas simples, una comilla
simple se escribe dos veces: `'La guía d''exemple'`. Las comillas dobles
interpretan escapes como `\n`; no las elijas por costumbre para rutas con barras
invertidas. Los comentarios empiezan con `#` fuera de una cadena.

## Booleanos, números y valores vacíos

```yaml
Hidden: false
Time: 0
Description: 'Una prueba del instante cero.'
```

`true` y `false` son booleanos. `'false'` es una cadena y puede tratarse como
un valor verdadero cuando el código comprueba si está vacía: no sirve para
desactivar `Hidden`. `0` es un número entero; `'0'` es texto. Esto importa en
`Time`, que exige un entero. `null` y `~` representan ausencia de valor;
no son la palabra escrita `'null'`. Consulta las
[fechas](%base_url%?aprender/metadatos-y-fechas) antes de combinar tipos.

## Listas y datos anidados

```yaml
Proyecto:
    nombre: Mi laboratorio
    tareas:
        - Crear una página
        - Restaurar una copia
    publico: false
```

La sangría indica que `nombre`, `tareas` y `publico` pertenecen a `Proyecto`.
Los guiones forman una lista. Usa **espacios, nunca tabuladores**, y conserva
el mismo nivel para propiedades hermanas. Este es YAML válido, pero `Proyecto`
es un dato personalizado: Pico no crea tareas, permisos ni secciones por verlo.
Una plantilla podría leer `meta.Proyecto.nombre`. No confundas
`publico: false` con una protección de acceso.

## Cómo corregir un fallo

Empieza por el último cambio y revisa delimitadores, sangría, comillas y claves
duplicadas. Una descripción con `: ` sin comillas o un tabulador pueden romper
el bloque. Mantén una sola definición de cada clave. No pegues los tres ejemplos
anteriores juntos repitiendo propiedades; elige los valores que necesitas.

El parser Symfony YAML interpreta algunas fechas ISO sin comillas como
marcas de tiempo. Para que una fecha editorial se lea como texto por PHP,
escríbela entre comillas. Un YAML sintácticamente válido también puede tener
un tipo incorrecto para Pico. Si falla una página, revisa el mensaje completo
en tu copia local y consulta [diagnóstico](%base_url%?cuidar/diagnostico).
No actives la depuración pública para enseñar el error a otra persona.

[Siguiente: metadatos y fechas →](%base_url%?aprender/metadatos-y-fechas)
