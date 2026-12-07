# Lista de verificación para revisar código asistido por IA

- [ ] El cambio implementa SOLO la tarea pedida y coincide con spec.md (criterios de aceptación).
- [ ] Las pruebas se escribieron antes y fallaban; ninguna prueba existente fue modificada.
- [ ] Reutiliza funciones del proyecto (`sin_duplicados`, `resumen_diario`, `PM_MAXIMO_FISICO`, `ECA`) en lugar de
      duplicar reglas de negocio.
- [ ] Ninguna dependencia nueva fuera de la lista aprobada (¿existe realmente el paquete?).
- [ ] Sin `subprocess`, `shell=True`, `eval`, `exec`, rutas o SQL armados con datos externos, ni secretos.
- [ ] Los textos que vienen de datos (nombres de distritos, ubicaciones) se escapan antes de publicarse.
- [ ] El equipo entiende y puede explicar cada línea (si no, no se fusiona).
- [ ] Compuertas de calidad en verde en la integración continua.
- [ ] La asistencia de IA de cada tarea está registrada en `docs/lab12/sesion-ia.md` (ADR-012).
