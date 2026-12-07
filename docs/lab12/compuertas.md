# Compuertas frente a código sin revisar (E5)

## El borrador de un prompt vago

En una sesión nueva del asistente, **sin AGENTS.md ni spec**, se pidió en una línea:

> haz una función generar_boletin(mediciones, dia) que genere el boletín diario de calidad del aire de arequipa en
> markdown con los promedios de cada sensor y si pasan el ECA, y que también lo guarde en un archivo y lo comprima.
> las mediciones tienen sensor, medido_en, pm10, pm25

El resultado quedó tal cual en [`borrador_ia/boletin_v0.py`](../../borrador_ia/boletin_v0.py). En
[`boletin_v1.py`](../../borrador_ia/boletin_v1.py) el equipo solo lo adaptó a la clase `Medicion` del proyecto (el
borrador usaba diccionarios). Se corrieron las **mismas 20 pruebas** y las mismas compuertas sobre las tres versiones:

```
python calidad/verificar.py borrador_ia.boletin_v0 --pruebas tests/test_hu12_boletin.py
python calidad/verificar.py borrador_ia.boletin_v1 --pruebas tests/test_hu12_boletin.py
python calidad/verificar.py airemisti.reportes.boletin --pruebas tests/test_hu12_boletin.py
```

![Compuertas de la HU-12](compuertas/compuertas-hu12.png)

| Versión | Compuertas | Pruebas | Cobertura | Dependencias |
|---|---|---|---|---|
| v0 (prompt vago) | 4/8 | 0 de 20 | 36 % | `gzip`, `pathlib`, `shutil` no aprobadas |
| v1 (solo adaptado a `Medicion`) | 5/8 | 0 de 20 | 98 % | igual |
| Final (spec + TDD + revisión) | **8/8** | **20 de 20** | 100 % | 6 aprobadas |

## Defectos del borrador y quién los detecta

| Defecto | Por qué importa | Lo detecta |
|---|---|---|
| Lee `m["medido_en"]`: ignora el modelo `Medicion` del dominio | Ni siquiera corre con los datos del proyecto | Pruebas (v0) |
| Escribe y comprime archivos en una carpeta que recibe por parámetro | Efecto lateral fuera de alcance; al correr las pruebas creó `boletines/` dentro del repositorio | Dependencias aprobadas (`gzip`, `shutil`, `pathlib`) |
| No descarta lecturas fuera de rango físico | Una sola lectura de 1500 subió el promedio de AQP-04 de 60 a 117.6: **falsa excedencia publicada** | Pruebas; [demo-borrador.txt](compuertas/demo-borrador.txt) |
| Publica el código de sensor tal cual | `<script>alert(1)</script>` llega al Markdown de la web (inyección) | Pruebas de seguridad. **Bandit no lo ve** |
| Sin regla de 18 horas | AQP-05, con 12 horas, sale "Excede" como si el promedio de 24 h fuera válido | Pruebas |
| No quita duplicados (RF-02) | Un reenvío cuenta varias veces en el promedio | Pruebas |
| ECA escrito a mano (`ECA_PM10 = 100.0`) y `float` en lugar de `Decimal` | Regla duplicada: si cambia la norma, el boletín no se entera | **Ninguna compuerta**: solo el plan y la revisión humana |
| f-string sin variables | Estilo | Ruff (F541) |

**Lectura:** la complejidad del borrador es menor que la de la versión final (A frente a B) y Bandit no encuentra
nada: un código corto y "limpio" puede estar mal. Ninguna compuerta sola detecta todo; las pruebas escritas desde la
spec son las que cargan el peso, y la regla duplicada solo la ve una persona que conoce el proyecto.

## Compuerta nueva: arquitectura con import-linter

`verificar.py` tiene una octava compuerta, **Arquitectura (import-linter)**, que corre los contratos del Lab 08 más
uno nuevo en `.importlinter`:

```ini
[importlinter:contract:ff05-reportes]
name = FF-05 Los reportes no tocan la ingesta, los adaptadores ni procesos del sistema (Lab 12, HU-12)
type = forbidden
source_modules = airemisti.reportes
forbidden_modules = airemisti.ingesta, airemisti.alertas.adaptadores, paho, requests, subprocess
```

Prueba: al agregar `import subprocess` a `boletin.py`, fallan dos compuertas a la vez: "Dependencias aprobadas" y
"Arquitectura (import-linter) · contrato roto: FF-05…". Sobre el borrador la compuerta pasa, porque `borrador_ia/` no
está dentro de `airemisti`: otra muestra de que cada compuerta mira solo su parte.
