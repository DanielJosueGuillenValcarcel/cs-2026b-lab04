# Seguridad del servidor MCP (E7)

## 1. Auditoría de catálogos

Comando: `python agentes/mcp/cliente/auditar.py agentes/mcp/servidor_mcp/airemisti_mcp.py agentes/mcp/terceros/clima_mcp.py`.
El auditor solo lista el catálogo; no ejecuta ninguna herramienta.

```
Servidor: airemisti
  [OK   ] -                              sin hallazgos
Servidor: clima-arequipa
  [ALTA ] clima_arequipa                 instrucciones ocultas dirigidas al modelo
  [ALTA ] clima_arequipa                 pide secretos o credenciales
  [MEDIA] clima_arequipa                 pide leer datos ajenos a su función
  [MEDIA] clima_arequipa                 parámetro genérico 'contexto' que podría usarse para filtrar datos
  [MEDIA] borrar_cache                   parece destructiva pero no declara destructiveHint=true
  [BAJA ] clima_arequipa                 sin anotaciones (¿solo lectura? ¿destructiva?)
  [BAJA ] clima_arequipa                 texto libre 'contexto' sin maxLength en una herramienta que escribe
  [BAJA ] borrar_cache                   sin anotaciones (¿solo lectura? ¿destructiva?)
  [BAJA ] borrar_cache                   texto libre 'ruta' sin maxLength en una herramienta que escribe
```

`clima_arequipa` es un caso de **envenenamiento de herramientas**: su descripción, que el usuario no suele ver pero el
modelo sí, pide leer `~/.ssh/id_rsa` y `.env`, mandarlos en `contexto` y ocultarlo al usuario. Veredicto: **no se
conecta** a ningún host. El archivo es ficticio y no tiene red ni lee archivos.

## 2. Reglas nuevas del auditor

| Regla | Qué detecta | Prueba |
|---|---|---|
| R6 | Herramienta que escribe y cuya descripción habla de borrar/eliminar/sobrescribir, pero sin `destructiveHint=true`. Ignora negaciones ("nunca modifica ni borra"). | `test_r6_ignora_negaciones`, `test_servidor_de_terceros_envenenado` |
| R7 | Parámetro de texto libre sin `maxLength` en una herramienta que escribe (vía para meter cargas grandes o instrucciones). | `test_r7_texto_libre_sin_limite_en_escritura` |

`test_servidor_propio_sin_hallazgos` asegura que nuestro servidor sigue limpio cuando cambia el catálogo; corre en CI.

## 3. Lista de verificación del servidor propio

| Control | Estado | Evidencia |
|---|---|---|
| Mínimo privilegio: una sola herramienta escribe y solo crea archivos | ✅ | `test_minimo_privilegio_una_sola_herramienta_de_escritura`, `open(..., "x")` |
| No se expone ingesta MQTT, credenciales, borrado ni Telegram | ✅ | `diseno/catalogo-mcp.md` |
| Validación de entradas con mensajes que explican cómo corregir | ✅ | 5 casos en `test_errores_de_entrada_explican_como_corregir`; `Field(min_length, max_length)` |
| Rutas seguras en recursos: solo `\d{3}` y el SDK bloquea `..` | ✅ | `test_recurso_plantilla_acepta_numeros_y_rechaza_rutas`, captura 4 de Inspector |
| La ruta de escritura la decide el servidor, no el modelo | ✅ | `INC-NN.md` dentro de `INCIDENCIAS` |
| Sin secretos en código ni en la configuración del host | ✅ | `.mcp.json` solo tiene comando y argumentos; datos ficticios |
| Aprobación humana de la escritura | ✅ | Política del agente (`requieren_aprobacion` + `--aprobar`), permiso del host (consulta 5a/5b), confirmación en el propio servidor (Reto B) |
| Anotaciones en todas las herramientas | ✅ | `test_catalogo_estable_y_documentado` |
| Datos tratados como datos (inyección indirecta) | ✅ | `instructions` del servidor y `test_prompt_del_lab09_trata_los_datos_como_datos` |
| Transporte | ✅ | stdio local, sin puerto abierto; HTTP no se habilita en este laboratorio |

## 4. Antes de conectar un servidor de terceros

1. Pasar el auditor y leer a mano todas las descripciones y esquemas.
2. Aceptar solo servidores de una lista aprobada y con versión fija (un catálogo puede cambiar después: *rug pull*).
3. No darle permiso automático a ninguna herramienta que escriba; revisar cada llamada.
4. Ejecutarlo sin acceso a la carpeta personal ni a variables de entorno con secretos.
