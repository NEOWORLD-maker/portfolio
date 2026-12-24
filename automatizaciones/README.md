# Automatizaciones con Make

> **English summary.** Four importable [Make](https://www.make.com) scenarios for everyday business work: instant lead response, incoming invoices, overdue payment reminders and error alerts. Each folder has the blueprint, a diagram, a setup guide and fictional sample data. No connections, keys, webhooks or real data are included. Guides are in Spanish.

Cuatro plantillas para importar en Make. Cada carpeta incluye el archivo `blueprint.json`, un esquema, la guía de montaje y datos de ejemplo ficticios.

| Plantilla | Qué resuelve | Dónde decide una persona |
|---|---|---|
| [Respuesta inmediata a contactos](respuesta-a-contactos/) | Apunta cada formulario, lo clasifica con IA, responde al cliente y avisa al comercial | En la respuesta de fondo: la automática solo confirma la recepción |
| [Facturas recibidas](facturas-recibidas/) | Lee el PDF del correo, comprueba los importes, detecta duplicadas y archiva | En la aprobación: nada se paga solo |
| [Cobro de facturas vencidas](cobro-de-facturas/) | Prepara recordatorios cada vez más firmes | En el envío: solo crea borradores |
| [Aviso de errores](aviso-de-errores/) | Registra los fallos de las demás y te avisa sin llenarte el correo | En la corrección del fallo |

```mermaid
flowchart LR
    C[Respuesta a contactos] -. si falla .-> E[Aviso de errores]
    F[Facturas recibidas] -. si falla .-> E
    P[Cobro de facturas] -. si falla .-> E
    E --> R[(Registro)]
    E --> T[Correo para ti]
```

## Cómo importar una plantilla

1. Descarga el `blueprint.json` de la carpeta.
2. En Make, crea un escenario nuevo. Abre el menú de los tres puntos, elige **Import blueprint** y selecciona el archivo ([ayuda de Make](https://help.make.com/blueprints)).
3. Abre cada módulo y elige tu conexión. Las plantillas no traen ninguna.
4. Sustituye los marcadores: `PON-AQUI-EL-ID-DE-TU-HOJA`, `PON-AQUI-EL-ID-DE-TU-CARPETA`, `TU EMPRESA`, los correos `@example.com` y la dirección `pon-aqui-tu-webhook-de-errores`.
5. Crea la hoja de cálculo y pega la cabecera del archivo `.tsv`. El identificador de una hoja es la parte de su dirección que va entre `/d/` y `/edit`.
6. Pulsa **Run once** con los datos de ejemplo. Activa el escenario cuando el resultado sea el esperado.

Empieza por [Aviso de errores](aviso-de-errores/): las otras tres le envían sus fallos.

## Seguridad y privacidad

- **Qué no hay aquí:** conexiones, claves, webhooks reales, identificadores de cuenta ni datos de personas. `python tests/automatizaciones.py` lo comprueba en cada plantilla.
- **Antes de compartir la tuya:** al exportar un escenario ya configurado, el archivo puede llevar identificadores de hojas, correos, direcciones de webhook y claves escritas a mano en un módulo HTTP. No subas ese archivo.
- **Protege los webhooks:** quien conoce la dirección puede enviar datos. En el módulo **Custom webhook**, añade una clave en **API Key authentication**. Quien llama la envía en la cabecera `x-make-apikey` ([ayuda de Make](https://apps.make.com/gateway)). No la pongas en el código de una web pública: envía el formulario desde tu servidor.
- **Datos personales:** los formularios y las facturas pasan por Make, Google y el proveedor de IA que elijas. Revisa tus contratos de tratamiento, informa en tu política de privacidad y borra lo que ya no necesites.

## Qué está comprobado

| Comprobación | Estado |
|---|---|
| Make acepta los módulos, campos y enlaces de los cuatro diseños | Sí, creados desactivados y sin errores de validación |
| Las fórmulas y los filtros dan el resultado esperado con los datos de ejemplo | Sí, con un intérprete propio en `tests/automatizaciones.py` |
| Importar el `blueprint.json` desde el menú de Make | Pendiente |
| Ejecución completa con cuentas reales de Google y de IA | Pendiente |

Los nombres de los menús y los modelos de IA cambian. Si Make no reconoce un valor, elígelo de nuevo en la lista del módulo.
