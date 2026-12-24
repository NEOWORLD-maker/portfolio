# Aviso de errores

Una automatización que falla en silencio es peor que no tenerla. Esta recoge los fallos de todas las demás, los registra y te escribe una vez por problema y hora.

```mermaid
flowchart LR
    A[Otra automatización<br>falla] --> B[Webhook]
    B --> C[Ordenar el fallo<br>y crear su huella]
    C --> D[(¿Ya está en el<br>registro esta hora?)]
    D --> E[(Hoja Errores:<br>siempre se apunta)]
    D -- es nuevo --> F[Correo para ti]
    D -. la hoja falla .-> F
```

## Montaje

1. Importa [`blueprint.json`](blueprint.json) y crea un webhook en el primer módulo.
2. Crea una hoja con una pestaña **Errores** y pega la cabecera de [`hoja-errores.tsv`](hoja-errores.tsv).
3. Conecta Google Sheets. En **Avisarte por correo**, elige a quién avisar: este módulo escribe a miembros de tu equipo de Make y no necesita conexión.
4. Copia la dirección del webhook en los módulos **Avisar del fallo** de las otras tres plantillas. Si lo proteges con clave, elige **API key** en la autenticación de esos módulos y guárdala en una conexión.

## Conectar cualquier otra automatización

Añade un gestor de errores al módulo que quieras vigilar y, dentro, una petición HTTP `POST` con estos campos:

| Campo | Ejemplo |
|---|---|
| `escenario` | `Facturas recibidas` |
| `modulo` | `Archivar el PDF` |
| `mensaje` | El mensaje de error del módulo que falla |
| `gravedad` | `alta` o `media` |
| `ejecucion` | La variable `executionId` de Make |

## Decisiones

- **Un correo por fallo y hora.** Si algo se rompe 200 veces, recibes un correo y quedan 200 filas en el registro.
- **Si la hoja también falla, el correo sale igual**, porque no usa la conexión de Google.
- **El mensaje se corta a 500 caracteres.** Aun así, un error puede incluir datos personales: limita quién ve la hoja y vacíala de vez en cuando.

Si falla esta misma plantilla, solo te enterarás por los avisos propios de Make. Déjalos activados.
