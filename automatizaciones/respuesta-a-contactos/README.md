# Respuesta inmediata a contactos

Un formulario llega, se apunta, se clasifica y se contesta sin que nadie tenga que estar delante.

```mermaid
flowchart LR
    A[Formulario web] --> B{¿Correo válido y<br>sin trampa antispam?}
    B -- no --> X[Se descarta]
    B -- sí --> C[Limpiar los datos]
    C --> D[Clasificar con IA]
    D --> E[(Hoja Contactos)]
    E --> F[Correo al cliente<br>si no es spam]
    E --> G[Aviso al comercial<br>si es venta o urgente]
    D -. la IA falla .-> H[Sigue como<br>«sin clasificar»]
    H --> E
```

## Montaje

1. Importa [`blueprint.json`](blueprint.json) y crea un webhook en el primer módulo.
2. Crea una hoja con una pestaña **Contactos** y pega la cabecera de [`hoja-contactos.tsv`](hoja-contactos.tsv).
3. En **Clasificar con IA**, elige el proveedor de IA de Make o el tuyo, y un modelo.
4. Conecta Gmail y Google Sheets, y sustituye los marcadores.
5. Envía estos campos al webhook: `nombre`, `email`, `empresa`, `telefono`, `mensaje`, `privacidad` y `web`.

El campo `web` es la trampa: ocúltalo en el formulario con CSS. Las personas lo dejan vacío y muchos robots lo rellenan.

## Prueba

[`ejemplos.json`](ejemplos.json) trae ocho casos ficticios con el resultado esperado. Entre ellos, un cliente con prisa, publicidad, un robot y un fallo de la IA. Para probar uno, envía el contenido de `formulario` y usa tu propio correo como destinatario.

## Decisiones

- **La respuesta automática no copia nada del formulario.** Así nadie puede usarla para enviar su texto a terceros desde tu correo.
- **Si la IA falla, el contacto no se pierde.** Se apunta como «sin clasificar» y el comercial recibe el aviso.
- **La hoja guarda el texto tal cual.** Un mensaje que empiece por `=` no se ejecuta como fórmula.
- **Si falla la hoja**, Make guarda la ejecución y la repite hasta tres veces, cada 15 minutos.

La hoja funciona como un CRM sencillo. Si usas otro, cambia el módulo **Apuntar en la hoja de contactos** por el de tu CRM.
