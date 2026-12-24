# Facturas recibidas

Las facturas que llegan por correo acaban leídas, comprobadas, archivadas y apuntadas, a la espera de que alguien las apruebe.

```mermaid
flowchart LR
    A[Correo con la<br>etiqueta facturas] --> B[Adjuntos PDF]
    B --> C[Claude lee<br>la factura]
    C --> D[(¿Ya está en<br>la hoja?)]
    D --> E[Archivar el PDF<br>en Drive]
    E --> F{Comprobar}
    F --> G[Pendiente de aprobar]
    F --> H[POSIBLE DUPLICADA]
    F --> I[REVISAR]
    G & H & I --> J[(Hoja Facturas)]
```

## Montaje

1. En Gmail, crea la etiqueta **facturas** y un filtro que la ponga a los correos de tus proveedores.
2. Importa [`blueprint.json`](blueprint.json). En el primer módulo, elige procesar solo los correos nuevos.
3. Crea una hoja con una pestaña **Facturas** y pega la cabecera de [`hoja-facturas.tsv`](hoja-facturas.tsv). Pon las columnas NIF y Número en formato de texto.
4. Conecta Gmail, Google Sheets, Google Drive y Anthropic. La clave de Anthropic se guarda en la conexión de Make, nunca en un campo del módulo.
5. Elige el modelo de Claude en la lista y sustituye los marcadores.

## Prueba

Abre [`factura-ejemplo.html`](factura-ejemplo.html), imprímela como PDF, envíatela y ponle la etiqueta. Debe aparecer como «Pendiente de aprobar» con un total de 121 €. Si la envías otra vez, debe salir «POSIBLE DUPLICADA». [`ejemplos.json`](ejemplos.json) recoge ocho casos con el estado esperado.

## Qué comprueba

| Estado | Cuándo |
|---|---|
| `Pendiente de aprobar` | Están los datos clave y base + impuestos − retención = total |
| `POSIBLE DUPLICADA` | Ya hay una fila con el mismo NIF y número |
| `REVISAR: no cuadra` | Los importes difieren en más de 2 céntimos |
| `REVISAR: faltan datos` | Falta el NIF, el número, la fecha o el total |

## Límites

- La IA puede leer mal un dato y que aun así cuadre. Compara la fila con el PDF antes de aprobar, sobre todo si cambia el IBAN del proveedor, que la plantilla no lee ni valida.
- Un PDF que no sea una factura también se apunta, normalmente como «REVISAR».
- No contabiliza ni paga.
