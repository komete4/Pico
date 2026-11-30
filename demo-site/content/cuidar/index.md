---
Title: Cuidar el sitio
Description: Mantén un Pico pequeño con copias, actualizaciones separadas, diagnóstico y publicación revisada.
Language: es
Translations:
  en: "en/maintain/index"
  es: "cuidar/index"
---

# Publicar y poder volver.

La sencillez de Pico ayuda a conservar una web: puedes guardar sus archivos,
leerlos con otro editor y restaurarlos sin exportar una base de datos. Sigue
haciendo falta una rutina de mantenimiento y alguien que conozca qué carpeta
está publicada.

- [Seguridad y límites](%base_url%?cuidar/seguridad): qué protege el servidor y en quién confía el motor.
- [Copias, migración y rollback](%base_url%?cuidar/copias-y-migracion): conservar una versión que funcione.
- [Diagnóstico](%base_url%?cuidar/diagnostico): resolver fallos desde lo observable.
- [Publicar con humanos y agentes](%base_url%?cuidar/publicar-con-agentes): revisar archivos sin añadir IA al núcleo.

Para tu primera prueba, cambia una frase, crea una página, revisa el resultado
y restaura la copia. Ese ejercicio enseña también cómo recuperar una edición
equivocada. Actualizar PHP, el motor o un plugin merece una prueba separada;
mezclar todos esos cambios hace más difícil encontrar la causa de un fallo.

La observación de una persona principiante sigue pendiente hasta que se haga y
se registre. El sitio se ha observado accesible en `https://pico.gks.es/`, pero
esa observación no identifica el commit, el hash del paquete ni el PHP desplegado.
Este manual y sus comprobaciones automáticas no cierran por sí solos R16.
