# Cobro de facturas vencidas

Cada mañana revisa las facturas pendientes y deja preparados los recordatorios. Tú los lees y decides si se envían.

```mermaid
flowchart LR
    A[Cada día<br>a las 9:00] --> B[(Hoja Cobros:<br>pendientes)]
    B --> C[Contar los días<br>de retraso]
    C --> D{¿Toca subir<br>de tono?}
    D -- no --> X[Nada hoy]
    D -- sí --> E[Borrador en Gmail]
    E --> F[(Anotar nivel<br>y fecha)]
    E --> G[Lo revisas<br>y lo envías tú]
```

| Nivel | Desde | Tono |
|---|---|---|
| 1 | 3 días de retraso | Recordatorio amable |
| 2 | 15 días | Pide una fecha de pago |
| 3 | 30 días | Pide el pago o una propuesta de plazos en 7 días |

## Montaje

1. Importa [`blueprint.json`](blueprint.json) y programa el escenario para cada día a las 9:00.
2. Crea una hoja con una pestaña **Cobros** y pega [`hoja-cobros.tsv`](hoja-cobros.tsv).
3. Pon la columna **Vencimiento** y la de **Último aviso** en formato de texto, con fechas como `2026-01-20`. La de **Importe**, en número.
4. Conecta Google Sheets y Gmail, y sustituye los marcadores.
5. Cuando cobres una factura, cambia su estado a `Cobrada`.

## Prueba

La hoja trae cinco facturas ficticias. [`esperado.json`](esperado.json) indica qué avisos salen entre el 31 de enero y el 31 de marzo de 2026 si nadie paga. La cobrada y la que no tiene correo no generan ninguno. En Make, los días se cuentan desde hoy: cambia los vencimientos para probar cada nivel.

## Decisiones

- **Nunca empieza por el tono duro.** Una factura con 60 días de retraso también recibe primero el aviso amable.
- **Pasan al menos 7 días entre avisos** de una misma factura.
- **Los textos son fijos, sin IA.** El importe y la fecha salen de la hoja y no hay nada que se pueda inventar.
- **El nivel cuenta borradores, no envíos.** Si descartas un borrador, corrige el nivel en la hoja.

Antes de reclamar intereses o ir a la vía judicial, consulta a un profesional. Para el resto del proceso, mira la skill [gestión de cobros](../../skills/finanzas/gestion-de-cobros/SKILL.md).
