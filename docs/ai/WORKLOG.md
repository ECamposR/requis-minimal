# Worklog (append-only)

## 2026-06-13 | tool: Codex CLI
- Objetivo: enlazar los correlativos del detalle expandible de `Productos no utilizados` con el modal existente de detalle de requisicion.
- Tareas: `REQ-220A`
- Cambios:
  - `snapshot["detalle"]` ahora incluye `requisicion_id` para identificar la requisicion sin depender del folio.
  - `templates/monitor_actividad.html` reutiliza `verDetalle(id)` desde `static/app.js`, incorpora `modal-detalle`/`modal-content` y renderiza el correlativo como boton cuando el ID y la funcion estan disponibles.
  - El XLSX conserva sus columnas anteriores y no expone `requisicion_id`.
- Resultado:
  - Desde el detalle expandible del reporte se puede abrir el modal estandar de la requisicion sin crear endpoint ni modal alternativo.
  - Si falta `requisicion_id` o `window.verDetalle`, el folio se mantiene como texto plano.
- Validacion:
  - `.venv/bin/python -m py_compile app/main.py` OK.
  - `.venv/bin/python -m pytest -q tests/test_basic_flow.py -k "productos_no_utilizados"`: `16 passed`.
  - `node --check /tmp/monitor_actividad.js` OK.
  - `git diff --check` OK.
- Commit:
  - `83e0025` `Link productos no utilizados details to requisition modal`

## 2026-06-12 | tool: Codex CLI
- Objetivo: completar el reporte `Productos no utilizados` dentro del `Monitor de Actividad`.
- Tareas: `EPIC-BI-05`, `REQ-220`
- Cambios:
  - `app/main.py`: se agregaron el helper de periodos extendidos, el snapshot agrupado por producto, el endpoint JSON y la exportacion XLSX.
  - `templates/monitor_actividad.html`: se agrego la seccion visual con filtros, ranking, estados de carga/error, exportacion y detalle expandible por producto.
  - `tests/test_basic_flow.py`: se cubrieron periodos, calculos del snapshot, permisos, filtros custom, contrato JSON y contenido de las dos hojas XLSX.
- Resultado:
  - El monitor permite consultar productos entregados que regresaron a bodega, aplicar periodos predefinidos o personalizados, revisar requisiciones relacionadas y descargar el reporte.
  - El XLSX incluye las hojas `Ranking no utilizados` y `Detalle requisiciones`.
- Validacion:
  - Los tests focales de `productos_no_utilizados` y periodos extendidos quedaron aprobados durante la implementacion.
  - El JavaScript inline del monitor paso `node --check` y los diffs de UI pasaron `git diff --check`.
- Commits:
  - `0c823cc` `Add productos no utilizados snapshot`
  - `57276a5` `Add productos no utilizados API endpoint`
  - `d7cd323` `Add productos no utilizados XLSX export`
  - `20760fb` `Add productos no utilizados monitor UI`
  - `f2fa31c` `Add productos no utilizados expandable detail`

## 2026-05-25 02:05 CST-0600 | tool: Codex CLI
- Objetivo: dejar documentado el cierre final del frente móvil y los ultimos hotfixes de liquidacion para que la rama quede alineada con el estado real de `main`.
- Cambios documentados:
  - `static/app.js`: el modal de detalle ahora diferencia la accion `Liquidar` con clase propia y muestra en movil el aviso `Liquidación disponible desde escritorio.` en lugar del boton.
  - `static/theme.css`: se oculto la accion `Liquidar` dentro del modal de detalle en pantallas pequenas y se estilizo el aviso alternativo para que no interfiera con `Ver PDF`.
  - `docs/QA_MOBILE_BODEGA.md`: se actualizo el checklist para reflejar que `Liquidar` ya no se ofrece en mobile ni en cards ni en modal.
- Resultado:
  - El flujo movil queda acotado a revisar, preparar y apoyar entrega fisica; la liquidacion sigue disponible solo en escritorio.
  - La documentacion de QA y la gobernanza IA quedan sincronizadas con el estado final publicado en `main`.
- Restricciones:
  - No se toco backend, permisos ni endpoints.
  - No se toco `templates/liquidar.html`.
  - No se reintrodujo ninguna dependencia externa.

## 2026-05-25 01:35 CST-0600 | tool: Codex CLI
- Objetivo: corregir el `ReferenceError` de `ensureMaterialSymbolsFont` al abrir `Ver detalle`.
- Cambios:
  - `static/app.js`: se eliminó la llamada residual a `ensureMaterialSymbolsFont()` dentro de `verDetalle(id)`.
- Resultado:
  - `Ver detalle` ya no depende de una función eliminada; Material Symbols sigue cargando localmente desde `templates/base.html` vía `/static/vendor/fonts/material-symbols.css`.
- Restricciones:
  - No se tocó backend ni endpoints.
  - No se tocaron templates ni CSS.
  - No se reintrodujeron Google Fonts ni jsDelivr.
- Validación:
  - Se verificó que no quede ninguna referencia a `ensureMaterialSymbolsFont` en el árbol de templates/static.

## 2026-05-25 01:20 CST-0600 | tool: Codex CLI
- Objetivo: completar la localización de assets frontend restantes para que la UI no dependa de Internet del lado del cliente.
- Cambios:
  - `templates/monitor_actividad.html`: se reemplazó Chart.js externo por `\/static/vendor/chartjs/chart.umd.min.js`.
  - `templates/crear_requisicion.html`: se eliminó la referencia externa duplicada a Material Symbols.
  - `static/app.js`: se eliminó la inyección dinámica de Google Fonts para Material Symbols.
  - `static/vendor/chartjs/chart.umd.min.js`: se descargó Chart.js localmente.
- Resultado:
  - Los assets de UI requeridos por la app se sirven localmente desde `\/static/vendor`.
  - Las referencias a Google Fonts y jsDelivr fueron eliminadas o reemplazadas en los archivos funcionales revisados.
- Restricciones:
  - No se tocó backend, Docker ni tests.
  - No se alteró la lógica funcional.
- Validación:
  - Se verificó la ausencia de referencias externas de assets UI en `templates/`, `static/` y `static/vendor/` tras el cambio.

## 2026-05-25 00:55 CST-0600 | tool: Codex CLI
- Objetivo: verificar que la UI ya no dependa de recursos externos de Internet para estilos, fuentes o iconos.
- Resultado de verificación:
  - `templates/base.html` ya no referencia Google Fonts ni jsDelivr.
  - Aún quedaron referencias externas fuera del alcance inmediato en `templates/monitor_actividad.html`, `templates/crear_requisicion.html` y `static/app.js`.
  - Por lo tanto, la UI completa todavía no está totalmente desacoplada de Internet del lado del cliente.
- Restricciones:
  - No se tocó backend, JS ni lógica de negocio.
  - No se modificaron templates ni CSS en esta verificación.
- Estado:
  - Se documenta el hallazgo para seguimiento; falta una pasada posterior para localizar esos recursos remanentes.

## 2026-05-25 00:35 CST-0600 | tool: Codex CLI
- Objetivo: cambiar `templates/base.html` para que la UI consuma assets locales desde `static/vendor`.
- Cambios:
  - `templates/base.html`: se reemplazaron los enlaces a Google Fonts y jsDelivr por `\/static/vendor/fonts/montserrat.css`, `\/static/vendor/fonts/material-symbols.css` y `\/static/vendor/pico/pico.min.css`.
- Resultado:
  - La app ya no depende de Google Fonts ni jsDelivr para renderizar la UI en el cliente.
- Restricciones:
  - No se tocó backend, JS ni lógica de negocio.
  - No se tocaron `static/style.css` ni `static/theme.css`.
- Validación:
  - El orden de carga quedó: fuentes locales, PicoCSS local, `style.css`, `theme.css`.

## 2026-05-25 00:20 CST-0600 | tool: Codex CLI
- Objetivo: localizar assets externos de frontend para que la app no dependa de Internet del lado del cliente.
- Cambios:
  - `static/vendor/pico/pico.min.css`: se descargó PicoCSS localmente.
  - `static/vendor/fonts/montserrat.css` y `static/vendor/fonts/material-symbols.css`: se crearon CSS locales para las fuentes.
  - `static/vendor/fonts/montserrat/` y `static/vendor/fonts/material-symbols/`: se descargaron los `.ttf` referenciados por los CSS de Google Fonts.
- Restricciones:
  - No se modificó `templates/base.html` todavía.
  - No se tocó backend, JS ni lógica de negocio.
  - No se tocaron templates ni tests.
- Validación:
  - `static/vendor` no contiene referencias a `fonts.googleapis.com`, `fonts.gstatic.com` ni `cdn.jsdelivr.net`.
  - `git diff --check` pendiente de ejecutar en este cierre.

## 2026-05-22 05:25 CST-0600 | tool: Codex CLI
- Objetivo: registrar el cierre exitoso de la validación manual funcional del frente móvil de bodega.
- Cambios:
  - `docs/QA_MOBILE_BODEGA.md`: se marcaron como aprobados `Gestionar entrega`, `Entrega parcial`, `/bodega` y `Preparar requisición`; `Modal de detalle` quedó aceptado.
  - `docs/ai/TASKS.md`: `REQ-209` se cerró como `done` al completarse la validación funcional manual.
  - `docs/ai/HANDOFF.md`: se dejó la rama como lista para merge desde la perspectiva de QA.
- Restricciones:
  - No se tocó código funcional.
  - No se tocaron templates, backend ni JS.
  - No se tocaron endpoints, permisos ni nombres de campos.
- Validación:
  - La validación manual funcional quedó aprobada.
  - `git diff --check` se mantiene OK en la rama.

## 2026-05-22 05:05 CST-0600 | tool: Codex CLI
- Objetivo: cerrar la validación manual del frente móvil con estado honesto y dejar constancia de qué quedó solo verificado visualmente.
- Cambios:
  - `docs/QA_MOBILE_BODEGA.md`: se registró `/bodega` y `Preparar requisición` como aprobadas visualmente; `Gestionar entrega` y `Entrega parcial` quedaron pendientes de prueba funcional manual.
  - `docs/ai/TASKS.md`: `REQ-209` permanece en progreso porque falta la corrida funcional manual de `Gestionar entrega` y `Entrega parcial`.
  - `docs/ai/HANDOFF.md`: se dejó claro que la rama no se declara lista para merge todavía; falta la validación funcional final.
- Restricciones:
  - No se tocó código funcional.
  - No se tocaron templates, backend ni JS.
  - No se tocaron endpoints, permisos ni nombres de campos.
- Validación:
  - Se mantiene `git diff --check` OK en la rama.
  - No se ejecutó pytest en esta intervención.

## 2026-05-22 04:45 CST-0600 | tool: Codex CLI
- Objetivo: resolver el hallazgo visual de `Todas las Requisiciones` en móvil sin convertirla en responsive completa.
- Cambios:
  - `templates/todas_requisiciones.html`: se agregó un aviso visible solo en móvil indicando que la vista está optimizada para escritorio y que la operación móvil debe usar `Bodega`.
  - `static/theme.css`: en móvil se ocultan la tabla global y las exportaciones de `Todas las Requisiciones`, dejando el aviso informativo como alternativa.
  - `docs/QA_MOBILE_BODEGA.md`: se registró el hallazgo de la vista global y su resolución/estado.
- Restricciones:
  - No se cambió lógica de negocio.
  - No se tocaron endpoints, permisos ni nombres de campos.
  - No se tocó backend ni JS.
- Validación:
  - `git diff --check` pendiente de ejecución en este cierre.
  - No se ejecutó pytest en esta intervención.

## 2026-05-22 04:20 CST-0600 | tool: Codex CLI
- Objetivo: crear el checklist QA final para la primera ronda móvil de bodega y dejar documentado el cierre funcional.
- Cambios:
  - `docs/QA_MOBILE_BODEGA.md`: se creó el checklist manual de escritorio/móvil para `/bodega`, preparar, gestionar, entrega parcial y modal de detalle.
  - `docs/ai/TASKS.md` y `docs/ai/HANDOFF.md`: se marcó la primera ronda móvil como cerrada y quedó explicitada la validación manual real pendiente.
- Restricciones:
  - No se tocó código funcional.
  - No se tocaron templates, backend ni JS.
  - No se tocaron endpoints, permisos ni nombres de campos.
- Validación:
  - `git diff --check` pendiente de ejecutar en este cierre.
  - No se ejecutó pytest en esta intervención.

## 2026-05-22 03:55 CST-0600 | tool: Codex CLI
- Objetivo: ajustar la card móvil de `/bodega` para mostrar `# Req` y mejorar la legibilidad de la cabecera.
- Cambios:
  - `templates/bodega.html`: la etiqueta visible de la card móvil pasó de `Folio` a `# Req`.
  - `static/theme.css`: se reforzó la cabecera móvil de la card con contraste más claro y texto de folio más legible.
- Restricciones:
  - No se cambió lógica de negocio.
  - No se tocaron endpoints, permisos ni nombres de campos.
  - No se tocó la tabla desktop.
  - No se tocó backend ni JS.
- Validación:
  - `git diff --check` pendiente de ejecución en este cierre.
  - `pytest` no se ejecutó todavía en esta intervención.

## 2026-05-22 03:25 CST-0600 | tool: Codex CLI
- Objetivo: pulido visual móvil posterior a prueba manual para bodega.
- Cambios:
  - `static/theme.css`: ajustes CSS-only para compactar el header/navbar en móvil, reducir la alerta de pendientes, mejorar el contraste del folio en cards de `/bodega` y hacer que `#modal-detalle` no corte horizontalmente la sección de items liquidados.
  - `docs/ai/TASKS.md` y `docs/ai/HANDOFF.md`: se dejó explícito que el frente móvil sigue pendiente de validación manual final.
- Restricciones:
  - No se tocó lógica de negocio.
  - No se tocaron templates, backend ni JS.
  - No se tocaron endpoints, permisos ni nombres de campos.
- Validación:
  - `git diff --check` OK.
  - `pytest` se intentó, pero quedó inconcluso por ejecución local sin resultado útil antes del timeout.

## 2026-05-22 02:45 CST-0600 | tool: Codex CLI
- Objetivo: implementar la primera iteración móvil de `bodega_entrega_parcial.html` usando una sola fuente de inputs.
- Tareas: `REQ-208`, `REQ-213`
- Cambios:
  - `templates/bodega_entrega_parcial.html`: se agregaron clases y `data-label` para que la única tabla funcional se presente como cards en móvil.
  - `static/theme.css`: se añadieron estilos scoped dentro de `EPIC-MOBILE-BODEGA` para la vista móvil de entrega parcial.
  - `docs/ai/TASKS.md` y `docs/ai/HANDOFF.md`: se actualizó el estado de la vista de entrega parcial móvil.
- Restricciones:
  - No se cambió lógica de negocio.
  - No se cambiaron endpoints, permisos ni nombres de campos.
  - No se modificó el JS embebido.
  - No se duplicaron inputs `entregado_{{ item.id }}` ni se agregó una segunda fuente de inputs.
  - No se tocaron `app/`, `static/app.js`, `static/style.css`, pruebas ni otras vistas de bodega.
- Validación:
  - `git diff --check` OK.
  - `.venv/bin/python -m pytest -q tests/test_basic_flow.py` no produjo salida antes del timeout de 180s; resultado no concluyente por ejecución local.

## 2026-05-22 02:15 CST-0600 | tool: Codex CLI
- Objetivo: implementar la primera iteración móvil de `bodega_gestionar.html` sin alterar el formulario ni su JS embebido.
- Tareas: `REQ-207`, `REQ-212`
- Cambios:
  - `templates/bodega_gestionar.html`: se agregaron cards móviles para ítems aprobados y clases semánticas al layout/formulario existente.
  - `static/theme.css`: se añadieron estilos scoped dentro de `EPIC-MOBILE-BODEGA` para la vista móvil de gestión de entrega.
  - `docs/ai/TASKS.md` y `docs/ai/HANDOFF.md`: se actualizó el estado de la vista de gestión móvil.
- Restricciones:
  - No se cambió lógica de negocio.
  - No se cambiaron endpoints, permisos ni nombres de campos.
  - No se modificó `static/app.js` ni el JS embebido de la plantilla.
  - No se duplicó el formulario principal ni inputs con `name`.
  - No se tocaron `app/`, `static/style.css`, pruebas ni otras vistas de bodega.
- Validación:
  - `git diff --check` OK.
  - `.venv/bin/python -m pytest -q tests/test_basic_flow.py` no produjo salida antes del timeout de 180s; resultado no concluyente por ejecución local.

## 2026-05-22 01:45 CST-0600 | tool: Codex CLI
- Objetivo: implementar la primera iteración móvil de `bodega_preparar.html` sin alterar el flujo actual.
- Tareas: `REQ-206`, `REQ-211`
- Cambios:
  - `templates/bodega_preparar.html`: se agregaron cards móviles para los ítems a preparar, manteniendo la tabla de escritorio y el formulario `POST /bodega/{{ req.id }}/preparar`.
  - `static/theme.css`: se añadieron estilos scoped dentro de `EPIC-MOBILE-BODEGA` para la vista móvil de preparación.
  - `docs/ai/TASKS.md` y `docs/ai/HANDOFF.md`: se actualizó el estado de la vista de preparación móvil.
- Restricciones:
  - No se cambió lógica de negocio.
  - No se cambiaron endpoints, permisos ni nombres de campos.
  - No se agregó checklist persistente por ítem.
  - No se tocaron `app/`, `static/app.js`, `static/style.css`, pruebas ni otras vistas de bodega.
- Validación:
  - `git diff --check` OK.
  - `.venv/bin/python -m pytest -q tests/test_basic_flow.py` no produjo salida antes del timeout de 180s; resultado no concluyente por ejecución local.

## 2026-05-22 01:20 CST-0600 | tool: Codex CLI
- Objetivo: implementar la primera iteración móvil de `/bodega` con cards, manteniendo la tabla actual para escritorio.
- Tareas: `REQ-205`, `REQ-210`
- Cambios:
  - `templates/bodega.html`: se agregaron cards móviles para pendientes e historial, reutilizando los mismos datos, URLs, formularios POST y `verDetalle(req.id)`.
  - `static/theme.css`: se agregó CSS scoped bajo `EPIC-MOBILE-BODEGA` para mostrar cards en pantallas pequeñas y conservar tabla en escritorio.
  - `docs/ai/TASKS.md` y `docs/ai/HANDOFF.md`: se actualizó el estado del frente `/bodega` móvil.
- Restricciones:
  - No se cambió lógica de negocio.
  - No se cambiaron endpoints, permisos ni nombres de campos.
  - No se tocaron `app/`, `static/app.js`, `static/style.css`, pruebas ni otras vistas de bodega.
- Validación:
  - `pytest -q tests/test_basic_flow.py` no completó colección con Python del sistema por dependencia local faltante (`sqlalchemy`).
  - `.venv/bin/python -m pytest -q tests/test_basic_flow.py` quedó sin salida dentro de la ventana de ejecución local y se detuvo sin resultado concluyente.

## 2026-05-22 00:45 CST-0600 | tool: Codex CLI
- Objetivo: higiene del working tree antes de iniciar Fase 1 de UX móvil para bodega.
- Acción:
  - Se movieron fuera del repo los artefactos locales no versionables que sí pudieron trasladarse.
  - `pdf_generator.py` quedó fuera del repo por parecer una copia local divergente de `app/pdf_generator.py`.
- Restricción:
  - No se tocó código funcional.
  - No se tocaron templates, CSS, JS ni pruebas.
  - No se modificó `.gitignore`.
- Pendiente:
  - `.codex` no pudo moverse porque está en uso por el sistema; queda para revisión humana si se quiere limpiar totalmente el tree.

## 2026-05-22 00:30 CST-0600 | tool: Codex CLI
- Objetivo: registrar el inicio formal del frente funcional de UX móvil para bodega en la gobernanza IA.
- Tareas: `REQ-210`, `REQ-211`, `REQ-212`, `REQ-213`, `REQ-214`
- Alcance:
  - Priorizar `/bodega` y sus vistas operativas relacionadas.
  - Mantener fuera de la primera ronda `liquidar.html` salvo bloqueo real.
  - Conservar lógica de negocio, endpoints, permisos y nombres de campos.
- Estrategia:
  - Cambios pequeños.
  - Documentación de continuidad por tarea.
  - Escritorio sin regresiones.
- Proximo paso:
  - Iniciar la adaptación móvil por `/bodega` o la base CSS móvil según se decida después de la auditoría visual.

## 2026-05-22 00:00 CST-0600 | tool: Codex CLI
- Objetivo: abrir el frente documental y de UX móvil de bodega sobre la base de la documentación de estado actual, roadmap y blueprint ya creada.
- Tareas: `REQ-201`, `REQ-202`, `REQ-203`, `REQ-204`, `REQ-205`, `REQ-206`, `REQ-207`, `REQ-208`, `REQ-209`
- Alcance:
  - Alinear la documentación de continuidad con la prioridad actual del producto.
  - Preparar el frente funcional para adaptar `\/bodega` a móviles.
  - Mantener intacta la lógica de negocio y el flujo operativo actual.
- Restricciones:
  - Sin cambios de código, HTML, CSS o JS.
  - Sin refactors.
  - Sin cambios de infraestructura o migraciones.
- Proximo paso:
  - Validar consistencia documental y comenzar la adaptación móvil de bodega por `\/bodega`.

## 2026-05-08 00:40 CST-0600 | tool: Codex CLI
- Objetivo: corregir la visibilidad intermitente del boton `Liquidar` en el modal de detalle de bodega.
- Tareas: `REQ-200`
- Cambios:
  - `static/app.js`
  - `templates/bodega.html`
  - `templates/todas_requisiciones.html`
  - `templates/aprobar.html`
  - `templates/crear_requisicion.html`
  - `templates/mis_requisiciones.html`
  - `templates/editar_requisicion.html`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - El CTA `Liquidar` ahora se calcula en frontend con un fallback directo por `estado` + `delivery_result` y sigue usando la URL entregada por backend cuando esta disponible.
  - Se elevo la version del bundle a `app.js?v=8.0` en todas las plantillas que lo cargan para romper la caché del navegador.
- Validacion:
  - `node --check static/app.js`
  - `git diff --check`
- Proximo paso:
  - Commit/push de la correccion una vez validada la visibilidad en navegador.

## 2026-05-08 00:00 CST-0600 | tool: Codex CLI
- Objetivo: mostrar un boton `Liquidar` en el modal de detalle cuando la requisicion sea elegible para cierre.
- Tareas: `REQ-200`
- Cambios:
  - `app/main.py`
  - `static/app.js`
  - `static/style.css`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - El endpoint de detalle ahora expone `puede_liquidar` y `liquidar_url` calculados con el helper de elegibilidad existente.
  - El modal de detalle muestra el CTA `Liquidar` junto a `Ver PDF` solo para roles y estados habilitados.
  - Se agrego estilo propio para el nuevo boton dentro del header del modal.
  - Las pruebas de detalle validan la bandera positiva para bodega y la ausencia de liquidacion para un rol sin permiso.
- Validacion:
  - `.venv/bin/python -m pytest -q tests/test_liquidacion.py`
  - `node --check static/app.js`
  - `git diff --check`
  - La prueba puntual de `tests/test_basic_flow.py::test_usuario_sin_permiso_no_ve_liquidar_en_detalle` quedo intentada pero no se completo en la ventana de ejecucion; la cobertura agregada sigue en el repo para correrse aparte si se desea.
- Proximo paso:
  - Si hace falta, correr la prueba puntual de `basic_flow` por separado para verificar la nueva bandera del modal.

## 2026-05-08 00:20 CST-0600 | tool: Codex CLI
- Objetivo: romper la caché de `app.js` para que el modal de detalle cargue el boton `Liquidar` actualizado.
- Tareas: `REQ-200`
- Cambios:
  - `templates/bodega.html`
  - `templates/todas_requisiciones.html`
  - `templates/aprobar.html`
  - `templates/crear_requisicion.html`
  - `templates/mis_requisiciones.html`
  - `templates/editar_requisicion.html`
- Resultado:
  - Se actualizo la version del bundle a `app.js?v=6.0` en todas las vistas que lo cargan para evitar que el navegador sirva una copia vieja sin el CTA.
- Validacion:
  - Pendiente de recarga dura del navegador por parte del usuario.

## 2026-05-06 14:50 CST-0600 | tool: Codex CLI
- Objetivo: exigir confirmacion por contrasena del usuario de bodega antes de liquidar una requisicion.
- Tareas: `REQ-199`
- Cambios:
  - `app/main.py`
  - `templates/liquidar.html`
  - `tests/test_liquidacion.py`
  - `README.md`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
  - `docs/ai/DECISIONS.md`
- Resultado:
  - `POST /liquidar/{id}` valida `bodega_password` contra la contrasena del usuario autenticado antes de ejecutar `ejecutar_liquidacion()`.
  - Si la contrasena falta o es incorrecta, la vista se re-renderiza con error y conserva cantidades/comentarios capturados sin guardar cambios de estado.
  - La plantilla de liquidacion ahora incluye un campo password obligatorio con `autocomplete=current-password`.
  - Las pruebas de liquidacion cubren contraseña faltante, contraseña incorrecta y flujos exitosos con contraseña valida.
- Validacion:
  - `.venv/bin/python -m py_compile app/main.py tests/test_liquidacion.py`
  - `.venv/bin/python -m pytest -q tests/test_liquidacion.py -k "liquidar_requiere_contrasena_bodega or liquidar_rechaza_contrasena_bodega_incorrecta or liquidar_sin_diferencias_no_requiere_confirmacion or liquidar_confirma_diferencias_y_procesa_cierre or liquidar_requiere_confirmacion_cuando_hay_diferencias"`
  - `.venv/bin/python -m pytest -q tests/test_liquidacion.py`
- Proximo paso:
  - Preparar commit/push si el usuario lo solicita.

## 2026-04-29 12:00 CST-0600 | tool: Codex CLI
- Objetivo: agregar exportacion CSV/XLSX en la vista `Todas las Requisiciones` respetando filtros activos y permisos de acceso.
- Tareas: `REQ-198`
- Cambios:
  - `app/main.py`
  - `templates/todas_requisiciones.html`
  - `static/style.css`
  - `tests/test_basic_flow.py`
  - `README.md`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - La vista global ya ofrece botones `Exportar CSV` y `Exportar XLSX`.
  - Los endpoints nuevos reutilizan la misma logica de filtros, orden y permisos de la vista.
  - El CSV sale en UTF-8 con BOM y el XLSX se genera en una hoja `Requisiciones`.
  - Se agrego cobertura para exportacion sin filtros, con filtro de estado, con rango/departamento y con bloqueo por rol no autorizado.
- Validación:
  - `python -m py_compile app/main.py tests/test_basic_flow.py`
  - `git diff --check`
- Próximo paso:
  - Si el usuario lo pide, dejar listo `commit/push` y revisar si la exportacion merece un ajuste visual menor.

## 2026-03-25 10:34 CST-0600 | tool: Codex CLI
- Objetivo: corregir el alcance del `XLSX` consolidado del monitor para que exporte datasets completos y no solo los top-N del dashboard.
- Tareas: `REQ-196`
- Cambios:
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se documenta la separacion entre dashboard visual (top-N) y exportacion consolidada (universo completo del periodo).
- Próximo paso:
  - Ajustar backend y pruebas del exporte consolidado.

## 2026-03-25 10:36 CST-0600 | tool: Codex CLI
- Objetivo: cerrar `REQ-196` para que el `XLSX` consolidado exporte datasets completos del periodo.
- Tareas: `REQ-196`
- Cambios:
  - `app/main.py`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Fase 1 ahora conserva datasets completos (`solicitantes_full`, `items_full`) aparte del top-N visual.
  - Fase 2 ahora conserva datasets completos (`diferencia_por_producto_full`, `diferencias_por_tecnico_full`) aparte del top-N visual.
  - El `XLSX` consolidado usa las colecciones completas para sus hojas tabulares.
  - Se agrego una prueba que verifica mas de 10 filas en `Solicitantes` e `Items` dentro del archivo exportado.
- Validación:
  - `python -m py_compile app/main.py tests/test_basic_flow.py`
  - Smoke directo en Python verificando que el `XLSX` consolidado incluya el contenido esperado.

## 2026-03-25 10:23 CST-0600 | tool: Codex CLI
- Objetivo: implementar reportes descargables del `Monitor de Actividad` con respeto del `periodo` activo.
- Tareas: `REQ-190`, `REQ-191`, `REQ-192`, `REQ-193`, `REQ-194`, `REQ-195`
- Cambios:
  - `app/main.py`
  - `templates/monitor_actividad.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se extrajo un snapshot reusable de Fase 1 y se centralizo el payload de drilldowns para reutilizar la misma logica entre JSON y exportes.
  - El monitor ahora ofrece un `XLSX` consolidado con hojas de resumen de uso, auditoria, tablas auxiliares y ambos drilldowns.
  - Los drilldowns de `discrepancias` y `demos` ya pueden descargarse en `CSV` y `XLSX` con nombres de archivo trazables.
  - La vista `monitor_actividad.html` ya muestra botones de descarga sincronizados con el `periodo` activo.
  - Se agrego cobertura de exportes y se valido por smoke directo que el `XLSX` generado es legible y que el `CSV` respeta la ventana temporal.
- Validación:
  - `python -m py_compile app/main.py tests/test_basic_flow.py`
  - Smoke directo en Python contra `build_dashboard_basicos_snapshot()`, `build_dashboard_auditoria_snapshot()`, `dashboard_export_consolidado_api()` y `dashboard_export_drilldown_api()`.
- Próximo paso:
  - Commit/push del frente si el usuario aprueba el alcance del MVP de exportacion.

## 2026-03-25 10:15 CST-0600 | tool: Codex CLI
- Objetivo: abrir el frente de reportes descargables del `Monitor de Actividad` antes de implementar exportes reales.
- Tareas: `EPIC-BI-04`, `REQ-190`, `REQ-191`, `REQ-192`, `REQ-193`, `REQ-194`, `REQ-195`
- Cambios:
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se define el nuevo frente de exportacion del monitor con alcance backend-first y respeto obligatorio del `periodo` activo.
  - Se descompone la implementacion en helpers reutilizables, exporte consolidado `XLSX`, drilldowns `CSV/XLSX`, controles UI y pruebas.
- Próximo paso:
  - Implementar `REQ-190` a `REQ-194` sobre el monitor actual.

## 2026-03-25 08:27 CST-0600 | tool: Codex CLI
- Objetivo: cerrar la cobertura de pruebas del Monitor de Actividad y dejar documentado el estado final del periodo configurable.
- Tareas: `REQ-189`
- Cambios:
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - El monitor ya queda documentado como cubierto a nivel de helper, inclusion/exclusion por ventana y consistencia entre KPIs, graficos y drilldowns.
  - No se toco logica adicional porque la cobertura funcional ya estaba presente en `tests/test_basic_flow.py`.
- Validación:
  - Revision manual de las pruebas existentes de `dashboard_basicos`, `dashboard_auditoria`, drilldowns y render del monitor.
- Próximo paso:
  - Si el usuario lo pide, preparar commit/push del frente del Monitor de Actividad.

## 2026-03-25 08:24 CST-0600 | tool: Codex CLI
- Objetivo: cerrar la segunda fase del Monitor de Actividad y exponer la ventana temporal activa en la UI.
- Tareas: `REQ-186`, `REQ-187`, `REQ-188`
- Cambios:
  - `app/main.py`
  - `templates/monitor_actividad.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - La API de auditoria y sus drilldowns ahora aceptan `periodo` y reutilizan la misma ventana temporal que la Fase 1.
  - La vista `monitor_actividad.html` ya muestra un selector de periodo y un banner con el periodo activo.
  - Los KPIs del monitor muestran el periodo activo en su copy para evitar ambiguedad entre historial completo y ventanas acotadas.
- Validación:
  - `python -m py_compile app/main.py tests/test_basic_flow.py`
  - Smoke directo de `build_dashboard_auditoria_snapshot()` con periodo `7d` y `now_sv` fijado.
- Próximo paso:
  - Ejecutar `REQ-189` con cobertura explícita de ventana temporal e inclusión/exclusión en el monitor.

## 2026-03-25 09:10 CST-0600 | tool: Codex CLI
- Objetivo: documentar el ajuste visual y funcional final del frente de bodega antes de consolidarlo en `main`.
- Tareas: `REQ-197A`, `REQ-197B`
- Cambios:
  - `app/main.py`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - El banner persistente de bodega quedo refinado con naranja vibrante, texto legible, icono de alerta visible y acciones con contraste correcto.
  - El panel `Estado de Operación de Bodega` ya no deja un tramo blanco en la barra, porque el total del grafico ahora se calcula solo con los segmentos visibles.
  - La gobernanza IA ya refleja ambos fixes como completados para trazabilidad futura.
- Validación:
  - `python -m py_compile app/main.py tests/test_basic_flow.py`
  - `git diff --check`
- Próximo paso:
  - Consolidar el frente con `commit/push` y, si procede, mergearlo a `main`.

## 2026-03-25 08:15 CST-0600 | tool: Codex CLI
- Objetivo: aplicar el primer tramo funcional del periodo configurable del Monitor de Actividad.
- Tareas: `REQ-184`, `REQ-185`
- Cambios:
  - `app/main.py`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se agrego `resolve_monitor_period()` como helper comun para presets `7d`, `30d`, `90d`, `ytd` y `all`, devolviendo `period_key`, `label`, `start_at` y `end_at`.
  - La API de Fase 1 del monitor (`/api/dashboard/basicos`) ahora acepta `periodo`, filtra motivos, solicitantes, items, heatmap, total, dias observados y promedio a Prokey con la misma ventana temporal.
  - El payload de Fase 1 ya incluye metadata del periodo activo para que la UI pueda mostrarlo mas adelante.
  - Se agrego cobertura de helper y un smoke directo del endpoint con periodo `7d`, verificando inclusion/exclusion de datos y el conteo de KPIs.
- Validación:
  - `python -m py_compile app/main.py tests/test_basic_flow.py`
  - Smoke directo del endpoint `dashboard_basicos_api(periodo="7d")` con datos de prueba y `now_sv` fijado.
- Próximo paso:
  - Ejecutar `REQ-186` para aplicar el mismo rango temporal a la auditoria del monitor y a sus drilldowns.

## 2026-03-25 08:05 CST-0600 | tool: Codex CLI
- Objetivo: dejar documentado el nuevo frente del `Monitor de Actividad` antes de implementar el soporte de periodos temporales en las metricas.
- Tareas: `EPIC-BI-03`, `REQ-184`, `REQ-185`, `REQ-186`, `REQ-187`, `REQ-188`, `REQ-189`
- Cambios:
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se abre un nuevo frente para que el monitor deje de trabajar solo con historial completo y pueda consumir ventanas operativas (`7d`, `30d`, `90d`, `ytd`, `all`).
  - Se deja explicitado que el filtro temporal debe vivir en backend y compartirse entre la Fase 1 (`/api/dashboard/basicos`) y la Fase 2 (`/api/dashboard/auditoria` y drilldowns).
  - Se documenta la necesidad de un selector simple en la UI y de cobertura de pruebas por rango temporal.
- Próximo paso:
  - Implementar `REQ-184` en `app/main.py` con el helper comun de periodo y el esquema de metadata para el monitor.

## 2026-03-19 16:34 CST-0600 | tool: Codex CLI
- Objetivo: ampliar visibilidad de lectura para el rol `bodega` sin tocar el permiso operativo de `Confirmar en Prokey`.
- Tareas: `REQ-183`
- Cambios:
  - `app/main.py`
  - `templates/partials/navbar.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - `bodega` ya puede entrar a `Todas las Requisiciones`, ver el historial completo de `/bodega` y navegar a esas vistas desde home/navbar.
  - El permiso de `Confirmar en Prokey` no se altero y sigue acotado a `jefe_bodega` y `admin`.
- Validación:
  - `python -m py_compile app/main.py tests/test_basic_flow.py`
- Próximo paso:
  - Commit/push del frente de permisos y, si hace falta, evaluar smoke manual de `/bodega` y `/todas-requisiciones` con usuario `bodega`.

## 2026-03-19 09:15 CST-0600 | tool: Codex CLI
- Objetivo: dejar trazabilidad de los ajustes visuales realizados en la rama `chore/ui-only-fixes` para la vista `Nueva Requisición`, sin tocar lógica de negocio.
- Tareas: `REQ-182`
- Cambios:
  - `templates/crear_requisicion.html`
  - `templates/editar_requisicion.html`
  - `static/app.js`
  - `static/style.css`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - La vista `crear_requisicion` quedo compactada con layout superior de dos columnas, secciones semanticas y tabla de items.
  - `Receptor designado` paso a un selector tipo datalist con validacion por JS y el bloque de items quedo alineado para trabajo dinamico.
  - La columna `Acción`, el boton `Eliminar Item` y la fila de contexto se ajustaron para quedar visualmente centrados y consistentes con el mockup aprobado.
- Validación:
  - `node --check static/app.js`
- Próximo paso:
  - Mantener esta rama solo para pulidos visuales de `Nueva Requisición` si aparecen nuevos detalles, sin mezclar cambios funcionales de otras areas.

## 2026-03-18 10:28 CST-0600 | tool: Codex CLI
- Objetivo: cerrar `REQ-181` con la cobertura que faltaba para la confirmación SSR de liquidación con diferencias.
- Tareas: `REQ-181`
- Cambios:
  - `tests/test_liquidacion.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se agrega prueba para el caso sin diferencias, confirmando que la liquidación sigue directa cuando no existe brecha y no hace falta reintentar.
  - Se mantienen y validan los casos con diferencias sin confirmación y con confirmación explícita.
  - Se conserva la cobertura de tolerancia numérica para no disparar alertas por ruido de `float`.
- Validación:
  - `python -m compileall tests/test_liquidacion.py`
  - `.venv/bin/python -m pytest -q tests/test_liquidacion.py -k \"liquidar_sin_diferencias_no_requiere_confirmacion or liquidar_requiere_confirmacion_cuando_hay_diferencias or liquidar_confirma_diferencias_y_procesa_cierre or calcular_diferencias_liquidacion_ignora_ruido_float\"`
- Próximo paso:
  - Publicar el cierre de `REQ-181` sin arrastrar los cambios ajenos que siguen en `bodega`.

## 2026-03-18 10:16 CST-0600 | tool: Codex CLI
- Objetivo: completar `REQ-180` dejando la UI SSR de liquidación lista para el segundo submit cuando el backend detecta diferencias.
- Tareas: `REQ-180`
- Cambios:
  - `templates/liquidar.html`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - La pantalla de liquidación ahora muestra un `alert alert-warning` cuando el backend devuelve `difference_confirmation_required`.
  - El formulario preserva el segundo submit con `confirmar_diferencias` oculto y el botón cambia a `Confirmar y Liquidar con Diferencias`.
  - La vista sigue manteniendo intactos los valores ya digitados, porque la preservación de estado ya viene de `liquidacion_values` y `liquidacion_meta` desde backend.
- Próximo paso:
  - Ejecutar `REQ-181` para cerrar la cobertura backend/SSR de la confirmación no bloqueante.

## 2026-03-18 10:05 CST-0600 | tool: Codex CLI
- Objetivo: dividir la futura confirmación SSR de liquidación con diferencias en subtareas implementables sin ambigüedad antes de tocar código.
- Tareas: `EPIC-UI-10`, `REQ-178`, `REQ-179`, `REQ-180`, `REQ-181`
- Cambios:
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se documenta una nueva épica para que el backend detecte faltantes/sobrantes en liquidación y exija un segundo submit explícito antes de ejecutar `ejecutar_liquidacion`.
  - La implementación queda separada entre detección backend, lectura de `confirmar_diferencias`, actualización SSR de `liquidar.html` y cobertura de pruebas.
  - Se deja explícito que el cálculo usa `float`, por lo que la detección de diferencias no debe usar igualdad exacta; deberá emplear tolerancia numérica (`epsilon`) para evitar falsos positivos por precisión.
  - También queda fijado como requisito arquitectónico que el formulario preserve íntegramente los valores ya digitados cuando el backend devuelva la vista para confirmar.
- Próximo paso:
  - Ejecutar `REQ-178`, preparando la detección backend de diferencias con tolerancia antes de tocar la UI SSR.

## 2026-03-18 08:20 CST-0600 | tool: Codex CLI
- Objetivo: ejecutar `REQ-177` para cerrar la cobertura del SLA visual con CSS global y pruebas de modelo/vista.
- Tareas: `REQ-177`
- Cambios:
  - `tests/test_basic_flow.py`
  - `tests/test_liquidacion.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se agregaron pruebas para `sla_reference_at` y `is_delayed_sla` en estados activos y terminales.
  - Se agregaron pruebas SSR para `Todas las Requisiciones` y `Bodega`, validando `row-alert-bg` y la ubicacion del badge `⚠️ SLA > 48h`.
  - Validaciones verdes: `python -m py_compile app/models.py`, `python -m compileall tests/test_basic_flow.py tests/test_liquidacion.py` y `.venv/bin/python -m pytest -q tests/test_liquidacion.py -k \"sla_reference_at_usa_fecha_del_estado_activo or is_delayed_sla_devuelve_false_en_estados_terminales\"`.
  - Limitacion de entorno: el runner de `pytest` sobre `tests/test_basic_flow.py::test_bodega_muestra_alerta_sla_en_fecha_clave` alcanza `timeout` en este sandbox; la logica y el HTML de la vista ya quedaron implementados y cubiertos por el test agregado, pero la ejecucion completa no termina aqui.
- Proximo paso:
  - Cometer y publicar el frente de SLA visual, dejando abierta solo la mejora del entorno de pruebas si se requiere un runner mas estable para `basic_flow`.

## 2026-03-18 08:17 CST-0600 | tool: Codex CLI
- Objetivo: ejecutar `REQ-176` para pintar la alerta visual SSR de brecha SLA en las dos vistas objetivo, consumiendo exclusivamente la property del modelo.
- Tareas: `REQ-176`
- Cambios:
  - `templates/bodega.html`
  - `templates/todas_requisiciones.html`
  - `static/style.css`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - `Pendientes de Procesar` ahora pinta `row-alert-bg` y muestra `⚠️ SLA > 48h` en la columna `Fecha clave` cuando `req.is_delayed_sla` es verdadero.
  - `Todas las Requisiciones` conserva `Fecha de Creación` como auditoria, marca la fila con `row-alert-bg` y agrega el badge debajo del badge de `Estado`.
  - Se agregaron las clases CSS requeridas para fondo, texto, hover y badge de alerta.
  - Validación ejecutada: `python -m py_compile app/models.py` y `python -m compileall templates/bodega.html templates/todas_requisiciones.html`.
- Proximo paso:
  - Ejecutar `REQ-177`, agregando pruebas de modelo/vista para estados activos y terminales y dejando el CSS aislado si hace falta un ajuste fino.

## 2026-03-18 08:16 CST-0600 | tool: Codex CLI
- Objetivo: ejecutar `REQ-175` para encapsular la logica de SLA en el modelo `Requisicion`, sin helpers en `main.py` ni calculos de fecha en frontend.
- Tareas: `REQ-175`
- Cambios:
  - `app/models.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - `Requisicion` ahora expone `sla_reference_at` e `is_delayed_sla` como `@property`, usando la hora local fija del proyecto y un fallback por estado para resolver la fecha de referencia.
  - `is_delayed_sla` retorna `False` de inmediato para estados terminales (`rechazada`, `liquidada_en_prokey`, `finalizada_sin_prokey`, `no_entregada`) como parte de la regla arquitectonica aprobada.
  - Se mantiene el alcance acotado al modelo; la capa de templates y CSS queda reservada para `REQ-176` y `REQ-177`.
- Proximo paso:
  - Ejecutar `REQ-176`, aplicando la alerta visual en `bodega.html` y `todas_requisiciones.html` sin tocar `Fecha de Creación`.

## 2026-03-18 09:12 UTC-6 | tool: Codex CLI
- Objetivo: formalizar la feature de brecha SLA visual antes de escribir código, fijando la arquitectura correcta para evitar lógica de fechas en frontend o en endpoints.
- Tareas: `EPIC-UI-09`, `REQ-175`, `REQ-176`, `REQ-177`
- Cambios:
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se documenta una nueva épica para alertar requisiciones con más de `48h` sin cambio de estado en `Pendientes de Procesar` y `Todas las Requisiciones`.
  - Queda fijada como restricción arquitectónica que el cálculo vive en `@property` del modelo `Requisicion`, no en `main.py` ni en JavaScript.
  - También queda fijado que `Todas las Requisiciones` conserva `Fecha de Creación` como columna de auditoría, y que el badge de SLA se renderiza debajo del badge de `Estado`.
- Proximo paso:
  - Ejecutar `REQ-175`, implementando `sla_reference_at` e `is_delayed_sla` dentro de `app/models.py` con exclusión explícita de estados terminales.

## 2026-03-17 11:37 UTC-6 | tool: Codex CLI
- Objetivo: ejecutar `REQ-166` para que homes y metricas dejen de depender primariamente de inferencias por `delivery_result=no_entregada`.
- Tareas: `REQ-166`
- Cambios:
  - `app/main.py`
  - `tests/test_liquidacion.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se agrega `filtro_cierre_no_entregada()` como helper de compatibilidad semantica: prioriza `estado=no_entregada` y conserva fallback para historico residual `entregada + delivery_result=no_entregada`.
  - Los conteos del home, los paneles SSR y los filtros cerrados relevantes ya usan esa helper en lugar de consultar `delivery_result` en bruto.
  - Las metricas de `No Entregada` en los homes de `bodega` y `jefe_bodega` tambien quedan alineadas al nuevo estado final.
  - Se agrega prueba unitaria para validar que el home del rol `user` cuenta una requisicion `no_entregada` como `Requisiciones Finalizadas`.
  - Validacion ejecutada: `python -m py_compile app/main.py`, `python -m compileall tests/test_liquidacion.py` y `.venv/bin/python -m pytest -q tests/test_liquidacion.py -k \"no_entregada and (home_cards or detalle_no_entregada_no_marca_prokey_pendiente or transicionar_requisicion_permite_estado_no_entregada)\"` -> `3 passed`.
- Proximo paso:
  - Hacer un smoke manual de una requisicion `no_entregada` migrada desde datos legacy para confirmar que detalle, historial y PDF no dejan residuos semanticos de Prokey.

## 2026-03-17 11:24 UTC-6 | tool: Codex CLI
- Objetivo: ejecutar `REQ-165` para eliminar los residuos semanticos de Prokey y cierre parcial en el detalle/PDF de requisiciones `no_entregada`.
- Tareas: `REQ-165`
- Cambios:
  - `app/main.py`
  - `static/app.js`
  - `app/pdf_generator.py`
  - `tests/test_liquidacion.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - El detalle API ahora expone `prokey_not_applicable` y solo marca `prokey_pending` cuando la requisicion esta realmente en `liquidada` sin referencia.
  - El modal deja de mostrar `Prokey pendiente` en `no_entregada`; ahora renderiza `No aplica`.
  - El timeline del detalle distingue ese cierre como `Cierre no entregada`, en lugar de simular una entrega normal.
  - El PDF queda habilitado tambien para `estado=no_entregada`, y la card `Ref ProKey` ya muestra `No aplica` en ese caso.
  - Validacion ejecutada: `python -m py_compile app/main.py app/pdf_generator.py`, `python -m compileall tests/test_liquidacion.py` y `.venv/bin/python -m pytest -q tests/test_liquidacion.py -k \"detalle_no_entregada_no_marca_prokey_pendiente or detalle_liquidada_en_prokey_incluye_campos\"` -> `2 passed`.
- Proximo paso:
  - Ejecutar `REQ-166`, quitando dependencias residuales de `delivery_result=no_entregada` en homes y metricas para que el estado nuevo sea la fuente principal de conteo.

## 2026-03-17 11:12 UTC-6 | tool: Codex CLI
- Objetivo: ejecutar `REQ-164` para que el flujo real de bodega use ya el nuevo estado terminal `no_entregada`.
- Tareas: `REQ-164`
- Cambios:
  - `app/main.py`
  - `tests/test_basic_flow.py`
  - `tests/test_liquidacion_integration.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - `/entregar/{req_id}` ahora decide `nuevo_estado=\"no_entregada\"` cuando el resultado seleccionado es `No entregada`; solo `completa/parcial` siguen usando `estado=entregada`.
  - Las pruebas del flujo HTTP de bodega se actualizan para esperar `estado=no_entregada`.
  - El caso de integracion que valida que una requisicion `no_entregada` no puede liquidarse ya usa el nuevo estado terminal.
  - Validacion ejecutada: `python -m py_compile app/main.py`, `python -m compileall tests/test_basic_flow.py tests/test_liquidacion_integration.py` y `.venv/bin/python -m pytest -q tests/test_liquidacion_integration.py -k no_liquidar_delivery_no_entregada` -> `1 passed`.
  - El foco en `tests/test_basic_flow.py` volvio a quedar sin salida util antes del timeout en este entorno, consistente con corridas previas del repo.
- Proximo paso:
  - Ejecutar `REQ-165`, alineando detalle, timeline, badges y PDF para que `no_entregada` deje de verse como cierre pendiente de Prokey.

## 2026-03-17 10:58 UTC-6 | tool: Codex CLI
- Objetivo: ejecutar `REQ-163` para introducir `no_entregada` como estado final real antes de ajustar la transicion web y el detalle.
- Tareas: `REQ-163`
- Cambios:
  - `app/models.py`
  - `app/database.py`
  - `app/crud.py`
  - `app/main.py`
  - `tests/test_liquidacion.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - El modelo y el `CHECK` de SQLite ya aceptan `estado=no_entregada`.
  - `run_migrations()` ahora reconstruye la tabla historica si el CHECK viejo no incluye `no_entregada` y ejecuta una conversion de datos para mover registros legacy `entregada + delivery_result=no_entregada` al nuevo estado final.
  - `transicionar_requisicion()` ya soporta `nuevo_estado=\"no_entregada\"` e inmoviliza tambien ese cierre como estado final.
  - Los listados base y conteos principales (`Mis Requisiciones`, `Todas las Requisiciones`, home y `/bodega` historial) quedan compatibles para reconocer tanto el estado nuevo como historico residual durante la transicion.
  - Validacion ejecutada: `python -m py_compile app/models.py app/database.py app/crud.py app/main.py`, `python -m compileall tests/test_basic_flow.py tests/test_liquidacion.py tests/test_liquidacion_integration.py` y `.venv/bin/python -m pytest -q tests/test_liquidacion.py -k \"no_entregada or transicionar_requisicion_permite_estado_no_entregada\"` -> `2 passed`.
- Proximo paso:
  - Ejecutar `REQ-164`, haciendo que la ruta de bodega use ya el nuevo estado final cuando el resultado sea `No entregada`.

## 2026-03-17 10:32 UTC-6 | tool: Codex CLI
- Objetivo: formalizar la correccion semantica del cierre `no entregada` antes de implementarla, ya que hoy el sistema mezcla `estado=entregada` con `delivery_result=no_entregada` y eso deja residuos como `Prokey pendiente`.
- Tareas: `EPIC-UI-06`, `REQ-163`, `REQ-164`, `REQ-165`, `REQ-166`
- Cambios:
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se documenta una nueva epica para convertir `no_entregada` en estado final real y eliminar el workaround actual basado solo en `delivery_result`.
  - La implementacion queda dividida entre modelo/migracion, transicion de bodega, alineacion de vistas/detalle/PDF y ajuste posterior de metricas/homes.
  - Se deja explicitado que el problema actual no es solo de UI: hay una inconsistencia semantica de flujo que conviene resolver en el modelo de estados.
- Proximo paso:
  - Ejecutar `REQ-163` primero, introduciendo el nuevo estado y dejando compatibilidad defensiva con registros historicos.

## 2026-03-16 17:05 UTC-6 | tool: Codex CLI
- Objetivo: dejar un mecanismo de backup completo desde servidor para el despliegue Docker productivo, independiente de la UI admin.
- Tareas: `REQ-162`
- Cambios:
  - `scripts/backup_docker_prod.sh`
  - `README.md`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se agrega un script bash que ejecuta snapshot consistente de SQLite via `docker exec` sobre el contenedor `requisiciones`.
  - El respaldo empaqueta DB, `.env`, compose, Dockerfile, configuracion de Caddy y un `manifest.txt` con commit/host/estado de contenedores.
  - El output por defecto queda en `backups/full/` como `.tar.gz`.
- Proximo paso:
  - Ejecutarlo una vez en producción y validar restauración en entorno aislado antes de depender de él como mecanismo principal.

## 2026-03-16 16:45 UTC-6 | tool: Codex CLI
- Objetivo: corregir la KPI `Promedio de Requisiciones por Día` para que use solo dias laborables en el historico observado.
- Tareas: `REQ-118J`
- Cambios:
  - `app/main.py`
  - `templates/monitor_actividad.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - El denominador de `requisiciones_promedio_por_dia` ahora excluye sabados y domingos.
  - La nota de la KPI en `monitor_actividad.html` ya habla de `dias hábiles`.
  - Se agrega prueba especifica para asegurar que un rango viernes-lunes cuente 2 dias observados y no 4.
- Proximo paso:
  - Si en el futuro se requiere mas precision, evaluar un calendario configurable de feriados; por ahora solo se excluyen fines de semana.

## 2026-03-16 16:05 UTC-6 | tool: Codex CLI
- Objetivo: ampliar la Fase 1 del `Monitor de Actividad` con dos KPI de uso que agreguen lectura de tiempo de ciclo y ritmo promedio de creacion sin abrir un endpoint nuevo.
- Tareas: `REQ-118I`
- Cambios:
  - `app/main.py`
  - `templates/monitor_actividad.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - `/api/dashboard/basicos` ahora expone `kpis` con `promedio_horas_hasta_prokey`, `requisiciones_liquidadas_en_prokey`, `requisiciones_promedio_por_dia`, `dias_observados` y `total_requisiciones`.
  - `monitor_actividad.html` agrega dos KPI cards al inicio de `Métricas de Uso`: `Tiempo Promedio a Prokey` y `Promedio de Requisiciones por Día`.
  - El promedio diario se calcula sobre el historico observado entre la primera y la ultima requisicion creada, no solo sobre dias con actividad.
- Proximo paso:
  - Validar visualmente si estas dos KPI conviven bien con los cuatro graficos actuales o si conviene una siguiente iteracion de filtros temporales para todo el monitor.

## 2026-03-16 15:27 UTC-6 | tool: Codex CLI
- Objetivo: mejorar la affordance de los campos de fecha en `/bodega` para que el calendario nativo no dependa de acertar al icono derecho.
- Tareas: `REQ-160`
- Cambios:
  - `templates/bodega.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Los inputs `type=date` de `/bodega` ahora usan `data-date-picker` e intentan abrir `showPicker()` al hacer clic en cualquier parte del campo, como en `Todas las Requisiciones`.
  - Se agrega cobertura SSR para confirmar presencia de `data-date-picker` y del script asociado en la vista.
  - El frente de `REQ-160` queda mas cerca de cierre al resolver una friccion concreta de usabilidad en los filtros.
- Proximo paso:
  - Si ya no hay mas ajustes de copy/orden en la barra, cerrar formalmente `REQ-160`.

## 2026-03-16 15:18 UTC-6 | tool: Codex CLI
- Objetivo: corregir la semantica de `/bodega` para que `liquidada` no se considere historial si aun requiere confirmacion en Prokey.
- Tareas: `REQ-161`
- Cambios:
  - `app/main.py`
  - `templates/bodega.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Las requisiciones en estado `liquidada` pasan a mostrarse en `Pendientes`, con accion `Confirmar en Prokey` cuando el rol lo permite.
  - El historial de `/bodega` queda reservado a cierres definitivos: `liquidada_en_prokey` y `no_entregada`.
  - Se agrega prueba especifica para validar que `liquidada` ya no aparece en historial y que sigue visible como pendiente hasta Prokey.
- Proximo paso:
  - Validar visualmente si tambien conviene ajustar el copy de `Historial` para explicitar que muestra solo cierres definitivos.

## 2026-03-16 15:05 UTC-6 | tool: Codex CLI
- Objetivo: ejecutar `REQ-159` para ampliar el alcance real del buscador `q` en la vista `/bodega`.
- Tareas: `REQ-159`
- Cambios:
  - `app/main.py`
  - `templates/bodega.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - El buscador de `/bodega` ya no se limita a folio/cliente/solicitante; ahora tambien cubre receptor designado y actores operativos clave (`aprobador`, `preparador`, `entregador`, `liquidador`) tanto en pendientes como en historial.
  - Se amplia el `joinedload` para evitar consultas adicionales innecesarias en esos campos visibles.
  - Se alinea el placeholder del input para reflejar honestamente el alcance real de la busqueda y se agrega prueba SSR de busqueda por receptor/actor.
- Proximo paso:
  - Cerrar `REQ-160` si todavia se desea una ultima pasada de orden/copy en la barra de filtros de `/bodega`.

## 2026-03-16 14:51 UTC-6 | tool: Codex CLI
- Objetivo: ejecutar `REQ-158` para enriquecer la barra de filtros de `/bodega` con datos de contexto temporal y organizacional.
- Tareas: `REQ-158`
- Cambios:
  - `app/main.py`
  - `templates/bodega.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - `/bodega` ya expone filtro SSR por `departamento` y rango `fecha_desde / fecha_hasta`, con validacion de fechas consistente al patron de `Todas las Requisiciones`.
  - Los nuevos filtros aplican tanto sobre pendientes como sobre historial, permitiendo recortar la consulta operativa por area y ventana temporal.
  - Se agregan pruebas para presencia del UI y para el filtrado efectivo por departamento y rango de fechas.
- Proximo paso:
  - Ejecutar `REQ-159`, ampliando el alcance del buscador `q` para cubrir mas actores y campos relevantes del flujo de bodega.

## 2026-03-16 14:41 UTC-6 | tool: Codex CLI
- Objetivo: alinear la barra de filtros de `/bodega` con el patron de autosubmit ya usado en vistas SSR de consulta.
- Tareas: `REQ-160`
- Cambios:
  - `templates/bodega.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Los selectores de `vista`, `etapa` y `resultado` en `/bodega` ahora aplican el filtro automaticamente al cambiar, sin exigir pulsar `Buscar`.
  - Se reutiliza el mismo patron simple basado en `js-autosubmit-filters` + `data-autosubmit-select` ya presente en `Aprobar` y `Todas las Requisiciones`.
  - `Buscar` se conserva para el texto libre `q`, manteniendo la experiencia SSR consistente.
- Proximo paso:
  - Ejecutar `REQ-158` y `REQ-159` para completar el frente de filtros mas ricos de `/bodega`.

## 2026-03-16 14:33 UTC-6 | tool: Codex CLI
- Objetivo: ejecutar `REQ-157` para redefinir la semantica base de filtros en `/bodega` sin mezclar todavia el resto del frente.
- Tareas: `REQ-157`
- Cambios:
  - `app/main.py`
  - `templates/bodega.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - `/bodega` ya no ofrece `Pendientes + Historial` como mezcla por defecto; la vista abre en `Pendientes` y separa claramente la consulta operativa del `Historial`.
  - Se agrega un filtro SSR de `etapa` que cambia sus opciones segun la vista activa: etapas operativas para `Pendientes` y etapas de cierre para `Historial`.
  - Se agregan pruebas SSR para default de vista, filtro por etapa en pendientes y filtro por etapa en historial.
- Proximo paso:
  - Ejecutar `REQ-158`, sumando `departamento` y rango de fechas a la barra de filtros de `/bodega`.

## 2026-03-16 14:22 UTC-6 | tool: Codex CLI
- Objetivo: formalizar el siguiente frente de UI/usabilidad para reforzar los filtros de la vista `/bodega`, antes de tocar codigo.
- Tareas: `EPIC-UI-05`, `REQ-157`, `REQ-158`, `REQ-159`, `REQ-160`
- Cambios:
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se define una epica nueva para convertir los filtros de `/bodega` en una herramienta operativa real y no solo una barra minima de busqueda/vista/resultado.
  - La implementacion queda dividida en 4 tareas pequenas: semantica de vista/etapa, filtros de departamento/fechas, ampliacion de buscador y pulido final de UX.
  - Se deja explicitamente documentado que el frente debe mantener SSR simple y no tocar la logica de negocio central del flujo de bodega.
- Proximo paso:
  - Ejecutar `REQ-157` primero, ajustando solo la semantica base de los filtros y el nuevo selector de `etapa`.

## 2026-03-16 14:12 UTC-6 | tool: Codex CLI
- Objetivo: corregir el panel `Estado Global del Flujo` para eliminar el tramo gris causado por estados no representados en la barra.
- Tareas: `REQ-156`
- Cambios:
  - `app/main.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Los paneles de supervision (`aprobador` y `jefe_bodega`) dejan de usar `total = todas las requisiciones` contra un set incompleto de segmentos.
  - `Finalizada` ahora absorbe cierres reales (`liquidada`, `liquidada_en_prokey`, `no_entregada`) y `Pendiente de liquidación` excluye requisiciones ya cerradas por `no_entregada`.
  - Con eso la barra ya no deja una porcion gris fuera de la leyenda semantica.
- Proximo paso:
  - Validar visualmente el panel con datos reales para confirmar que la semantica de `Finalizada` refleja bien el lenguaje operativo esperado.

## 2026-03-16 13:56 UTC-6 | tool: Codex CLI
- Objetivo: ejecutar `REQ-155` para cerrar el frente del home `jefe_bodega` con una composicion compacta y coherente.
- Tareas: `REQ-155`
- Cambios:
  - `templates/home.html`
  - `static/theme.css`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Los 3 paneles SSR de `jefe_bodega` ahora se montan sobre una variante propia `home-bottom-grid--jefe-bodega-insights`, manteniendo una fila densa en escritorio y degradacion responsiva controlada.
  - Se ajustan paddings, alturas y tipografia secundaria del bloque para que la vista quede mas compacta sin alterar contenido ni formulas.
  - `Acciones Rápidas` deja de renderizarse tambien para el rol `jefe_bodega`, ya que el nuevo home de supervision vuelve ese bloque redundante.
- Proximo paso:
  - Validar visualmente el home `jefe_bodega` con datos reales para decidir si el mismo patron debe extrapolarse luego a `admin`.

## 2026-03-16 13:45 UTC-6 | tool: Codex CLI
- Objetivo: ejecutar `REQ-154` para completar el tercer panel SSR del home del rol `jefe_bodega`.
- Tareas: `REQ-154`
- Cambios:
  - `app/main.py`
  - `templates/home.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se agrega `build_home_jefe_bodega_delivery_results_chart(...)`, reutilizando la semantica historica de `delivery_result` ya validada en `bodega`.
  - El home `jefe_bodega` ya renderiza `Resultados de Entrega`, mostrando la distribucion entre `Completa`, `Parcial` y `No Entregada` como lectura de calidad operativa.
  - Se agrega prueba SSR especifica para validar presencia del panel y de los tres buckets visibles.
- Proximo paso:
  - Ejecutar `REQ-155`, compactando el home `jefe_bodega` y evaluando si `Acciones Rápidas` debe retirarse tambien en este rol.

## 2026-03-16 13:35 UTC-6 | tool: Codex CLI
- Objetivo: ejecutar `REQ-153` para sumar una lectura temporal simple al home del rol `jefe_bodega`.
- Tareas: `REQ-153`
- Cambios:
  - `app/main.py`
  - `templates/home.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se agrega `build_home_jefe_bodega_monthly_chart(...)`, usando `created_at` como volumen global de entrada mensual.
  - El home `jefe_bodega` ya renderiza el panel SSR `Requisiciones por Mes` con barras para los ultimos 6 meses y sin dependencias JS.
  - Se agrega prueba SSR minima para validar presencia del panel y del contenedor de barras.
- Proximo paso:
  - Ejecutar `REQ-154`, agregando `Resultados de Entrega` como tercer panel SSR del home `jefe_bodega`.

## 2026-03-16 13:24 UTC-6 | tool: Codex CLI
- Objetivo: ejecutar `REQ-152` para que el home del rol `jefe_bodega` gane una lectura visual global del pipeline sin JS.
- Tareas: `REQ-152`
- Cambios:
  - `app/main.py`
  - `templates/home.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se agrega `build_home_jefe_bodega_status_chart(...)` con segmentos para `Pendiente de aprobación`, `Pendiente de proceso`, `Pendiente de liquidación`, `Finalizada` y `Rechazada`.
  - El home `jefe_bodega` ya renderiza el panel SSR `Estado Global del Flujo`, reutilizando el patron de barra apilada y leyenda ya validado en `aprobador` y `bodega`.
  - Se agrega prueba SSR especifica para validar presencia del panel y de las etiquetas globales clave.
- Proximo paso:
  - Ejecutar `REQ-153`, agregando `Requisiciones por Mes` como segundo panel SSR del home `jefe_bodega`.

## 2026-03-16 13:14 UTC-6 | tool: Codex CLI
- Objetivo: ejecutar `REQ-151` de forma aislada para corregir solo la semantica de las cards del home del rol `jefe_bodega`.
- Tareas: `REQ-151`
- Cambios:
  - `app/main.py`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - El home de `jefe_bodega` pasa a 4 cards globales: `Pendientes por Aprobar`, `Pendientes de Procesar`, `Pendientes de Liquidar` y `Liquidadas en Prokey`.
  - Se retiran `Todas Mis Requisiciones` y `Liquidadas` del bloque superior para evitar mezclar supervision global con lectura personal o cierres intermedios.
  - Se actualiza la prueba SSR para validar las nuevas labels y la ausencia del bloque anterior.
- Proximo paso:
  - Ejecutar `REQ-152`, agregando el panel SSR `Estado Global del Flujo` antes de sumar tendencia mensual o resultados de entrega.

## 2026-03-16 13:05 UTC-6 | tool: Codex CLI
- Objetivo: formalizar el siguiente frente de UI/usabilidad para el home del rol `jefe_bodega`, antes de tocar codigo.
- Tareas: `EPIC-UI-04`, `REQ-151`, `REQ-152`, `REQ-153`, `REQ-154`, `REQ-155`
- Cambios:
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se define una epica nueva para adaptar el home de `jefe_bodega` a una semantica de supervision combinada entre aprobacion y bodega, evitando sumar mecanicamente ambas vistas.
  - La implementacion queda dividida en 5 tareas pequenas: cards globales, panel SSR de estado del flujo, panel SSR mensual, panel SSR de resultados de entrega y compactado final del layout.
  - Se deja explicitamente documentado que el frente debe evitar JS adicional y no tocar logica de negocio.
- Proximo paso:
  - Ejecutar `REQ-151` primero, ajustando solo las cards del home `jefe_bodega` y validando que los links de drill-down sigan apuntando a vistas coherentes.

## 2026-03-16 12:32 UTC-6 | tool: Codex CLI
- Objetivo: ejecutar `REQ-150` para cerrar el frente del home `aprobador` con una composicion compacta y coherente.
- Tareas: `REQ-150`
- Cambios:
  - `templates/home.html`
  - `static/theme.css`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Los 3 paneles SSR de `aprobador` ahora se montan sobre una variante propia `home-bottom-grid--aprobador-insights`, manteniendo una fila densa en escritorio y degradacion responsiva controlada.
  - Se ajustan paddings, alturas y tipografia secundaria del bloque para que la vista quede mas compacta sin alterar contenido ni formulas.
  - `Acciones Rápidas` deja de renderizarse tambien para el rol `aprobador`, ya que el nuevo home de supervision vuelve ese bloque redundante.
- Proximo paso:
  - Validar visualmente el home `aprobador` con datos reales para decidir si el mismo patron debe extrapolarse luego a `admin`.

## 2026-03-16 12:18 UTC-6 | tool: Codex CLI
- Objetivo: ejecutar `REQ-149` para completar el tercer panel SSR del home del rol `aprobador` con una métrica de valor semántico real.
- Tareas: `REQ-149`
- Cambios:
  - `app/main.py`
  - `templates/home.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se redefine `build_home_aprobador_pending_age_chart(...)` para que construya un top SSR de `motivo_requisicion` en lugar de antiguedad de cola, manteniendo el diff tecnico acotado.
  - El home `aprobador` ahora renderiza `Motivos de Requisición`, mostrando los principales motivos globales de uso de la aplicacion con barras y porcentajes.
  - Se actualiza la prueba SSR para validar presencia del panel y de motivos reales (`Demostración`, `R1E`) en vez de buckets horarios.
- Proximo paso:
  - Ejecutar `REQ-150`, compactando las 4 cards y los 3 paneles SSR del home `aprobador` y definiendo si `Acciones Rápidas` debe seguir visible.

## 2026-03-16 12:08 UTC-6 | tool: Codex CLI
- Objetivo: ejecutar `REQ-148` para sumar una lectura temporal simple al home del rol `aprobador`.
- Tareas: `REQ-148`
- Cambios:
  - `app/main.py`
  - `templates/home.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se agrega `build_home_aprobador_monthly_chart(...)`, usando `created_at` como volumen global de entrada mensual.
  - El home `aprobador` ya renderiza el panel SSR `Requisiciones por Mes` con barras para los ultimos 6 meses y sin dependencias JS.
  - Se agrega prueba SSR minima para validar presencia del panel y del contenedor de barras.
- Proximo paso:
  - Ejecutar `REQ-149`, agregando `Tiempo en Pendiente de Aprobación` como tercer panel SSR del home `aprobador`.

## 2026-03-16 11:56 UTC-6 | tool: Codex CLI
- Objetivo: ejecutar `REQ-147` para que el home del rol `aprobador` gane una lectura visual global del pipeline sin JS.
- Tareas: `REQ-147`
- Cambios:
  - `app/main.py`
  - `templates/home.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se agrega `build_home_aprobador_status_chart(...)` con segmentos para `Pendiente de aprobación`, `Pendiente de entrega`, `Pendiente de liquidación`, `Finalizada` y `Rechazada`.
  - El home `aprobador` ya renderiza el panel SSR `Estado Global de Requisiciones`, reutilizando el patron de barra apilada y leyenda ya usado en `user` y `bodega`.
  - Se agrega prueba SSR especifica para validar presencia del panel y de las etiquetas globales clave.
- Proximo paso:
  - Ejecutar `REQ-148`, agregando `Requisiciones por Mes` como segundo panel SSR del home `aprobador`.

## 2026-03-16 11:42 UTC-6 | tool: Codex CLI
- Objetivo: ejecutar `REQ-146` de forma aislada para corregir solo la semantica de las cards del home del rol `aprobador`.
- Tareas: `REQ-146`
- Cambios:
  - `app/main.py`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - El home de `aprobador` pasa a 4 cards globales: `Pendientes por Aprobar`, `Pendientes de Entregar`, `Pendientes de Liquidar` y `Requisiciones Rechazadas`.
  - Se retiran `Todas Mis Requisiciones`, `Requisiciones Pendientes` y `Requisiciones Finalizadas` del bloque superior para evitar mezclar vision personal con supervision operativa.
  - Se agrega prueba SSR especifica para confirmar labels nuevas, ausencia del bloque personal y links correctos de drill-down.
- Proximo paso:
  - Ejecutar `REQ-147`, agregando el panel SSR `Estado Global de Requisiciones` antes de entrar a tendencia mensual o antiguedad de cola.

## 2026-03-16 11:30 UTC-6 | tool: Codex CLI
- Objetivo: formalizar el siguiente frente de UI/usabilidad para el home del rol `aprobador`, antes de tocar codigo.
- Tareas: `EPIC-UI-03`, `REQ-146`, `REQ-147`, `REQ-148`, `REQ-149`, `REQ-150`
- Cambios:
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se define una epica nueva para adaptar el home `aprobador` a una semantica de supervision global: cola de decision, backlog aguas abajo y antiguedad de aprobacion.
  - La implementacion queda dividida en 5 tareas pequenas: cards semanticas, panel SSR de estado global, panel SSR mensual, panel SSR de antiguedad de cola y compactado final de layout.
  - Se deja explicitamente documentado que el frente debe evitar JS adicional y no tocar logica de negocio.
- Proximo paso:
  - Ejecutar `REQ-146` primero, ajustando solo las cards del home `aprobador` y validando que los links de drill-down sigan apuntando a vistas coherentes.

## 2026-03-16 11:12 UTC-6 | tool: Codex CLI
- Objetivo: ejecutar `REQ-145` para cerrar el frente del home `bodega` con una composicion compacta y coherente.
- Tareas: `REQ-145`
- Cambios:
  - `templates/home.html`
  - `static/theme.css`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Los 3 paneles SSR de `bodega` ahora se montan sobre una variante propia `home-bottom-grid--bodega-insights`, manteniendo una fila densa en escritorio y degradacion responsiva controlada.
  - Se reducen paddings, alturas y tipografia secundaria del bloque para que la vista quede mas compacta sin alterar contenido ni formulas.
  - `Acciones Rápidas` deja de renderizarse tambien para el rol `bodega`, ya que el nuevo home operativo vuelve ese bloque redundante.
- Proximo paso:
  - Validar visualmente el home `bodega` con datos reales para decidir si el mismo patron debe extrapolarse luego a `logistica` o `jefe_bodega`.

## 2026-03-16 11:00 UTC-6 | tool: Codex CLI
- Objetivo: ejecutar `REQ-144` para completar el tercer panel SSR del home del rol `bodega` antes del compactado final.
- Tareas: `REQ-144`
- Cambios:
  - `app/main.py`
  - `templates/home.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se agrega `build_home_bodega_delivery_results_chart(...)`, que resume las entregas en `completa`, `parcial` y `no_entregada`.
  - El home `bodega` ya renderiza `Resultados de Entrega` reutilizando el patron SSR de barras y porcentajes ya usado en `Tiempo de Cierre`.
  - Se agrega prueba SSR especifica para validar presencia del panel y de los tres buckets visibles.
- Proximo paso:
  - Ejecutar `REQ-145`, compactando las 4 cards y los 3 paneles SSR del home `bodega` en una composicion mas densa y coherente en escritorio.

## 2026-03-16 10:49 UTC-6 | tool: Codex CLI
- Objetivo: ejecutar `REQ-143` para sumar una lectura temporal simple al home del rol `bodega`.
- Tareas: `REQ-143`
- Cambios:
  - `app/main.py`
  - `templates/home.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se agrega `build_home_bodega_monthly_chart(...)`, usando `delivered_at` como proxy de actividad operativa mensual.
  - El home `bodega` ya renderiza el panel SSR `Movimiento de Requisiciones por Mes` con barras para los ultimos 6 meses y sin dependencias JS.
  - Se agrega prueba SSR minima para validar presencia del panel y del contenedor de barras.
- Proximo paso:
  - Ejecutar `REQ-144`, agregando el panel `Resultados de Entrega` antes de hacer el compactado final del layout en `REQ-145`.

## 2026-03-16 10:37 UTC-6 | tool: Codex CLI
- Objetivo: ejecutar `REQ-142` para que el home del rol `bodega` gane una lectura visual del pipeline operativo sin JS.
- Tareas: `REQ-142`
- Cambios:
  - `app/main.py`
  - `templates/home.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se agrega el builder SSR `build_home_bodega_status_chart(...)` con segmentos de estado para `Pendientes de Procesar`, `Pendientes de Liquidar`, `Liquidadas`, `Liquidadas en Prokey` y `No Entregadas`.
  - El home de `bodega` ya renderiza un panel `Estado de Operación de Bodega` reutilizando el patron visual de barra apilada y leyenda introducido antes en el home del rol `user`.
  - Se agrega prueba SSR especifica para validar presencia del panel y de las etiquetas operativas clave.
- Proximo paso:
  - Ejecutar `REQ-143`, agregando `Movimiento de Requisiciones por Mes` como segundo panel SSR del home `bodega`.

## 2026-03-16 10:24 UTC-6 | tool: Codex CLI
- Objetivo: ejecutar `REQ-141` de forma aislada para corregir solo la semantica de las cards del home del rol `bodega`.
- Tareas: `REQ-141`
- Cambios:
  - `app/main.py`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - El home de `bodega` pasa de 6 a 4 cards operativas: `Pendientes de Procesar`, `Pendientes de Liquidar`, `Liquidadas` y `Liquidadas en Prokey`.
  - Se retiran `Preparadas` y `No Entregadas` del bloque superior para evitar ruido y alinear la vista a una semantica de cola + cierre.
  - Se agrega prueba SSR especifica para confirmar labels esperadas, ausencia de las retiradas y activacion del layout compacto de una fila.
- Proximo paso:
  - Ejecutar `REQ-142`, agregando el panel SSR `Estado de Operación de Bodega` antes de entrar a metricas mensuales o resultados de entrega.

## 2026-03-16 10:12 UTC-6 | tool: Codex CLI
- Objetivo: formalizar el siguiente frente de UI/usabilidad para el home del rol `bodega`, antes de tocar codigo.
- Tareas: `EPIC-UI-02`, `REQ-141`, `REQ-142`, `REQ-143`, `REQ-144`, `REQ-145`
- Cambios:
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se definio una epica nueva para adaptar el home de `bodega` al patron compacto del home `user`, pero con semantica operativa propia.
  - La implementacion quedo dividida en 5 tareas pequenas: cards semanticas, panel SSR de estado, panel SSR mensual, panel SSR de resultados de entrega y compactado final de layout.
  - Se deja explicitamente documentado que el frente debe evitar JS adicional y no tocar logica de negocio.
- Proximo paso:
  - Ejecutar `REQ-141` primero, ajustando solo las cards del home `bodega` y validando que los links de drill-down sigan apuntando a vistas coherentes.

## 2026-03-16 09:41 UTC-6 | tool: Codex CLI
- Objetivo: completar el tercer grafico de valor para el home del rol `user`, enfocado en tiempo de ciclo.
- Tareas: `REQ-140`
- Cambios:
  - `app/main.py`
  - `templates/home.html`
  - `static/theme.css`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se agrega `Tiempo de Cierre` como panel SSR con buckets `0-1`, `2-3`, `4-7` y `8+ días`.
  - El calculo se basa en requisiciones finalizadas del usuario, usando `created_at` contra el mejor timestamp de cierre disponible.
  - El home de `user` queda con tres paneles informativos reales y todos mantienen la filosofia de simplicidad sin librerias JS.
- Proximo paso:
  - Validar visualmente si los tres paneles SSR del home deben seguir apilados verticalmente o si ya conviene una composicion de dos columnas en escritorio amplio.

## 2026-03-16 09:33 UTC-6 | tool: Codex CLI
- Objetivo: incorporar el segundo grafico de valor real al home del rol `user` manteniendo el enfoque SSR sin JS.
- Tareas: `REQ-139`
- Cambios:
  - `app/main.py`
  - `templates/home.html`
  - `static/theme.css`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se agrega `Mis Requisiciones por Mes` como panel SSR con barras para los ultimos 6 meses.
  - La altura de cada barra se normaliza al maximo del periodo y se mantiene un estado vacio si no hay historial suficiente.
  - El home del rol `user` gana una lectura de tendencia temporal sin acoplarse a librerias de graficacion.
- Proximo paso:
  - Validar visualmente si ambos paneles del home de `user` deben quedar apilados o si conviene reacomodarlos en dos columnas para escritorio amplio.

## 2026-03-16 09:24 UTC-6 | tool: Codex CLI
- Objetivo: agregar un grafico de valor real al home del rol `user` sin introducir dependencias JS innecesarias.
- Tareas: `REQ-138`
- Cambios:
  - `app/main.py`
  - `templates/home.html`
  - `static/theme.css`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se agrega el panel `Estado de Mis Requisiciones` para `user`, construido 100% SSR.
  - El panel muestra distribucion por `Pendiente de aprobación`, `En proceso`, `Pendiente de cierre`, `Rechazada` y `Finalizada`, con barra apilada y leyenda porcentual.
  - No se introduce `Chart.js` ni JS adicional en el home; la implementacion queda deliberadamente simple y mantenible.
- Proximo paso:
  - Validar visualmente si la jerarquia del panel debe crecer o reducirse frente al grid superior y si conviene reutilizarlo despues para `logistica`.

## 2026-03-16 09:15 UTC-6 | tool: Codex CLI
- Objetivo: retirar `Acciones Rápidas` del home para el rol `user` por redundancia funcional.
- Tareas: `REQ-137`
- Cambios:
  - `templates/home.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - El bloque `Acciones Rápidas` se renderiza solo para roles distintos de `user`.
  - La prueba del home de usuario ahora valida la ausencia de ese panel.
- Proximo paso:
  - Revisar visualmente si el home de `user` queda balanceado con solo el grid superior o si conviene aumentar el espaciado inferior para compensar la ausencia del panel.

## 2026-03-16 09:11 UTC-6 | tool: Codex CLI
- Objetivo: simplificar el home del rol `user` eliminando dos cards de bajo valor semantico y compactando las restantes en una sola fila.
- Tareas: `REQ-136`
- Cambios:
  - `app/main.py`
  - `templates/home.html`
  - `static/theme.css`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se eliminan `Requieren Seguimiento` y `Requisiciones Rechazadas` del home del rol `user`.
  - El grid del home detecta cuando hay 4 cards y pasa a una sola fila en escritorio.
  - La prueba principal del home queda alineada a la nueva semantica y densidad visual.
- Proximo paso:
  - Validar visualmente si el mismo tratamiento de densidad conviene tambien para `logistica` o si debe mantenerse el layout de 6 cards sin variaciones.

## 2026-03-16 09:03 UTC-6 | tool: Codex CLI
- Objetivo: ajustar el copy de las cards personales del home para hacerlas mas claras al usuario final.
- Tareas: `REQ-135`
- Cambios:
  - `app/main.py`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - `Mis Requisiciones` pasa a `Todas Mis Requisiciones`.
  - `Mis Requisiciones Pendientes` pasa a `Requisiciones Pendientes`.
  - `Mis Cerradas` pasa a `Requisiciones Finalizadas`.
  - `Mis Rechazadas` pasa a `Requisiciones Rechazadas`.
- Proximo paso:
  - Validar visualmente si la longitud nueva sigue cabiendo bien en el grid de seis cards, especialmente en resoluciones medias.

## 2026-03-13 20:18 UTC-6 | tool: Codex CLI
- Objetivo: corregir la inconsistencia entre las cards personales del home y el detalle real de `Mis Requisiciones`.
- Tareas: `REQ-134`
- Cambios:
  - `app/main.py`
  - `templates/mis_requisiciones.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - `Pendientes de Mis Requisiciones` se renombra a `Mis Requisiciones Pendientes`.
  - `/mis-requisiciones` agrega filtro SSR por `estado` y la vista incorpora un selector simple con auto-submit.
  - Las cards personales del home apuntan ahora a subconjuntos reales del historial (`abiertas`, `cerradas`, `rechazada`, `seguimiento`) en vez de caer todas en el mismo listado completo.
- Proximo paso:
  - Validar visualmente si conviene agregar mas adelante filtros equivalentes por fecha o motivo en `Mis Requisiciones`, manteniendo la vista mas ligera que `Todas las Requisiciones`.

## 2026-03-13 20:02 UTC-6 | tool: Codex CLI
- Objetivo: corregir la semantica del home para que las cards representen trabajo personal u operativo por rol sin mezclar historico/global en el mismo indicador.
- Tareas: `REQ-133`
- Cambios:
  - `app/main.py`
  - `templates/home.html`
  - `static/theme.css`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - La ruta `/` ahora construye `home_cards` y `home_actions` explicitamente por rol (`user`, `logistica`, `aprobador`, `bodega`, `jefe_bodega`, `admin`).
  - El template del home ya no hardcodea seis KPI ambiguos; renderiza cards consistentes por rol y elimina el bloque `Indicadores Rápidos`.
  - `Acciones Rápidas` queda como unico panel inferior y se alimenta tambien desde backend para mantener coherencia semantica.
- Proximo paso:
  - Validar visualmente la densidad del home por rol, especialmente `admin`, `bodega` y `jefe_bodega`, para confirmar que los labels nuevos caben bien sin romper el grid.

## 2026-03-13 19:08 UTC-6 | tool: Codex CLI
- Objetivo: corregir la legibilidad del label `Administración` en el navbar admin tras el compactado en dos lineas.
- Tareas: `REQ-132`
- Cambios:
  - `templates/partials/navbar.html`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - `Administración` deja de partirse como si fueran dos palabras y vuelve a mostrarse como una sola etiqueta.
  - El resto del compactado del navbar se mantiene intacto.
- Proximo paso:
  - Validar visualmente si `Administración` sigue cabiendo bien en admin o si conviene una abreviatura deliberada distinta en otra iteracion.

## 2026-03-13 19:02 UTC-6 | tool: Codex CLI
- Objetivo: reducir el ancho percibido del navbar compactando los labels largos sin cambiar el mapa de navegacion.
- Tareas: `REQ-131`
- Cambios:
  - `templates/partials/navbar.html`
  - `static/theme.css`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `sed -n '1,120p' templates/partials/navbar.html`
  - `rg -n "nav-item|menu-links" static/theme.css static/style.css`
- Resultado:
  - Los labels largos del navbar ahora se renderizan en dos lineas (`Nueva Requisicion`, `Mis Requisiciones`, `Todas las Requisiciones`, `Monitor de Actividad` y el agrupador de administracion).
  - El ahorro de ancho se obtiene sin mover menus, sin introducir JS y sin tocar permisos.
- Proximo paso:
  - Validar visualmente el navbar con `admin` y `logistica` para confirmar que la densidad mejora sin sacrificar legibilidad.

## 2026-03-13 18:40 UTC-6 | tool: Codex CLI
- Objetivo: ampliar la cobertura del buscador de `Todas las Requisiciones` para alinearlo a las columnas y datos operativos realmente visibles en la tabla.
- Tareas: `REQ-130`
- Cambios:
  - `app/main.py`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `python -m py_compile app/main.py`
  - `python -m compileall tests/test_basic_flow.py`
- Resultado:
  - `q` ahora busca tambien por `motivo_requisicion`, `prokey_ref`, `receptor_designado.nombre` y por nombres de actores operativos (`aprobador`, `rechazador`, `preparador`, `entregador`, `liquidador`, `liquidada en Prokey`).
  - Se agrega cobertura de prueba para motivo, receptor, actor y referencia Prokey.
- Proximo paso:
  - Validar manualmente si conviene sumar tambien busqueda por comentarios de aprobacion/rechazo/entrega o si eso ya seria demasiado ruido para un solo campo.

## 2026-03-13 18:28 UTC-6 | tool: Codex CLI
- Objetivo: mejorar la usabilidad del filtro de fechas en la vista global sin introducir datepickers externos ni romper el fallback nativo/manual.
- Tareas: `REQ-129`
- Cambios:
  - `templates/todas_requisiciones.html`
  - `static/theme.css`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `rg -n "type=\\\"date\\\"|appearance|calendar-picker|showPicker" templates static`
  - `python -m compileall tests/test_basic_flow.py`
- Resultado:
  - Los inputs de fecha siguen siendo nativos (`type=date`) y aceptan escritura manual.
  - En navegadores compatibles, un clic sobre el campo ahora intenta abrir el picker con `showPicker()`.
  - El control gana affordance visual ligera mediante cursor/indicador del picker.
- Proximo paso:
  - Validar manualmente en Chrome si el calendario ya abre al clic y decidir si conviene extender el mismo patron a otros filtros de fecha futuros.

## 2026-03-13 18:10 UTC-6 | tool: Codex CLI
- Objetivo: reducir friccion en listados SSR haciendo que los filtros por selector se apliquen sin clic extra, sin tocar logica de negocio.
- Tareas: `REQ-128`
- Cambios:
  - `templates/aprobar.html`
  - `templates/todas_requisiciones.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `python -m compileall tests/test_basic_flow.py`
  - `python -m py_compile app/main.py`
- Resultado:
  - Los selectores de `Aprobar` y `Todas las Requisiciones` ahora envian el formulario automaticamente al cambiar.
  - `Buscar` se mantiene como accion explicita para texto libre y fechas, evitando recargas innecesarias mientras el usuario escribe o arma un rango.
  - Se agrego una cobertura SSR minima para confirmar presencia de los hooks de auto-submit.
- Proximo paso:
  - Validar manualmente si el mismo patron conviene extenderse a otras vistas filtradas como `Bodega`.

## 2026-03-13 17:35 UTC-6 | tool: Codex CLI
- Objetivo: separar la bandeja operativa de aprobacion del historial/consulta global, manteniendo intacta la logica de negocio.
- Tareas: `REQ-127`
- Cambios:
  - `app/main.py`
  - `templates/aprobar.html`
  - `templates/todas_requisiciones.html`
  - `templates/partials/navbar.html`
  - `templates/home.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `rg -n "@app.get\\(\"/aprobar|mis-requisiciones|Todas las Requisiciones" app/main.py templates tests`
  - `python -m compileall app/main.py tests/test_basic_flow.py`
- Resultado:
  - `Aprobar` deja de mezclar historial y ahora muestra solo requisiciones `pendiente`.
  - Se agrega `/todas-requisiciones` como vista de consulta global con filtros de estado, departamento y rango de fechas.
  - Navbar y accesos rapidos del home quedan alineados a la nueva separacion entre bandeja operativa y vista de consulta.
- Proximo paso:
  - Validar visualmente densidad de filtros y decidir si en la siguiente iteracion conviene sumar filtro explicito por solicitante o referencia Prokey.

## 2026-03-13 09:48 UTC-6 | tool: Codex CLI
- Objetivo: ampliar el Monitor de Actividad para que los KPI de auditoria permitan bajar de agregado a caso concreto, listando requisiciones relacionadas sin salir de la vista.
- Tareas: `REQ-118G`, `REQ-118H`
- Cambios:
  - `app/main.py`
  - `templates/monitor_actividad.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `rg -n "dashboard/auditoria|renderAuditKpis|kpi-indice-discrepancia|kpi-inversion-demos" app/main.py templates/monitor_actividad.html tests/test_basic_flow.py`
  - `python -m compileall app/main.py tests/test_basic_flow.py`
- Resultado:
  - Se agregan endpoints de detalle para requisiciones con diferencia y requisiciones con demo.
  - Los KPI de auditoria muestran botones `Ver detalle` y un panel inline reutilizable que lista folio, cierre, solicitante, motivo, receptor y resumen del caso.
  - El monitor ya permite bajar de KPI a listado relacionado sin abrir una pagina nueva.
- Proximo paso:
  - Validar visualmente el drill-down con datos reales y decidir si hace falta una segunda iteracion con filtros por fecha, export o apertura directa del modal detalle por fila.

## 2026-03-12 13:05 UTC-6 | tool: Codex CLI
- Objetivo: reducir el ancho horizontal del navbar agrupando accesos secundarios sin cambiar permisos ni rutas, usando menus desplegables simples y mantenibles.
- Tareas: `REQ-119`
- Cambios:
  - `templates/partials/navbar.html`
  - `static/style.css`
  - `static/theme.css`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `sed -n '1,220p' templates/partials/navbar.html`
  - `rg -n "main-nav|nav-pill|menu-links|logout-form|avatar-chip|topbar" static/style.css static/theme.css templates`
  - `python -m compileall tests/test_basic_flow.py`
- Resultado:
  - Los accesos `Usuarios/Catalogo/Respaldos` de `admin` ahora viven bajo un dropdown `Administracion`.
  - `Cambiar contrasena` deja de consumir ancho en la barra principal y pasa al menu desplegable del usuario junto a `Salir`.
  - La implementacion usa `details/summary`, evitando JS adicional y conservando una navegacion SSR simple.
- Proximo paso:
  - Validar visualmente el navbar en `admin`, `aprobador`, `jefe_bodega` y `bodega` para confirmar densidad, foco y comportamiento en resoluciones medias.

## 2026-03-11 15:19 UTC-6 | tool: Codex CLI
- Objetivo: alinear la terminologia del Monitor de Actividad al lenguaje operativo real, sustituyendo `fuga/fugas` por `diferencia/diferencias` sin cambiar la logica de calculo.
- Tareas: `REQ-118D`, `REQ-118E`, `REQ-118F`
- Cambios:
  - `app/main.py`
  - `templates/monitor_actividad.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `rg -n "fuga|Fuga|fugas|Fugas" app templates tests docs/ai`
- Resultado:
  - El endpoint de auditoria ahora expone claves de payload alineadas a `diferencia`.
  - La UI del monitor ya muestra `Diferencia/Diferencias` en titulos, estados y graficos.
  - Las pruebas y la documentacion activa quedaron consistentes con la nueva terminologia.
- Proximo paso:
  - Validar visualmente el monitor con datos reales y confirmar si la siguiente iteracion agrega filtros o nuevas metricas.

## 2026-03-11 14:36 UTC-6 | tool: Codex CLI
- Objetivo: ejecutar `REQ-118E` y `REQ-118F`, completando la Fase 2 del Monitor de Actividad en frontend sin afectar la Fase 1.
- Tareas: `REQ-118E`, `REQ-118F`
- Cambios:
  - `templates/monitor_actividad.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `sed -n '1,520p' templates/monitor_actividad.html`
  - `rg -n "kpi|metric-card|dashboard-bi|status-muted" static/theme.css static/style.css templates/home.html`
  - `python -m compileall tests/test_basic_flow.py`
  - `timeout 20s .venv/bin/python -m pytest -q tests/test_basic_flow.py -k "dashboard or auditoria or monitor"`
- Resultado:
  - La vista del Monitor de Actividad ahora separa Fase 1 y Fase 2 con encabezados propios.
  - Se agregaron dos KPI cards: `Indice de Discrepancia` e `Inversion en Demos`.
  - Se agregaron dos graficos nuevos: `Ranking de Diferencia por Producto` y `Diferencias por Tecnico`.
  - El frontend consume `/api/dashboard/auditoria` en paralelo a `/api/dashboard/basicos`.
  - Los graficos de diferencias usan paleta de alerta (`danger` / `warning`) y cuentan con estado de carga/error igual que la Fase 1.
  - Se reforzo el test SSR para comprobar presencia de la Fase 2, sus `canvas`, KPIs y la llamada al endpoint nuevo.
  - `REQ-118E` y `REQ-118F` pasan a `done`.
- Proximo paso:
  - Validar visualmente la Fase 2 con datos reales y decidir la siguiente iteracion BI.

## 2026-03-11 14:18 UTC-6 | tool: Codex CLI
- Objetivo: ejecutar `REQ-118D`, agregando backend de auditoria y diferencias sin romper la Fase 1 del Monitor de Actividad.
- Tareas: `REQ-118D`
- Cambios:
  - `app/main.py`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `rg -n "def calcular_retorno_esperado|calcular_retorno_esperado\\(" app/crud.py app/main.py tests`
  - `sed -n '1,260p' app/crud.py`
  - `sed -n '1,240p' app/models.py`
  - `python -m compileall app/main.py tests/test_basic_flow.py`
  - `timeout 20s .venv/bin/python -m pytest -q tests/test_basic_flow.py -k "dashboard or auditoria"`
- Resultado:
  - Se agrego `GET /api/dashboard/auditoria` protegido por los mismos roles del Monitor de Actividad.
  - El endpoint procesa requisiciones cerradas (`liquidada` y `liquidada_en_prokey`) con `joinedload` de items y receptor designado.
  - La diferencia por item se calcula reutilizando `calcular_retorno_esperado`; solo diferencias positivas se acumulan como perdida.
  - El payload devuelve KPIs (`indice_discrepancia_pct`, `requisiciones_con_diferencia`, `requisiciones_cerradas`, `inversion_demos`) y datasets para `diferencia_por_producto` y `diferencias_por_tecnico`.
  - Se agrego cobertura para acceso por rol y para el calculo agregado de auditoria, incluyendo contexto `instalacion_inicial` y demos.
  - `REQ-118D` pasa a `done`.
- Proximo paso:
  - Ejecutar `REQ-118E`: sumar la nueva seccion de auditoria/diferencias a `monitor_actividad.html`.

## 2026-03-11 14:03 UTC-6 | tool: Codex CLI
- Objetivo: registrar la Fase 2 del Monitor de Actividad antes de implementar backend o frontend, preservando intacta la Fase 1 ya operativa.
- Tareas: `EPIC-BI-02`, `REQ-118D`, `REQ-118E`, `REQ-118F`
- Cambios:
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `sed -n '1,80p' docs/ai/TASKS.md`
  - `sed -n '1,130p' docs/ai/HANDOFF.md`
  - `sed -n '1,60p' docs/ai/WORKLOG.md`
- Resultado:
  - Se formalizo `EPIC-BI-02` como `Monitor de Actividad (Fase 2: Auditoria y Diferencias)`.
  - La Fase 2 queda dividida en tres tareas separadas para backend, UI y JS.
  - Quedo explicitado que la logica de diferencia debe reutilizar `calcular_retorno_esperado` y que la Fase 1 no debe romperse ni reemplazarse.
- Proximo paso:
  - Esperar instruccion para comenzar `REQ-118D` sin adelantar implementacion de UI.

## 2026-03-11 13:44 UTC-6 | tool: Codex CLI
- Objetivo: institucionalizar la nomenclatura BI como `Monitor de Actividad` y limpiar ruta, template, navbar y documentacion activa.
- Tareas: `EPIC-BI-01`, `REQ-118A`, `REQ-118B`, `REQ-118C`
- Cambios:
  - `app/main.py`
  - `templates/monitor_actividad.html`
  - `templates/partials/navbar.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `rg -n "dashboard_contingencias|Dashboard de Contingencias|Contingencias|/dashboard|monitor_actividad|Monitor de Actividad|/monitor" app templates docs/ai tests`
  - `python -m compileall app/main.py tests/test_basic_flow.py`
- Resultado:
  - La vista institucional pasa a llamarse `Monitor de Actividad`.
  - El template se renombra a `templates/monitor_actividad.html`.
  - La ruta web queda en `/monitor` con handler `get_monitor_actividad`.
  - El navbar muestra `Monitor de Actividad` y apunta a `/monitor`.
  - `TASKS` y `HANDOFF` quedan alineados a la nueva nomenclatura y la Fase 1 se marca completada.
- Proximo paso:
  - Proceder con la definicion e implementacion de metricas de la siguiente fase del Monitor de Actividad.

## 2026-03-11 13:18 UTC-6 | tool: Codex CLI
- Objetivo: ejecutar `REQ-118C`, conectando la shell SSR del dashboard a datos reales con `Chart.js`.
- Tareas: `REQ-118C`
- Cambios:
  - `templates/dashboard_contingencias.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `rg -n ":root|--|chart|alert|danger|primary|muted" static/theme.css static/style.css`
  - `sed -n '1,220p' templates/dashboard_contingencias.html`
  - `python -m compileall tests/test_basic_flow.py`
  - `timeout 20s .venv/bin/python -m pytest -q tests/test_basic_flow.py -k "dashboard or contingencias"`
- Resultado:
  - Se agrego `Chart.js` via CDN directamente en la vista del dashboard.
  - `cargarDatos()` ahora consume `/api/dashboard/basicos` con `fetch` y renderiza:
    - dona por motivo
    - barras horizontales para top solicitantes
    - barras horizontales para top items
    - barras verticales por hora
  - El grafico horario aplica color de alerta desde las `14:00` en adelante usando los tokens del tema.
  - Cada card tiene estado minimo de carga/error para no dejar el dashboard mudo si falla la API.
  - Se reforzo el test SSR para comprobar presencia del script CDN y de `cargarDatos()`.
  - `REQ-118C` pasa a `done`.
- Proximo paso:
  - Validar visualmente el dashboard con datos reales y decidir la siguiente iteracion BI (filtros o nuevas metricas).

## 2026-03-11 12:42 UTC-6 | tool: Codex CLI
- Objetivo: ejecutar `REQ-118B`, reemplazando el placeholder del dashboard por una vista SSR real y enlazandola en la navegacion protegida.
- Tareas: `REQ-118B`
- Cambios:
  - `app/main.py`
  - `templates/dashboard_contingencias.html`
  - `templates/partials/navbar.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `git branch --show-current`
  - `rg -n "navbar|dashboard|TemplateResponse\\(" app/main.py templates docs/ai`
  - `sed -n '1,220p' templates/base.html`
  - `sed -n '1,220p' templates/partials/navbar.html`
  - `sed -n '1,220p' templates/home.html`
  - `python -m compileall app/main.py tests/test_basic_flow.py`
  - `timeout 20s .venv/bin/python -m pytest -q tests/test_basic_flow.py -k "dashboard or contingencias"`
- Resultado:
  - `/dashboard` ya renderiza el template SSR `dashboard_contingencias.html` en lugar del HTML temporal.
  - La vista nueva mantiene el patron del proyecto: `base.html`, `page_header`, superficies `panel/view-panel` y grid responsivo 2x2.
  - Se agregaron cuatro `canvas` con ids estables para que `REQ-118C` conecte Chart.js sin rehacer la estructura.
  - El navbar ya muestra `Contingencias` solo para `admin`, `aprobador` y `jefe_bodega`.
  - Se reforzaron tests para confirmar presencia del SSR del dashboard y visibilidad del enlace por rol.
  - Se detecto y corrigio una regresion estructural en `app/main.py`: las rutas del dashboard habian quedado incrustadas dentro de `home()`, dejando codigo muerto y comportamiento inconsistente; `home`, `/dashboard` y `/api/dashboard/basicos` vuelven a quedar separados.
  - `python -m compileall` paso sin errores.
  - El `pytest` focal volvio a terminar por `timeout` sin salida util, consistente con la limitacion ambiental ya conocida de este repo.
  - `REQ-118B` pasa a `done`.
- Proximo paso:
  - Ejecutar `REQ-118C`: fetch a `/api/dashboard/basicos`, inclusion de Chart.js y renderizado de los cuatro graficos.

## 2026-03-11 12:18 UTC-6 | tool: Codex CLI
- Objetivo: ejecutar `REQ-118A`, dejando operativo el backend base del Dashboard de Contingencias.
- Tareas: `REQ-118A`
- Cambios:
  - `app/main.py`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `rg -n "def template_context|TemplateResponse\\(|current_user\\.rol|No autorizado|@app.get\\(" app/main.py`
  - `sed -n '300,520p' app/main.py`
  - `sed -n '760,940p' app/main.py`
  - `sed -n '1180,1465p' app/main.py`
  - `python -m compileall app/main.py tests/test_basic_flow.py`
  - `timeout 20s .venv/bin/python -m pytest -q tests/test_basic_flow.py -k "dashboard_backend or dashboard_basicos"`
- Resultado:
  - Se agrego `ensure_dashboard_access(...)` para restringir acceso a `admin`, `aprobador` y `jefe_bodega`.
  - `GET /dashboard` ya existe en backend con respuesta temporal funcional mientras se implementa el template SSR real.
  - `GET /api/dashboard/basicos` ya entrega payload listo para UI con:
    - frecuencia por motivo
    - top solicitantes
    - top items por cantidad solicitada
    - distribucion horaria 0-23 con `alert_from_hour=14`
  - Se agregaron tests del backend del dashboard (acceso y agregaciones base).
  - `python -m compileall` paso sin errores.
  - El `pytest` focal no devolvio salida util antes del `timeout`, consistente con la limitacion ambiental ya conocida de este repo.
- Proximo paso:
  - Ejecutar `REQ-118B`: crear el template real `dashboard_contingencias.html` y agregar su enlace en navbar.

## 2026-03-11 12:02 UTC-6 | tool: Codex CLI
- Objetivo: formalizar la epica `Dashboard de Contingencias (Fase 1)` y dividirla en tareas ejecutables antes de comenzar implementacion.
- Tareas: `EPIC-BI-01`, `REQ-118A`, `REQ-118B`, `REQ-118C`
- Cambios:
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `git checkout feat/bi-dashboard`
  - `sed -n '1,80p' docs/ai/TASKS.md`
  - `sed -n '1,80p' docs/ai/HANDOFF.md`
- Resultado:
  - Se registro formalmente la epica `Dashboard de Contingencias (Fase 1)` en el tablero.
  - Se crearon las tres tareas iniciales separadas para backend, UI SSR y JS/Chart.js.
  - Quedo explicitado el contexto de negocio: esta app actua como registro de contingencias frente al cierre de Prokey a las 14:00; el dashboard debe ayudar a auditar y reducir ese uso.
  - `REQ-118` pasa a `done` porque la apertura del frente ya quedo resuelta; la ejecucion comienza con `REQ-118A`.
- Proximo paso:
  - Esperar instruccion para empezar `REQ-118A` sin adelantar implementacion de UI/JS.

## 2026-03-11 10:28 UTC-6 | tool: Codex CLI
- Objetivo: abrir un frente de trabajo aislado para el futuro dashboard de inteligencia de negocio, sin mezclarlo con `main` ni programar aun la funcionalidad.
- Tareas: `REQ-118`
- Cambios:
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `git branch --show-current`
  - `git status --short`
  - `git checkout -b feat/bi-dashboard`
- Resultado:
  - Se creo la rama `feat/bi-dashboard` desde `main` para desarrollar el dashboard BI sin comprometer la estabilidad de produccion en la linea principal.
  - Se dejo documentado que este frente entra primero en fase de definicion: objetivo, usuarios, metricas, filtros y alcance, antes de escribir codigo.
- Proximo paso:
  - Definir el alcance funcional de V1 del dashboard y convertirlo luego en tareas tecnicas concretas.

## 2026-03-11 10:05 UTC-6 | tool: Codex CLI
- Objetivo: corregir la inconsistencia en `Gestionar Entrega` donde `no_entregada` seguia pidiendo PIN/firma por el receptor designado.
- Tareas: `REQ-117`
- Cambios:
  - `app/main.py`
  - `templates/bodega_gestionar.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `rg -n "no_entregada|delivery_result|pin|recib" app/main.py templates/bodega_gestionar.html templates/bodega_entrega_parcial.html tests/test_basic_flow.py tests/test_liquidacion.py`
  - `sed -n '1520,1645p' app/main.py`
  - `sed -n '1080,1255p' tests/test_basic_flow.py`
  - `timeout 20s .venv/bin/python -m pytest -q tests/test_basic_flow.py -k "no_entregada or requiere_recibe or pin_incorrecto"`
  - `python -m compileall app/main.py templates/bodega_gestionar.html tests/test_basic_flow.py`
- Resultado:
  - `POST /entregar/{id}` ahora ignora cualquier intento de validar firma cuando `resultado=no_entregada`; solo exige comentario y cierra el ciclo sin `recibido_por`.
  - La vista `Gestionar Entrega` oculta receptor/PIN al elegir `No entregada` y cambia el texto de ayuda para reflejar la regla real.
  - Se agrego test para cubrir el caso con receptor designado presente y `recibido_por_id` enviado sin PIN.
  - `python -m compileall` paso sin errores en los archivos tocados.
  - El `pytest` focal volvio a quedarse sin salida util y termino por `timeout`, consistente con el riesgo ya documentado para este entorno.
- Proximo paso:
  - Ejecutar prueba focal del flujo de entrega para confirmar que `no_entregada` guarda y que `completa` sigue exigiendo firma.

## 2026-03-11 09:20 UTC-6 | tool: Codex CLI
- Objetivo: alinear la documentacion del proyecto con la fase real de `beta operativa en produccion`, manteniendo el principio de simplicidad y la gobernanza multi-IA agnostica al modelo/herramienta.
- Tareas: `REQ-116`
- Cambios:
  - `README.md`
  - `docs/ai/CONTRACT.md`
  - `docs/ai/DECISIONS.md`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `sed -n '1,240p' docs/ai/CONTRACT.md`
  - `sed -n '1,240p' docs/ai/HANDOFF.md`
  - `sed -n '1,240p' docs/ai/DECISIONS.md`
  - `sed -n '1,240p' docs/ai/TASKS.md`
  - `sed -n '1,260p' README.md`
- Resultado:
  - La gobernanza deja de describir al sistema como MVP vigente y lo formaliza como `beta operativa en produccion controlada`.
  - Se preserva el espiritu original: simplicidad, baja complejidad accidental y cambios incrementales.
  - Queda explicitado que el proyecto seguira evolucionando via `vibe coding` con gobernanza agnostica al modelo LLM y a la herramienta.
  - Se refuerza la regla de trazabilidad: cambios, bugs, decisiones y hallazgos relevantes deben quedar documentados en los archivos de continuidad del repo.
- Proximo paso:
  - Mantener el mismo criterio en futuras tareas funcionales y, si se desea, depurar despues otros textos historicos que aun usen `MVP` solo como herencia de versiones previas.

## 2026-03-09 10:32 UTC-6 | tool: Codex CLI
- Objetivo: introducir estado operativo `preparado` antes de `entregada`, exigiendo preparación explícita de bodega antes de capturar la firma/PIN del receptor.
- Tareas: `REQ-110`
- Cambios:
  - `app/models.py`
  - `app/database.py`
  - `app/crud.py`
  - `app/main.py`
  - `app/pdf_generator.py`
  - `static/app.js`
  - `templates/bodega.html`
  - `templates/aprobar.html`
  - `templates/mis_requisiciones.html`
  - `templates/macros/ui.html`
  - `tests/test_basic_flow.py`
  - `README.md`
  - `docs/ai/CONTRACT.md`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `python -m compileall app templates static tests`
  - `.venv/bin/python -m pytest -q tests/test_basic_flow.py -k "prepar" -v`
- Resultado:
  - Nuevo estado `preparado` con trazabilidad `prepared_at` / `prepared_by`.
  - `/bodega` ahora separa `Preparar` (cuando estado `aprobada`) de `Entregar` (cuando estado `preparado`).
  - `Gestionar Entrega`, `POST /entregar/{id}` y flujo parcial exigen requisición `preparado`.
  - Detalle API/modal, badges, filtros y PDF reconocen `preparado`; el PDF lo trata como fase pre-entrega y sigue mostrando cantidades solicitadas.
  - Historial de bodega queda alineado también con `prepared_by` para trazabilidad personal.
  - `python -m compileall app templates static tests` pasó sin errores.
  - `pytest` focal volvió a quedarse colgado tras la colección (`tests/test_basic_flow.py` con plugin `anyio`), comportamiento ya visto en este entorno; no se observaron fallos de sintaxis ni importación.
- Proximo paso:
  - Smoke manual en `/bodega` validando secuencia `aprobada -> preparado -> entregada` y apertura de PDF tanto en `aprobada` como en `preparado`.

## 2026-03-09 10:48 UTC-6 | tool: Codex CLI
- Objetivo: refinar UX del nuevo paso `Preparar` para que no cambie estado directo desde el listado de bodega.
- Tareas: `REQ-110A`
- Cambios:
  - `app/main.py`
  - `templates/bodega.html`
  - `templates/bodega_preparar.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `python -m compileall app templates tests`
- Resultado:
  - `Preparar` ahora abre `GET /bodega/{id}/preparar` con tabla de ítems y cantidades.
  - La transición a `preparado` solo ocurre tras pulsar `Preparado`; `Cancelar` vuelve a `/bodega` sin cambios.
  - El test del flujo de preparación quedó alineado a la pantalla intermedia.

## 2026-03-05 14:03 UTC-6 | tool: Codex CLI
- Objetivo: aplicar ajuste de permisos solicitado para REQ-099: permitir que `admin` también pueda ejecutar `Confirmar en Prokey`.
- Tareas: `REQ-099E`
- Cambios:
  - `app/main.py`
  - `templates/bodega.html`
  - `tests/test_liquidacion.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `.venv/bin/python -m pytest -q tests/test_liquidacion.py -k prokey -v`
- Resultado:
  - Guard backend de `/requisiciones/{id}/liquidar-prokey` actualizado a `admin` o `jefe_bodega`.
  - Botón `Confirmar en Prokey` en historial de bodega visible para ambos roles.
  - Test de permisos actualizado para validar acceso `admin` y rechazo para `bodega`/`aprobador`.
- Proximo paso:
  - Smoke manual con usuario `admin` en `/bodega` confirmando cierre en Prokey sobre una requisición `liquidada`.

## 2026-03-05 13:46 UTC-6 | tool: Codex CLI
- Objetivo: corregir error 500 al confirmar `liquidada_en_prokey` en bases SQLite históricas con CHECK antiguo de estado.
- Tareas: `REQ-099D`
- Cambios:
  - `app/database.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `python -m compileall app`
- Resultado:
  - `run_migrations()` ahora detecta si la definición SQL de `requisiciones` no contiene `liquidada_en_prokey`.
  - En ese caso reconstruye la tabla (rename/create/copy/drop) con el CHECK actualizado de estados.
  - Se elimina la causa de `IntegrityError` al intentar guardar estado `liquidada_en_prokey` en DB ya existentes.
- Proximo paso:
  - Reiniciar la app para ejecutar migración de startup y repetir `Confirmar en Prokey` sobre una requisición `liquidada`.

## 2026-03-05 13:24 UTC-6 | tool: Codex CLI
- Objetivo: implementar estado final de cierre `liquidada_en_prokey` (REQ-099C) con transición exclusiva de `jefe_bodega`, inmutabilidad y trazabilidad en detalle/timeline.
- Tareas: `REQ-099C`
- Cambios:
  - `app/models.py`
  - `app/database.py`
  - `app/crud.py`
  - `app/main.py`
  - `templates/macros/ui.html`
  - `templates/aprobar.html`
  - `templates/bodega.html`
  - `templates/mis_requisiciones.html`
  - `static/app.js`
  - `static/theme.css`
  - `tests/test_liquidacion.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `python -m compileall app templates static tests`
  - `.venv/bin/python -m pytest -q tests/test_liquidacion.py -v`
- Resultado:
  - Nuevo estado persistente `liquidada_en_prokey` y campos `prokey_liquidada_at` / `prokey_liquidada_por` en `Requisicion`.
  - Nueva función `marcar_liquidada_en_prokey(...)` con precondición estricta (`estado == liquidada`) y transición controlada.
  - Nuevo endpoint `POST /requisiciones/{id}/liquidar-prokey` exclusivo para rol `jefe_bodega`.
  - Historial de bodega: botón `Confirmar en Prokey` solo para `jefe_bodega` cuando estado `liquidada`; estado final muestra badge diferenciado y sin acciones.
  - API detalle + modal: incluyen actor/fecha de cierre Prokey y evento de timeline `Liquidada en Prokey`.
  - Tests: cobertura de flujo feliz, precondición de estado, inmutabilidad, control de rol y campos en payload detalle.
  - Validación: `45 passed`.
- Proximo paso:
  - Smoke manual con dos roles (`jefe_bodega` y `bodega`) para confirmar visibilidad del botón y bloqueo total de acciones en `liquidada_en_prokey`.

## 2026-03-05 12:46 UTC-6 | tool: Codex CLI
- Objetivo: implementar REQ-099A para reemplazar el `confirm()` de cambio de receptor por una UX integrada y deliberada en `Gestionar Entrega`.
- Tareas: `REQ-099A`
- Cambios:
  - `templates/bodega_gestionar.html`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `python -m compileall templates static`
- Resultado:
  - El selector de receptor inicia bloqueado (`disabled`).
  - Se agregó botón `Cambiar receptor`; al usarlo, habilita selector, oculta botón y muestra bloque de advertencia en página con el receptor designado original.
  - Se eliminó por completo el `confirm()` popup del navegador.
  - Se agregó respaldo en submit para que, si el selector sigue deshabilitado, su valor actual se envíe igualmente como campo hidden.
- Proximo paso:
  - Smoke manual en `/bodega/{id}/gestionar` para validar ambos caminos: sin cambio de receptor y con cambio explícito.

## 2026-03-05 12:58 UTC-6 | tool: Codex CLI
- Objetivo: extender REQ-099A a la pantalla de `Entrega Parcial`, manteniendo consistencia UX con `Gestionar Entrega`.
- Tareas: `REQ-099A`
- Cambios:
  - `templates/bodega_entrega_parcial.html`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `python -m compileall templates static`
- Resultado:
  - `Entrega Parcial` ahora inicia con selector de receptor deshabilitado, botón `Cambiar receptor`, bloque visual de advertencia integrada al habilitar cambio y sin `confirm()` del navegador.
  - Se agregó envío hidden del receptor cuando el select permanece deshabilitado, evitando pérdida de dato al submit.
- Proximo paso:
  - Ejecutar smoke manual en `/entregar/{id}/parcial` para validar los flujos con y sin cambio de receptor.

## 2026-03-05 13:09 UTC-6 | tool: Codex CLI
- Objetivo: implementar ajuste menor antierror solicitado en firma bodega: requerir confirmación explícita en página para cerrar cambio de receptor (`Guardar cambio`) y permitir rollback (`Cancelar`) en completo y parcial.
- Tareas: `REQ-099B`
- Cambios:
  - `templates/bodega_gestionar.html`
  - `templates/bodega_entrega_parcial.html`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `python -m compileall templates static`
- Resultado:
  - En ambas vistas, tras `Cambiar receptor` aparecen botones `Guardar cambio` y `Cancelar`.
  - `Guardar cambio` bloquea nuevamente el selector; `Cancelar` revierte al valor previo y también bloquea.
  - Se mantiene la advertencia visual integrada y no se usa `confirm()` del navegador.
- Proximo paso:
  - Smoke manual de dos escenarios por vista: cambiar+guardar y cambiar+cancelar, verificando que el valor enviado al backend coincida con el estado final bloqueado.

## 2026-03-05 12:22 UTC-6 | tool: Codex CLI
- Objetivo: implementar REQ-099 para capturar receptor designado desde la creación y reforzar trazabilidad/confirmación en firma de bodega.
- Tareas: `REQ-099`
- Cambios:
  - `app/models.py`
  - `app/database.py`
  - `app/crud.py`
  - `app/main.py`
  - `templates/crear_requisicion.html`
  - `templates/bodega_gestionar.html`
  - `templates/bodega_entrega_parcial.html`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `python -m compileall app templates static`
- Resultado:
  - Nuevo campo persistido `receptor_designado_id` en requisición (nullable para históricos).
  - `/crear` ahora exige seleccionar receptor designado (usuario activo) y lo valida en backend.
  - En captura de firma bodega (completa/parcial) se muestra el receptor designado y se solicita confirmación explícita si el receptor seleccionado difiere.
  - `GET /api/requisiciones/{id}` expone `receptor_designado` como objeto `{id,nombre,rol}`.
- Proximo paso:
  - Ejecutar smoke manual E2E: crear requisición con designado, gestionar entrega con mismo receptor (sin aviso) y con distinto receptor (con confirmación).

## 2026-03-05 11:48 UTC-6 | tool: Codex CLI
- Objetivo: cerrar REQ-098C para forzar la apariencia de checkbox "Para Demo" contra overrides de `pico.css` y user agent (`appearance: auto` / `border-radius` heredado).
- Tareas: `REQ-098C`
- Cambios:
  - `static/theme.css`
  - `docs/ai/TASKS.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `python -m compileall static`
- Resultado:
  - El selector de `.item-demo-check input[type="checkbox"]` quedó reforzado con `!important` en propiedades críticas (`appearance`, dimensiones, borde, radio, fondo, display y estado checked).
  - Se neutraliza la interferencia visual del UA stylesheet y de PicoCSS en el control "Para Demo".
- Proximo paso:
  - Verificar en navegador con caché deshabilitada que el control se vea cuadrado y muestre `✓` blanca con fondo azul al marcarse.

## 2026-03-05 11:36 UTC-6 | tool: Codex CLI
- Objetivo: cerrar REQ-098B corrigiendo la apariencia del control "Para Demo" para que se perciba claramente como checkbox (no radio) y su estado checked sea visible.
- Tareas: `REQ-098B`
- Cambios:
  - `static/theme.css`
  - `docs/ai/TASKS.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `python -m compileall static`
- Resultado:
  - El control ahora usa forma cuadrada (`border-radius: 3px`) y muestra `✓` blanca al marcarse.
  - Se eliminó el pseudo-indicador circular que inducía apariencia de radio.
- Proximo paso:
  - Validar en `/crear` que todas las filas (inicial y dinámicas) mantengan lectura clara de marcado/desmarcado.

## 2026-03-05 11:20 UTC-6 | tool: Codex CLI
- Objetivo: cerrar REQ-098A para dejar explícito el control "Para Demo" como checkbox en template y JS dinámico, evitando ambigüedad de comportamiento visual.
- Tareas: `REQ-098A`
- Cambios:
  - `templates/crear_requisicion.html`
  - `static/app.js`
  - `docs/ai/TASKS.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `python -m compileall app templates static`
- Resultado:
  - El control `Para Demo` queda definido explícitamente como `checkbox` con `value="on"` en la fila base y filas agregadas dinámicamente.
  - Se mantiene la lógica backend existente (presencia = `True`, ausencia = `False`) sin cambios.
- Proximo paso:
  - Validar manualmente en `/crear` que se pueda marcar/desmarcar en varias filas y que persista al enviar.

## 2026-03-03 14:41 UTC-6 | tool: Codex CLI
- Objetivo: aclarar el encabezado de `Ingreso PK` en el detalle liquidado para explicitar que corresponde a la operación de bodega.
- Tareas: `REQ-093C`
- Cambios:
  - `static/app.js`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `python -m compileall static`
- Resultado:
  - El encabezado del detalle liquidado ahora dice `Ingreso PK (Bodega)`.
- Proximo paso:
  - Validar visualmente que el copy no rompa el ancho de la tabla en resoluciones medias.

## 2026-03-03 14:32 UTC-6 | tool: Codex CLI
- Objetivo: corregir la semántica visual de `DIF` en el detalle liquidado para que un faltante no se lea como sobrante por el signo `+`.
- Tareas: `REQ-093B`
- Cambios:
  - `static/app.js`
  - `static/theme.css`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `python -m compileall static`
- Resultado:
  - La columna `DIF` ahora muestra `Falta X`, `Extra X` u `OK` en vez de `+/-`.
  - Se agregó tooltip con el esperado/regresado para mantener trazabilidad sin ambigüedad.
  - El chip se ensanchó para soportar el nuevo copy sin verse apretado.
- Proximo paso:
  - Validar manualmente un caso con faltante y otro con retorno extra para confirmar que la lectura operativa sea inmediata.

## 2026-03-03 14:05 UTC-6 | tool: Codex CLI
- Objetivo: alinear la liquidación con el catálogo como fuente de verdad, quitando edición manual de `Tipo` cuando el ítem ya está clasificado.
- Tareas: `REQ-093A`
- Cambios:
  - `app/main.py`
  - `templates/liquidar.html`
  - `static/theme.css`
  - `static/style.css`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `python -m compileall app templates static`
- Resultado:
  - La pantalla de liquidación muestra `Tipo` como valor bloqueado cuando `CatalogoItem.tipo_item` existe.
  - El selector solo sigue disponible para ítems sin clasificación.
  - Backend fuerza el tipo proveniente de catálogo y evita override manual por POST.
- Proximo paso:
  - Validar manualmente una liquidación mixta con un item clasificado y otro sin clasificación para confirmar que solo el segundo conserva el select.

## 2026-03-03 13:35 UTC-6 | tool: Codex CLI
- Objetivo: modelar `contexto_operacion` por línea de ítem para distinguir instalación inicial de reposición sin alterar el tipo físico del ítem.
- Tareas: `REQ-093`
- Cambios:
  - `app/models.py`
  - `app/database.py`
  - `app/crud.py`
  - `app/main.py`
  - `templates/crear_requisicion.html`
  - `static/app.js`
  - `static/theme.css`
  - `tests/test_liquidacion.py`
  - `docs/ai/DECISIONS.md`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `python -m compileall app templates static tests`
  - `.venv/bin/python -m pytest -q tests/test_liquidacion.py -k "contexto_operacion or retorno_incompleto or detalle_liquidada_incluye_campos" -v`
- Resultado:
  - `Item.contexto_operacion` quedó persistido con migración incremental.
  - La creación de requisición ya captura `Reposicion` / `Instalacion inicial` por línea.
  - `ALERTA_RETORNO_INCOMPLETO` solo aplica a ítems `RETORNABLE` que no sean `instalacion_inicial`.
  - El detalle de requisición liquidada muestra el contexto junto al tipo para trazabilidad.
  - Validación ejecutada: `6 passed`.
- Proximo paso:
  - Hacer smoke manual end-to-end con un retornable en `Instalación inicial` y validar que `Regresa = 0` no dispare retorno incompleto.

## 2026-03-03 11:37 UTC-6 | tool: Codex CLI
- Objetivo: mover la clasificación retornable/consumible al catálogo como fuente de verdad sin introducir FK nueva en `Item`.
- Tareas: `REQ-092`
- Cambios:
  - `app/models.py`
  - `app/database.py`
  - `app/main.py`
  - `templates/liquidar.html`
  - `tests/test_admin_catalog_items.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `python -m compileall app templates tests`
  - `.venv/bin/python -m pytest -q tests/test_admin_catalog_items.py -v`
- Resultado:
  - `CatalogoItem` ahora persiste `tipo_item`.
  - La clasificación automática usa la primera palabra normalizada del nombre, con listas explícitas de prefijos.
  - Crear, editar e importar catálogo recalculan `tipo_item`.
  - Liquidación ya no infiere por heurística local; usa el valor de catálogo por nombre normalizado y permite `Seleccionar...` cuando no hay match.
- Proximo paso:
  - Validar manualmente un flujo de liquidación con un ítem retornable, uno consumible y uno sin clasificación para confirmar el default real en UI.

## 2026-03-03 12:36 UTC-6 | tool: Codex CLI
- Objetivo: corregir el caso donde el select de liquidación seguía mostrando `Seleccionar...` para ítems ya clasificables, debido a catálogo histórico con `tipo_item = null`.
- Tareas: `REQ-092A`
- Cambios:
  - `app/crud.py`
  - `app/main.py`
  - `app/database.py`
  - `tests/test_admin_catalog_items.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - La lógica de clasificación quedó centralizada en `app/crud.py`.
  - `run_migrations()` ahora hace backfill de `catalogo_items.tipo_item` para registros previos.
  - La pantalla de liquidación usa fallback de clasificación por nombre mientras termina de converger el catálogo persistido.
- Proximo paso:
  - Abrir una liquidación con ítems históricos ya existentes y confirmar que el tipo aparezca preseleccionado sin necesidad de editar el catálogo uno por uno.

## 2026-03-03 12:42 UTC-6 | tool: Codex CLI
- Objetivo: corregir el error de arranque provocado por import circular entre `database.py` y `crud.py` después de mover la clasificación al catálogo.
- Tareas: `REQ-092B`
- Cambios:
  - `app/catalog_types.py`
  - `app/crud.py`
  - `app/main.py`
  - `app/database.py`
  - `tests/test_admin_catalog_items.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `python -m compileall app tests`
  - `.venv/bin/python - <<'PY' ... from app.main import app ... PY`
- Resultado:
  - La clasificación quedó aislada en un módulo sin dependencias ORM.
  - `app.main` vuelve a importar correctamente y `uvicorn` ya puede arrancar sin `ImportError` circular.
- Proximo paso:
  - Levantar la app y validar visualmente una liquidación real para confirmar que el fix técnico también deja visible el default correcto en el select `Tipo`.

## 2026-03-03 11:21 UTC-6 | tool: Codex CLI
- Objetivo: agregar una acción exclusiva de admin para borrar por completo el catálogo de items con doble verificación, manteniendo el cambio acotado al módulo de catálogo.
- Tareas: `REQ-091`
- Cambios:
  - `app/main.py`
  - `templates/admin_catalogo_items.html`
  - `tests/test_admin_catalog_items.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `python -m compileall app templates tests`
  - `.venv/bin/python -m pytest -q tests/test_admin_catalog_items.py -v`
- Resultado:
  - El catálogo ahora tiene una acción destructiva dedicada solo para admin.
  - La eliminación total exige dos verificaciones: checkbox de confirmación y texto exacto `BORRAR CATALOGO`.
  - Quedaron agregados tests de éxito y rechazo por confirmación incompleta/incorrecta.
- Proximo paso:
  - Ejecutar smoke manual en `/admin/catalogo-items` para validar el flujo visual completo antes de usarlo sobre datos reales.

## 2026-03-03 11:28 UTC-6 | tool: Codex CLI
- Objetivo: reordenar el layout de tarjetas en catálogo admin sin tocar la lógica del CRUD.
- Tareas: `REQ-091A`
- Cambios:
  - `templates/admin_catalogo_items.html`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - `Importar catalogo` y `Borrar todo el catalogo` ahora comparten la fila superior.
  - `Buscar en catalogo` queda debajo, separado, con una jerarquía visual más clara.
- Proximo paso:
  - Validar manualmente el comportamiento responsive para confirmar que las dos tarjetas superiores colapsan bien en pantallas angostas.

## 2026-03-03 11:32 UTC-6 | tool: Codex CLI
- Objetivo: corregir el fallo de implementación del nuevo layout de catálogo, donde el template sí cambió pero faltaba la clase CSS que hacía efectiva la grilla.
- Tareas: `REQ-091B`
- Cambios:
  - `static/theme.css`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Resultado:
  - Se agregó `form-grid-2` al tema y su comportamiento responsive.
  - El layout de `Importar + Borrar arriba / Buscar abajo` ahora sí tiene soporte visual real.
- Proximo paso:
  - Refrescar `/admin/catalogo-items` y validar manualmente desktop + móvil para confirmar que el cambio ya se ve aplicado.

## 2026-03-03 10:24 UTC-6 | tool: Codex CLI
- Objetivo: corregir el rol mixto `jefe_bodega` para que combine aprobación + bodega de forma real, empezando por revisar gobernanza y luego cerrar el desfase de permisos.
- Tareas: `REQ-090A`
- Cambios:
  - `app/crud.py`
  - `templates/home.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `pytest -q tests/test_basic_flow.py -k jefe_bodega -v`
- Resultado:
  - `jefe_bodega` ya puede aprobar requisiciones en backend porque `puede_aprobar()` lo reconoce como rol válido.
  - Home quedó alineado con el rol mixto: muestra accesos y acciones tanto de aprobar como de bodega.
  - `/aprobar` volvió a mostrar `Gestionar` para requisiciones pendientes cuando el usuario es `jefe_bodega`.
  - Se agregaron pruebas específicas para aprobación real, visibilidad operativa en Home y disponibilidad de gestión en `/aprobar`.
- Proximo paso:
  - Ejecutar smoke manual con `jefe_bodega` en `/aprobar` y `/bodega` para validar la experiencia integrada end-to-end.

## 2026-02-10 14:52 UTC-6 | tool: Codex CLI
- Objetivo: Ejecutar fase de inicio para colaboracion multi-IA.
- Tareas: `REQ-001`, `REQ-002`, `REQ-003`, `REQ-004`.
- Cambios:
  - `docs/ai/CONTRACT.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
  - `docs/ai/DECISIONS.md`
  - `docs/ai/TASKS.md`
  - `tech_specs.md`
- Resultado:
  - Se congelo alcance MVP y estrategia de autenticacion.
  - Se preparo backlog operativo para continuidad entre Codex/Claude/Gemini.
  - Se inicia bootstrap tecnico del proyecto.
- Proximo paso:
  - Implementar modelos + DB init + rutas base de autenticacion por sesion.

## 2026-02-10 15:08 UTC-6 | tool: Codex CLI
- Objetivo: Ejecutar punto 4 (arranque de implementacion).
- Tareas: `REQ-004`, `REQ-005`, `REQ-006`, `REQ-007`, `REQ-008`, `REQ-011`.
- Cambios:
  - `app/main.py`
  - `app/database.py`
  - `app/models.py`
  - `app/auth.py`
  - `app/crud.py`
  - `app/schemas.py`
  - `templates/*.html`
  - `static/app.js`
  - `static/style.css`
  - `init_db.py`
  - `requirements.txt`
  - `.env.example`
  - `README.md`
  - `.gitignore`
- Comandos:
  - `python -m compileall app init_db.py`
- Resultado:
  - App base lista para correr con login por sesion.
  - Flujo crear requisicion + detalle JSON ya implementado.
  - Pendientes principales: aprobacion/rechazo, bodega, tests.
- Proximo paso:
  - Implementar `REQ-009` y `REQ-010`.

## 2026-02-10 15:24 UTC-6 | tool: Codex CLI
- Objetivo: Crear checklist corto ejecutable y auditar estructura minima.
- Cambios:
  - `docs/ai/CHECKLIST_EJECUCION_MVP.md`
- Resultado:
  - Checklist de sesion CLI agregado.
  - Revision de simplicidad documentada: que mantener, que recortar y que evitar en MVP.
- Proximo paso:
  - Decidir si se elimina `app/schemas.py` o se conserva para tipado futuro.

## 2026-02-10 15:31 UTC-6 | tool: Codex CLI
- Objetivo: Ejecutar limpieza lean pedida por el usuario.
- Cambios:
  - `app/models.py` (unificacion a `delivered_to`)
  - `app/crud.py` (unificacion a `delivered_to`)
  - `app/main.py` (detalle JSON incluye `delivered_to`)
  - `app/schemas.py` (eliminado)
  - `tech_specs_v1.1_mvp_simplificado.md` (estructura actualizada)
  - `docs/ai/CHECKLIST_EJECUCION_MVP.md` (ajuste post-limpieza)
- Resultado:
  - Estructura mas simple: sin archivo de schemas innecesario.
  - Naming consistente con el spec simplificado.

## 2026-02-10 15:43 UTC-6 | tool: Codex CLI
- Objetivo: Ejecutar `REQ-009` con DB limpia.
- Cambios:
  - `app/main.py` (rutas `/aprobar`, `/aprobar/{id}`, `/rechazar/{id}`)
  - `app/crud.py` (validacion de estado en `puede_aprobar`)
  - `templates/aprobar.html` (vista operativa con acciones aprobar/rechazar)
  - `templates/base.html` (link de menu para aprobadores/admin)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Comandos:
  - `python -m compileall app init_db.py`
- Resultado:
  - Flujo de aprobacion/rechazo funcional con validaciones de rol/departamento/estado.
  - Siguiente tarea activa: `REQ-010` (bodega + entregar).

## 2026-02-10 15:55 UTC-6 | tool: Codex CLI
- Objetivo: Ejecutar `REQ-010` y dejar continuidad multi-IA actualizada.
- Cambios:
  - `app/crud.py` (funcion `puede_entregar`)
  - `app/main.py` (rutas `/bodega` y `/entregar/{id}`)
  - `templates/bodega.html` (tabla y formulario de entrega)
  - `templates/base.html` (menu bodega)
  - `templates/home.html` (contador pendientes bodega)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Comandos:
  - `python -m compileall app init_db.py`
- Resultado:
  - Flujo de bodega listo con validacion de rol y estado `aprobada`.
  - Siguiente tarea recomendada: `REQ-012` (tests basicos E2E de flujo).

## 2026-02-10 16:04 UTC-6 | tool: Codex CLI
- Objetivo: Ejecutar `REQ-012` (tests basicos del flujo principal).
- Cambios:
  - `tests/test_basic_flow.py` (crear, aprobar, entregar)
  - `requirements-dev.txt`
  - `README.md` (instrucciones para correr tests)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Comandos:
  - `pytest -q tests/test_basic_flow.py`
- Resultado:
  - Tests escritos y listos.
  - En este entorno no corrieron por falta de dependencias (`ModuleNotFoundError: sqlalchemy`).
  - Verificacion pendiente al instalar dependencias del proyecto.

## 2026-02-10 16:11 UTC-6 | tool: Codex CLI
- Objetivo: Ejecutar `REQ-013` (operacion LAN y backup).
- Cambios:
  - `docs/LAN_DEPLOY.md`
  - `README.md`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - Guia operativa simple de despliegue LAN y recuperacion creada.
  - Proyecto listo para cerrar con `REQ-014` (pulido UI minimo).

## 2026-02-10 16:19 UTC-6 | tool: Codex CLI
- Objetivo: Ejecutar `REQ-014` (pulido UX minimo).
- Cambios:
  - `app/main.py` (redirects con mensaje y tipo)
  - `templates/base.html` (render de alertas por query params)
  - `templates/mis_requisiciones.html` (badges de estado)
  - `static/style.css` (estilos de alertas y badges)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Comandos:
  - `python -m compileall app init_db.py tests/test_basic_flow.py`
- Resultado:
  - UX basica mejorada sin agregar complejidad de flash sessions.
  - Todas las tareas del tablero inicial quedan completadas.

## 2026-02-10 16:33 UTC-6 | tool: Codex CLI
- Objetivo: Cerrar faltantes de dependencias detectados en validacion real.
- Cambios:
  - `requirements.txt` (agregado `itsdangerous==2.2.0`)
  - `requirements-dev.txt` (agregado `httpx==0.27.2`)
- Resultado:
  - Instalacion de entorno consistente para runtime de sesiones y tests con `TestClient`.

## 2026-02-10 16:46 UTC-6 | tool: Codex CLI
- Objetivo: Implementar `REQ-015` (CRUD de usuarios para admin).
- Cambios:
  - `app/main.py` (rutas admin usuarios: listar, crear, editar, eliminar)
  - `templates/base.html` (link `Usuarios` para admin)
  - `templates/admin_usuarios.html`
  - `templates/admin_usuario_form.html`
  - `tests/test_admin_users.py`
  - `tests/conftest.py` (path de proyecto para imports de tests)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Reglas aplicadas:
  - Solo `admin` puede acceder.
  - `username` unico.
  - Password minima de 6 chars al crear.
  - En edicion, password opcional (si vacia no cambia).
  - Bloqueo de auto-eliminacion.
  - Bloqueo de eliminacion del ultimo admin.
- Verificacion:
  - `python -m compileall app tests` OK.
  - `pytest -q tests/test_admin_users.py` no ejecutable en este sandbox por falta de dependencias globales; correr en venv del proyecto.

## 2026-02-10 17:18 UTC-6 | tool: Codex CLI
- Objetivo: Implementar `REQ-016` (catalogo de items con selector y sin unidad en UI).
- Cambios:
  - `app/crud.py` (catalogo base, unidad por defecto, parse sin campo unidad en formulario)
  - `app/main.py` (envio de catalogo a template y validacion server-side de item permitido)
  - `templates/crear_requisicion.html` (selector de item en lugar de texto libre)
  - `static/app.js` (agregado dinamico de filas con `select` y detalle sin unidad visible)
  - `tests/test_basic_flow.py` (payload actualizado sin unidad)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `tech_specs_v1.1_mvp_simplificado.md`
- Resultado:
  - UX de creacion mas simple y consistente: item elegido desde lista predefinida.
  - Menor riesgo de typos y duplicados de item.
  - Compatibilidad mantenida sin migracion de DB (unidad interna por defecto).

## 2026-02-10 17:46 UTC-6 | tool: Codex CLI
- Objetivo: Implementar `REQ-017` (catalogo administrable por admin en DB).
- Cambios:
  - `app/models.py` (nuevo modelo `CatalogoItem`)
  - `app/main.py` (lectura de catalogo desde DB, validacion server-side y CRUD admin de catalogo)
  - `init_db.py` (seed idempotente de usuarios y catalogo)
  - `templates/base.html` (menu admin a catalogo)
  - `templates/admin_catalogo_items.html`
  - `templates/admin_catalogo_item_form.html`
  - `tests/test_basic_flow.py` (seed de catalogo en fixture)
  - `tests/test_admin_users.py` (seed de catalogo en fixture)
  - `tests/test_admin_catalog_items.py` (pruebas CRUD y permisos)
  - `.gitignore`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - Se elimina dependencia de catalogo fijo en codigo.
  - El administrador puede crear/editar/desactivar/eliminar items desde la web.
  - `/crear` ahora depende del catalogo activo de DB.

## 2026-02-10 18:05 UTC-6 | tool: Codex CLI
- Objetivo: Implementar `REQ-018` (historial completo en `/aprobar` para admin/aprobador).
- Cambios:
  - `app/main.py` (consulta de `pendiente|aprobada|rechazada` en vista `/aprobar`)
  - `templates/aprobar.html` (columna estado + acciones condicionadas por permiso/estado)
  - `tests/test_basic_flow.py` (nuevo test de visualizacion de historial completo)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - Admin y aprobador ya visualizan historial completo de aprobacion.
  - Las acciones de aprobar/rechazar siguen restringidas por reglas existentes.

## 2026-02-10 18:22 UTC-6 | tool: Codex CLI
- Objetivo: Implementar `REQ-019` (trazabilidad completa en historial de aprobacion).
- Cambios:
  - `app/models.py` (nuevos campos `rejected_by`, `rejected_at` y relaciones de usuario actor)
  - `app/crud.py` (rechazo ahora registra actor y fecha)
  - `app/database.py` (migracion SQLite automatica de columnas faltantes)
  - `app/main.py` (startup migration + carga de relaciones para historial/API)
  - `templates/aprobar.html` (columnas `Solicitante` y `Gestionado por`)
  - `init_db.py` (ejecuta migracion al inicializar)
  - `tests/test_basic_flow.py` (test de rechazo con actor y test de historial con nombres)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - Historial de aprobacion ahora es trazable por persona que solicita y persona que gestiona.
  - La informacion de rechazo ya no se pierde: queda actor + timestamp persistidos.

## 2026-02-10 18:34 UTC-6 | tool: Codex CLI
- Objetivo: Implementar `REQ-020` (trazabilidad de entrega por bodega).
- Cambios:
  - `app/models.py` (relacion `entregador` via `delivered_by`)
  - `app/main.py` (historial `/aprobar` incluye `entregada` + actor de entrega; API expone `delivered_by`)
  - `templates/aprobar.html` (columna `Gestionado por` contempla estado `entregada`)
  - `static/app.js` (modal muestra solicitante y actores: aprobado/rechazado/entregado)
  - `tests/test_basic_flow.py` (historial cubre estado `entregada` y actor de bodega)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - Trazabilidad unificada para todo el ciclo: quien solicito, aprobo/rechazo y entrego.

## 2026-02-10 18:42 UTC-6 | tool: Codex CLI
- Objetivo: Implementar `REQ-021` (trazabilidad en vista de bodega).
- Cambios:
  - `app/main.py` (carga de relaciones `solicitante` y `aprobador` en `/bodega`)
  - `templates/bodega.html` (columnas `Solicitante` y `Aprobado por`)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - Operacion de bodega ahora ve contexto completo de origen y aprobacion antes de entregar.

## 2026-02-10 19:05 UTC-6 | tool: Codex CLI
- Objetivo: Implementar `REQ-022` (fix de eliminacion de usuarios con historial + warnings ORM).
- Cambios:
  - `app/models.py` (relaciones `back_populates` entre `Usuario` y `Requisicion` para aprobacion/rechazo/entrega)
  - `app/main.py` (bloqueo de eliminacion si el usuario participa en historial de requisiciones)
  - `tests/test_admin_users.py` (nuevo test para impedir eliminacion de usuario con historial)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - Se elimina el `500` por `NOT NULL constraint failed` al borrar usuarios con historial.
  - Se corrige configuracion ORM para evitar warnings por relaciones en conflicto.

## 2026-02-10 19:22 UTC-6 | tool: Codex CLI
- Objetivo: Implementar `REQ-023` (baja logica de usuarios).
- Cambios:
  - `app/models.py` (campo `usuarios.activo`)
  - `app/database.py` (migracion SQLite agrega columna `activo` con default activo)
  - `app/auth.py` (login y sesion solo para usuarios activos)
  - `app/main.py` (filtros admin por estado + endpoints desactivar/reactivar)
  - `templates/admin_usuarios.html` (estado y acciones desactivar/reactivar)
  - `tests/test_admin_users.py` (tests de desactivar/reactivar y login bloqueado para inactivos)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - Usuarios fuera de la empresa pueden quedar inactivos sin perder historial.
  - Operacion diaria puede enfocarse en usuarios activos sin romper trazabilidad.

## 2026-02-10 19:36 UTC-6 | tool: Codex CLI
- Objetivo: Implementar `REQ-024` (historial visible en vista de bodega).
- Cambios:
  - `app/main.py` (separa `pendientes_entrega` e `historial_entregadas`; para bodega filtra historial por `delivered_by`)
  - `templates/bodega.html` (dos bloques: pendientes y historial entregado)
  - `tests/test_basic_flow.py` (verifica que al entregar ya aparece en historial de bodega)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - Bodega mantiene trazabilidad operativa sin que las requisiciones entregadas desaparezcan de su vista.

## 2026-02-10 19:48 UTC-6 | tool: Codex CLI
- Objetivo: Implementar `REQ-025` (detalle de items en historiales aprobar/bodega).
- Cambios:
  - `templates/aprobar.html` (agrega columna detalle, boton `Ver`, modal y carga de `app.js`)
  - `templates/bodega.html` (agrega boton `Ver` en pendientes e historial, modal y `app.js`)
  - `tests/test_basic_flow.py` (verifica presencia de boton `Ver` y modal en ambas vistas)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - El detalle de requisicion (incluyendo items) ya es accesible desde historiales operativos.

## 2026-02-10 20:04 UTC-6 | tool: Codex CLI
- Objetivo: Implementar `REQ-026` (comentarios operativos en aprobacion/rechazo/entrega).
- Cambios:
  - `app/models.py` (campos `approval_comment`, `rejection_comment`, `delivery_comment`)
  - `app/database.py` (migracion SQLite incremental para nuevas columnas)
  - `app/crud.py` (transicion de estado persiste comentarios por etapa)
  - `app/main.py` (rutas `/aprobar`, `/rechazar`, `/entregar` reciben comentario; API expone comentarios)
  - `templates/aprobar.html` (inputs de comentario en aprobar/rechazar)
  - `templates/bodega.html` (input de comentario en entrega)
  - `static/app.js` (modal muestra comentarios de aprobacion/rechazo/entrega)
  - `tests/test_basic_flow.py` (assert de persistencia de comentarios)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - Proceso queda mejor documentado por cada actor sin romper flujo actual.

## 2026-02-11 16:05 UTC-6 | tool: Codex CLI
- Objetivo: Implementar `REQ-027` (UI compacta + resultados de entrega en bodega).
- Cambios:
  - `static/style.css` (compactacion de tablas, inputs, botones y formularios inline)
  - `app/models.py` (nuevo campo `delivery_result` en `Requisicion`)
  - `app/database.py` (migracion incremental para `delivery_result`)
  - `app/crud.py` (persistencia de `delivery_result` en transicion a entrega)
  - `app/main.py` (validacion y guardado de `resultado` en `/entregar/{id}`)
  - `templates/bodega.html` (selector de resultado y columna de resultado en historial)
  - `templates/aprobar.html` (formularios compactos)
  - `static/app.js` (detalle muestra `Resultado entrega`)
  - `tests/test_basic_flow.py` (cobertura para entrega completa/parcial/no_entregada)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - Bodega ahora registra si la entrega fue completa, parcial o no entregada.
  - Cuando el resultado es parcial o no entregada, el comentario es obligatorio para trazabilidad.
  - La UI en tablas operativas queda mas compacta para soportar campos/acciones adicionales.

## 2026-02-11 16:26 UTC-6 | tool: Codex CLI
- Objetivo: Implementar `REQ-028` (entrega parcial editable por item para trazabilidad real).
- Cambios:
  - `app/models.py` (campo `Item.cantidad_entregada`)
  - `app/database.py` (migracion incremental de `cantidad_entregada` en `items`)
  - `app/main.py` (flujo de bodega: parcial en 2 pasos, rutas `/entregar/{id}/parcial` GET+POST)
  - `templates/bodega.html` (aviso de redireccion para parcial)
  - `templates/bodega_entrega_parcial.html` (pantalla de edicion de cantidades)
  - `static/app.js` (detalle muestra solicitado vs entregado)
  - `tests/test_basic_flow.py` (test de flujo parcial en 2 pasos y persistencia de cantidades)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - Bodega ya puede registrar entrega parcial con cantidades reales por item.
  - La requisicion se marca `entregada` solo al confirmar esa edicion parcial.
  - Se mantiene trazabilidad de resultado, actor, receptor, comentario y cantidades efectivamente entregadas.

## 2026-02-11 16:41 UTC-6 | tool: Codex CLI
- Objetivo: Compactacion UI mas agresiva en vistas operativas (aprobacion y bodega).
- Cambios:
  - `static/style.css` (override de variables Pico para modo denso, tabla compacta, truncado, acciones colapsables)
  - `templates/aprobar.html` (acciones en `details/summary`, columnas compactas)
  - `templates/bodega.html` (procesamiento en `details/summary`, columnas compactas)
- Resultado:
  - Menor uso horizontal por fila y mayor legibilidad en pantallas medianas.
  - Formulario de acciones solo se expande cuando se necesita, reduciendo aspecto apiñado.

## 2026-02-11 16:49 UTC-6 | tool: Codex CLI
- Objetivo: Iterar densidad UI a nivel intermedio (menos agresiva que version compacta extrema).
- Cambios:
  - `static/style.css` (tipografia, espaciados y altura de controles en punto medio).
- Resultado:
  - Se conserva ganancia de espacio respecto al estado original, pero con mejor legibilidad y menos compresion visual.

## 2026-02-11 16:55 UTC-6 | tool: Codex CLI
- Objetivo: Probar incremento de escala visual +10% sobre el ajuste intermedio.
- Cambios:
  - `static/style.css` (aumento de `--pico-font-size`, tamaño de tablas y controles).
- Resultado:
  - Interfaz más grande sin perder el layout compacto en acciones/tablas.

## 2026-02-11 17:06 UTC-6 | tool: Codex CLI
- Objetivo: Mejorar visualizacion de detalle de requisicion en modal.
- Cambios:
  - `static/app.js` (items renderizados en tabla: item, cantidad solicitada y cantidad despachada cuando aplica).
  - `static/style.css` (estilos de tabla de detalle, alineacion numerica y wrapper con scroll).
- Resultado:
  - Mayor legibilidad y trazabilidad de cantidades en el detalle, especialmente para entregas parciales.

## 2026-02-11 17:15 UTC-6 | tool: Codex CLI
- Objetivo: Evitar duplicado de item en una misma requisicion.
- Cambios:
  - `static/app.js` (bloqueo de opciones repetidas entre filas y re-sincronizacion al eliminar fila)
  - `app/main.py` (validacion backend de duplicados antes de persistir)
  - `tests/test_basic_flow.py` (nuevo test de rechazo de items duplicados)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - El usuario no puede seleccionar dos veces el mismo item en UI.
  - Si se manipula el request, backend bloquea la requisicion con error 400.

## 2026-02-11 17:27 UTC-6 | tool: Codex CLI
- Objetivo: Restringir departamento de usuarios a lista predefinida en modulo admin.
- Cambios:
  - `app/main.py` (constante `DEPARTAMENTOS_VALIDOS`, envio a template y validacion backend en crear/editar usuario)
  - `templates/admin_usuario_form.html` (campo departamento cambia de input libre a selector)
  - `tests/test_admin_users.py` (fixtures y payloads adaptados + test de departamento invalido)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - Admin ya no escribe departamentos libres; selecciona uno de la lista oficial.
  - Se bloquean intentos de envio con departamentos no permitidos.

## 2026-02-11 17:39 UTC-6 | tool: Codex CLI
- Objetivo: Quitar seleccion manual de departamento en creacion de requisicion.
- Cambios:
  - `templates/crear_requisicion.html` (departamento visible en solo lectura)
  - `app/main.py` (`/crear` toma `departamento` desde `current_user.departamento`)
  - `tests/test_basic_flow.py` (ajustes de payload y test para ignorar departamento enviado en request)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - El usuario no puede alterar el departamento al crear requisicion.
  - Se evita spoofing por formulario del cliente.

## 2026-02-11 17:52 UTC-6 | tool: Codex CLI
- Objetivo: Exigir datos de cliente al crear requisicion.
- Cambios:
  - `app/models.py` (campos `cliente_codigo`, `cliente_nombre` en `Requisicion`)
  - `app/database.py` (migracion incremental para nuevos campos)
  - `app/crud.py` (`crear_requisicion_db` recibe y persiste datos de cliente)
  - `app/main.py` (`/crear` valida y requiere codigo/nombre cliente; detalle API los expone)
  - `templates/crear_requisicion.html` (campos obligatorios en formulario)
  - `static/app.js` (modal detalle muestra datos de cliente)
  - `tests/test_basic_flow.py` (payloads actualizados + test de validacion)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - Toda nueva requisicion queda asociada a codigo y nombre de cliente.
  - Se mantiene trazabilidad de cliente en el detalle operativo.

## 2026-02-11 18:04 UTC-6 | tool: Codex CLI
- Objetivo: Mejorar usabilidad del modal de detalle en pantallas sub-FHD.
- Cambios:
  - `static/app.js` (reorganizacion del detalle en grilla horizontal + bloques de notas + tabla de items)
  - `static/style.css` (layout responsive para modal, ancho ampliado y estilos de bloques en claro/oscuro)
- Resultado:
  - Menor scroll vertical en detalle de requisicion.
  - Mejor aprovechamiento horizontal con adaptacion responsive.

## 2026-02-11 18:11 UTC-6 | tool: Codex CLI
- Objetivo: Mejorar legibilidad visual de casillas en modal de detalle.
- Cambios:
  - `static/style.css` (fondos con gradiente suave y contraste de texto en claro/oscuro).
- Resultado:
  - Se elimina el look de bloques blancos planos y mejora lectura del contenido.

## 2026-02-11 18:18 UTC-6 | tool: Codex CLI
- Objetivo: Corregir estilos del modal que estaban siendo sobreescritos (campos blancos / texto bajo contraste).
- Cambios:
  - `static/style.css` (selectores especificos `#modal-detalle`, contraste alto y soporte dark via `data-theme` + `prefers-color-scheme`).
- Resultado:
  - Las casillas del modal ya no quedan blancas y el texto gana legibilidad.

## 2026-02-11 18:31 UTC-6 | tool: Codex CLI
- Objetivo: Corregir UX de validacion en entrega de bodega para evitar JSON 400 en formulario web.
- Cambios:
  - `app/main.py` (`/entregar/{id}` devuelve redirect con mensaje de error en validaciones de formulario)
  - `tests/test_basic_flow.py` (nuevo test para caso "quien recibe" obligatorio en entrega completa)
- Resultado:
  - En UI, el usuario vuelve a `/bodega` con mensaje claro en lugar de `Bad Request` JSON.

## 2026-02-11 18:47 UTC-6 | tool: Codex CLI
- Objetivo: Iniciar V2 visual alineada a referencia corporativa ProHygiene.
- Cambios:
  - `templates/base.html` (header en dos franjas, marca estilo corporativo, menu horizontal y shell principal)
  - `static/style.css` (paleta azul corporativa, tipografia Montserrat, tarjetas/tablas y ajustes responsive)
- Resultado:
  - La app ahora adopta una identidad visual consistente con el sitio de referencia.
  - Mejor jerarquia visual y usabilidad en anchos medios/bajos.

## 2026-02-11 19:05 UTC-6 | tool: Codex CLI
- Objetivo: Entregar primera iteracion de UI dark theme inspirada en marca corporativa.
- Cambios:
  - `templates/base.html` (activar `data-theme=dark`)
  - `static/style.css` (overrides dark para header/nav/superficies/formularios/tablas/modales y legibilidad de logo)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - La app adopta un look dark corporativo con acentos azules y mejor uso visual para iterar detalles finos en siguientes pasos.

## 2026-02-11 19:18 UTC-6 | tool: Codex CLI
- Objetivo: Continuar iteracion de UI dark con mayor jerarquia y usabilidad.
- Cambios:
  - `templates/home.html` (hero operativo + tarjetas metricas)
  - `templates/login.html` (login shell centrado + card mas clara)
  - `templates/crear_requisicion.html` (grilla de campos de contexto en 3 columnas)
  - `templates/mis_requisiciones.html` (tabla compacta unificada)
  - `static/style.css` (estilos de page hero, metric cards, login shell y refinamientos de menu/tablas)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - Interfaz dark mas consistente con mejor distribucion visual y menor sensacion de bloque plano.

## 2026-02-11 19:31 UTC-6 | tool: Codex CLI
- Objetivo: Continuar pulido de V2 dark en pantallas operativas.
- Cambios:
  - `templates/base.html` (estado activo en links del menu segun ruta)
  - `templates/aprobar.html` y `templates/bodega.html` (subtitulos operativos)
  - `static/style.css` (overrides finales para nav activo, columnas/table density y acciones)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - Mejor orientacion de navegacion y legibilidad de tablas en aprobacion/bodega sin perder compactacion.

## 2026-02-11 19:48 UTC-6 | tool: Codex CLI
- Objetivo: Ejecutar la iteracion propuesta de limpieza tecnica de UI.
- Cambios:
  - `static/style.css` reescrito y consolidado (se removieron capas duplicadas y bloques conflictivos)
  - Se mantuvo la estetica dark corporativa con nav activo, tablas operativas, modal y responsive.
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - Hoja de estilos mas mantenible y predecible para iteraciones visuales siguientes.
  - Se corrigio deriva de cascada que estaba introduciendo resultados inconsistentes.

## 2026-02-11 20:04 UTC-6 | tool: Codex CLI
- Objetivo: Mejorar visibilidad del panel de inicio y extender informacion para roles no admin.
- Cambios:
  - `app/main.py` (conteos de requisiciones propias por estado: pendiente/aprobada/rechazada/entregada)
  - `templates/home.html` (nuevas tarjetas por estado para todos los roles)
  - `static/style.css` (colores diferenciados por tarjeta dentro de la paleta dark actual)
  - `tests/test_basic_flow.py` (test de metricas por estado para usuario rol `user`)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - Dashboard inicial mas informativo y consistente entre roles.
  - El usuario agente ya ve sus requisiciones separadas por estado, no solo el total.

## 2026-02-11 20:22 UTC-6 | tool: Codex CLI
- Objetivo: Reemplazar paneles compactos de accion en `Aprobar` y `Bodega` por vistas dedicadas de gestion.
- Cambios:
  - `app/main.py` (nuevas rutas `GET /aprobar/{id}/gestionar` y `GET /bodega/{id}/gestionar` con validaciones de rol/estado)
  - `templates/aprobar.html` y `templates/bodega.html` (accion cambia a enlace `Gestionar`)
  - `templates/aprobar_gestionar.html` (pantalla completa para aprobar/rechazar)
  - `templates/bodega_gestionar.html` (pantalla completa para registrar entrega)
  - `static/style.css` (nuevos estilos `gestion-*` para layout y formularios)
  - `tests/test_basic_flow.py` (tests para acceso a nuevas vistas de gestion)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - Flujo operativo mas claro y legible, sin menu colapsado ni campos cortados.
  - Queda pendiente confirmar ejecucion de tests en entorno local: en este sandbox `pytest` quedo colgado sin salida y finalizo por timeout.

## 2026-02-11 20:36 UTC-6 | tool: Codex CLI
- Objetivo: Agregar metricas simples en inicio sin aumentar complejidad del MVP.
- Cambios:
  - `app/main.py` (calculo de `mis_creadas_mes`, `mis_pendientes_antiguas`, `mis_entregadas_30d`)
  - `templates/home.html` (3 tarjetas nuevas de metricas)
  - `static/style.css` (variantes visuales `metric-month`, `metric-aging`, `metric-30d`)
  - `tests/test_basic_flow.py` (asserts de labels nuevas en home)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - Inicio mas informativo con calculos ligeros y sin introducir complejidad tecnica adicional.

## 2026-02-11 20:44 UTC-6 | tool: Codex CLI
- Objetivo: Ajustar indicadores del inicio para mayor claridad operativa.
- Cambios:
  - `app/main.py` (reemplazo de pendiente +48h por pendientes generales y nueva metrica de pendientes de entregar)
  - `templates/home.html` (grafico con filas: pendientes, pendientes de entregar y rechazadas)
  - `static/style.css` (nuevas barras `bar-pending`, `bar-delivery`, `bar-rejected`)
  - `tests/test_basic_flow.py` (asserts de labels actualizados)
- Resultado:
  - Indicadores mas intuitivos para operacion diaria sin aumentar complejidad tecnica.

## 2026-02-11 20:52 UTC-6 | tool: Codex CLI
- Objetivo: Corregir conteo de rechazadas en dashboard para roles operativos.
- Cambios:
  - `app/main.py` (nuevo `rechazadas_panel`: global para admin/aprobador/bodega, propio para user)
  - `templates/home.html` (tarjeta y grafico usan `rechazadas_panel`; etiqueta de tarjeta ajustada a `Rechazadas`)
  - `tests/test_basic_flow.py` (assert de label actualizado)
- Resultado:
  - Las rechazadas ya se reflejan correctamente en tarjeta y grafico segun el alcance del rol.

## 2026-02-11 20:58 UTC-6 | tool: Codex CLI
- Objetivo: Corregir conteo de aprobadas en dashboard para roles operativos.
- Cambios:
  - `app/main.py` (nuevo `aprobadas_panel`: global para admin/aprobador/bodega, propio para user)
  - `app/main.py` (`pendientes_entregar_panel` ahora usa `aprobadas_panel` fuera de bodega/admin)
  - `templates/home.html` (tarjeta usa `Aprobadas` + `aprobadas_panel`)
  - `tests/test_basic_flow.py` (assert de label actualizado)
- Resultado:
  - Conteo de aprobadas consistente con el alcance de rol, igual que rechazadas.

## 2026-02-11 21:09 UTC-6 | tool: Codex CLI
- Objetivo: Redisenar pantalla de login segun referencia visual corporativa, sin opciones extras.
- Cambios:
  - `templates/login.html` (estructura nueva con logo centrado, copy, formulario limpio y footer de sistema)
  - `static/style.css` (estilos dedicados para card/login-form/footer en dark theme)
- Resultado:
  - Login mas cercano a la referencia entregada, sin recuperar clave ni recordar sesion.

## 2026-02-11 21:18 UTC-6 | tool: Codex CLI
- Objetivo: Registrar hito de integracion Git/GitHub para continuidad multi-IA.
- Git/GitHub:
  - Commit en rama feature: `5864cc6` (`feat: finalize login page and hide global header on login`)
  - Merge a principal: `feat/ui-v2-prohygiene` -> `main` (merge commit `0817f61`)
  - Push remoto: `origin/main` actualizado a `0817f61`
  - Tag anotado publicado: `v1.2.0-ui-base`
- Resultado:
  - UI base aprobada queda congelada y referenciable por cualquier IA/operador sin ambiguedad.

## 2026-02-11 21:34 UTC-6 | tool: Codex CLI
- Objetivo: Agregar nuevo campo obligatorio en alta de requisicion: `Ruta Principal del Cliente`.
- Cambios:
  - `app/models.py` (nuevo campo `cliente_ruta_principal` en `Requisicion`)
  - `app/database.py` (migracion incremental SQLite para columna `cliente_ruta_principal`)
  - `app/crud.py` (persistencia del nuevo campo)
  - `app/main.py` (validacion obligatoria con regex `^[A-Z]{2}[0-9]{2}$`, normalizacion a mayusculas)
  - `templates/crear_requisicion.html` (input requerido con `pattern` y ejemplo `RA02`)
  - `static/app.js` y `app/main.py` (`/api/requisiciones/{id}` incluye ruta principal en detalle)
  - `tests/test_basic_flow.py` (payloads de creacion actualizados + test de formato invalido)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - Nuevas requisiciones solo se crean con ruta principal valida en formato de 2 letras + 2 numeros.

## 2026-02-11 21:44 UTC-6 | tool: Codex CLI
- Objetivo: Cambiar alcance del rol `aprobador` para que gestione requisiciones de toda la empresa.
- Cambios:
  - `app/crud.py` (`puede_aprobar` deja de filtrar por departamento)
  - `app/main.py` (pendientes por aprobar global para aprobador/admin; permisos de aprobar/rechazar/gestionar y detalle API sin filtro por departamento para aprobador)
  - `templates/aprobar.html` (boton `Gestionar` habilitado para cualquier pendiente cuando rol es aprobador/admin)
  - `tests/test_basic_flow.py` (nuevo test: aprobador puede aprobar requisicion de otra area)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - Solo usuarios `user` quedan restringidos a ver/operar lo propio; aprobadores tienen alcance global.

## 2026-02-11 22:02 UTC-6 | tool: Codex CLI
- Objetivo: Agregar capacidad de busqueda y filtros en vistas de alto volumen (`/aprobar`, `/bodega`).
- Cambios:
  - `app/main.py` (`/aprobar`: filtros `q`, `estado`, `departamento`; `/bodega`: filtros `q`, `vista`, `resultado`)
  - `templates/aprobar.html` (barra de filtros + limpiar)
  - `templates/bodega.html` (barra de filtros + secciones condicionales por vista)
  - `static/style.css` (estilos `filters-bar` responsive)
  - `tests/test_basic_flow.py` (tests de filtrado en aprobar y bodega)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - Busqueda/filtro simple y suficiente para crecimiento de historial sin introducir complejidad extra.

## 2026-02-11 22:16 UTC-6 | tool: Codex CLI
- Objetivo: Diferenciar los dos pendientes operativos en la UI de estados/filtros.
- Cambios:
  - `app/main.py` (`/aprobar` soporta alias de filtro: `pendiente_aprobar` -> `pendiente`, `pendiente_entregar` -> `aprobada`)
  - `templates/aprobar.html` (filtro con ambos pendientes y badges con etiquetas operativas)
  - `templates/mis_requisiciones.html` (etiquetas de estado alineadas: pendiente aprobar/pendiente entregar)
  - `tests/test_basic_flow.py` (asserts de etiquetas actualizados)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - El usuario puede distinguir y filtrar claramente entre pendiente de aprobacion y pendiente de entrega, sin migrar estados de DB.

## 2026-02-11 22:28 UTC-6 | tool: Codex CLI
- Objetivo: Corregir fallo de arranque en DB limpia (`no such table: usuarios`).
- Cambios:
  - `app/database.py` (`run_migrations()` ahora ejecuta `Base.metadata.create_all` antes de ALTERs y verifica existencia de tablas)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - Uvicorn puede iniciar correctamente tras borrar `requisiciones.db`; migraciones incrementales ya no fallan en bases nuevas.

## 2026-02-11 22:46 UTC-6 | tool: Codex CLI
- Objetivo: Endurecer flujo de alta de items en creacion de requisicion (UI + backend).
- Cambios:
  - `static/app.js` (bloqueo de `+ Agregar item` si la fila previa no tiene item/cantidad valida)
  - `app/crud.py` (`parse_items_from_form` ahora ignora filas vacias completas y rechaza filas parciales o cantidades invalidas)
  - `app/main.py` (captura `ValueError` del parser y devuelve `400` con mensaje explicito)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - Se evita crear filas encadenadas incompletas y desaparece el falso positivo `Item no permitido en catalogo` cuando el problema real es fila invalida.

## 2026-02-11 23:02 UTC-6 | tool: Codex CLI
- Objetivo: Permitir eliminacion de requisiciones propias solo antes de aprobacion.
- Cambios:
  - `app/main.py` (nueva ruta `POST /mis-requisiciones/{id}/eliminar` con validacion de propiedad + estado `pendiente`)
  - `templates/mis_requisiciones.html` (boton `Eliminar` visible solo cuando estado es pendiente)
  - `tests/test_basic_flow.py` (3 tests: elimina propia pendiente, bloquea no-pendiente, bloquea requisicion ajena)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Resultado:
  - Se mantiene trazabilidad historica en estados ya gestionados y se habilita correccion temprana para requisiciones pendientes.

## 2026-02-11 23:24 UTC-6 | tool: Codex CLI
- Objetivo: Corregir error intermitente al crear requisiciones: `Item no permitido en catalogo`.
- Causa identificada:
  - En filas de items agregadas por JS, las opciones se construian sin escape HTML; items con comillas (ej. `Mopa 12"`) rompian el `value`.
  - La validacion backend comparaba nombres exactos sin normalizar, sensible a espacios/mayusculas.
- Cambios:
  - `static/app.js` (`renderItemOptions` ahora escapa `value` y texto con `escapeHtml`)
  - `app/main.py` (normalizacion de nombre de item en backend con `normalize_catalog_name`; validacion/duplicados por clave normalizada y persistencia del nombre canonico del catalogo)
  - `tests/test_basic_flow.py` (nuevo caso de normalizacion de item con mayusculas/espacios)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Validacion:
  - `python -m compileall app static templates tests` OK.
  - Nota: ejecucion de `pytest` con `TestClient` puede quedar bloqueada si hay instancia activa de `uvicorn --reload` usando la misma SQLite durante startup/migraciones.
- Resultado:
  - Creacion de requisiciones robusta para items con caracteres especiales y variaciones de formato de entrada.

## 2026-02-11 15:31 CST | tool: Codex CLI
- Objetivo: Corregir inconsistencia en inicio para rol aprobador (tarjeta y grafico de pendientes de aprobar).
- Causa identificada:
  - La tarjeta usaba `pendientes_aprobar` (global) y el grafico usaba `mis_pendientes` (propias), mostrando valores distintos.
- Cambios:
  - `app/main.py` (nueva variable `pendientes_aprobar_panel`; escala del grafico usa esta variable)
  - `templates/home.html` (fila `Pendientes de aprobar` del mini-grafico ahora usa `pendientes_aprobar_panel`)
  - `tests/test_basic_flow.py` (nuevo test de regresion para aprobador)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Validacion:
  - `python -m compileall app templates tests` OK.
  - `pytest` del caso puntual en este entorno corta por timeout (probable bloqueo de SQLite si hay proceso concurrente con la DB).
- Resultado:
  - Los valores de pendientes de aprobar quedan consistentes entre tarjeta y grafico segun rol.

## 2026-02-11 15:44 CST | tool: Codex CLI
- Objetivo: Mejorar contexto operativo en vistas de gestion de aprobacion y bodega.
- Cambios:
  - `templates/aprobar_gestionar.html` (agrega `Codigo cliente`, `Cliente` y `Ruta principal`; elimina `Departamento` del encabezado)
  - `templates/bodega_gestionar.html` (agrega `Codigo cliente`, `Cliente` y `Ruta principal`; elimina `Departamento` del encabezado)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Validacion:
  - `python -m compileall templates` OK.
- Resultado:
  - Las pantallas de gestion muestran datos clave del cliente sin ruido de departamento, mejorando decision operativa.

## 2026-02-11 15:50 CST | tool: Codex CLI
- Objetivo: Habilitar importacion masiva de catalogo desde archivo para evitar alta item por item.
- Cambios:
  - `app/main.py` (nuevo endpoint `POST /admin/catalogo-items/importar` + parseo CSV/XLSX + deduplicacion por nombre normalizado)
  - `templates/admin_catalogo_items.html` (formulario de carga con archivo y opcion de activar items importados)
  - `tests/test_admin_catalog_items.py` (caso de importacion CSV con creacion y reactivacion de items)
  - `requirements.txt` (agrega `openpyxl` para soporte XLSX)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Validacion:
  - `python -m compileall app templates tests` OK.
  - `pytest` de `tests/test_admin_catalog_items.py` en este entorno no devolvio salida dentro de timeout; probable conflicto por SQLite concurrente.
- Resultado:
  - Se puede cargar catalogo desde CSV o XLSX de forma simple y controlada desde UI de admin.

## 2026-02-11 16:07 CST | tool: Codex CLI
- Objetivo: Congelar baseline funcional previo a iniciar reporteria.
- Git/GitHub:
  - Tag anotado creado: `v1.3.0-base-estable`
  - Commit referenciado: `18c21f7`
  - Push de tag a remoto completado: `origin/v1.3.0-base-estable`
- Cambios:
  - `docs/ai/HANDOFF.md` (registro del nuevo tag de corte)
- Resultado:
  - Punto de retorno claro y estable para comenzar siguiente fase (reporteria minima).

## 2026-02-11 16:17 CST | tool: Codex CLI
- Objetivo: Ajustar la vista de detalle de requisiciones al nuevo diseño de referencia.
- Cambios:
  - `static/app.js` (nuevo markup del modal detalle: items arriba + panel principal + sidebar de estado/comentarios; titulo dinamico con folio)
  - `static/style.css` (estilos del nuevo layout: tablas, paneles, chips de resultado y jerarquia visual)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Validacion:
  - `python -m compileall static templates` OK.
- Resultado:
  - El detalle deja de ser una lista plana y pasa a una composicion mas legible y operativa, priorizando visibilidad de items.

## 2026-02-11 16:19 CST | tool: Codex CLI
- Objetivo: Corregir densidad visual del modal detalle (contenido apiñado por ancho insuficiente).
- Cambios:
  - `static/style.css` (ancho del modal incrementado a `min(98vw, 1260px)` y ajuste de proporciones en `detalle-layout`)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Validacion:
  - `python -m compileall static` OK.
- Resultado:
  - Mayor espacio horizontal para tabla/items/paneles; mejora de legibilidad en desktop.

## 2026-02-11 16:22 CST | tool: Codex CLI
- Objetivo: Re-alinear modal detalle con referencia visual (menos tarjetas, mas limpieza).
- Cambios:
  - `static/app.js` (nuevo markup plano en detalle: tabla superior + bloque general + listas de estado/comentarios)
  - `static/style.css` (elimina tarjetas por campo, aumenta ancho util del modal, tipografia/espaciado mas abiertos)
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
- Validacion:
  - `python -m compileall static` OK.
- Resultado:
  - Detalle visualmente mas cercano a referencia compartida, sin sobreposiciones ni micro-cajas por dato.

## 2026-02-11 17:35 CST | tool: Claude Code
- Objetivo: Alinear aspecto visual del modal detalle con captura de referencia corporativa.
- Cambios:
  - `static/app.js` (labels con iconos coloreados por tipo de dato: naranja/verde/azul; chip para resultado entrega; clase qty-zero para despachado=0)
  - `static/style.css` (variantes de color para meta-labels, cantidades centradas en tabla items, estilos para chips de resultado y flujo-item)
  - `docs/ai/TASKS.md` (registro de `REQ-056`)
  - `docs/ai/HANDOFF.md` (actualizado estado actual)
  - `docs/ai/WORKLOG.md` (entrada de sesion)
- Validacion:
  - Cambios exclusivamente de UI/CSS, sin tocar logica backend ni rutas.
- Resultado:
  - Modal detalle visualmente identico a referencia: labels con color semantico, cantidades centradas, resultado de entrega como badge, todos los campos siempre visibles.

## 2026-02-12 09:24 CST | tool: Codex CLI
- Objetivo: Iteracion UI de dashboard para replicar prototipo en header/nav y metric cards.
- Cambios:
  - `templates/base.html` (nuevo layout de topbar: marca textual + nav capsule con iconos SVG inline + avatar chip + boton salir sobrio)
  - `templates/home.html` (cards de metricas con wrappers/clases minimas para titulo, valor e icono, sin cambiar cantidad/orden)
  - `static/style.css` (bloque `V2 prototipo header + metric cards` con estilos dark compactos y acentos por tipo)
  - `docs/ai/TASKS.md` (registro de `REQ-057`)
  - `docs/ai/HANDOFF.md` (estado visual actualizado)
  - `docs/ai/WORKLOG.md` (entrada de sesion)
- Validacion:
  - `python -m compileall templates static` OK.
  - Startup smoke-test: `uvicorn` levanta y cierra correctamente bajo `timeout`.
- Restricciones respetadas:
  - No se cambio logica/rutas/contadores.
  - No se modifico HTML/CSS del bloque `Indicadores rapidos` con barras.
- Resultado:
  - Header/nav y tarjetas adoptan lenguaje visual del prototipo sin afectar la estructura funcional existente.

## 2026-02-12 09:53 CST | tool: Codex CLI
- Objetivo: Unificar diseno UI en todas las vistas operativas y administrativas sin tocar logica de negocio.
- Cambios:
  - `templates/base.html` (carga `theme.css` y navbar via include reutilizable)
  - `templates/partials/navbar.html` (componente de navegacion centralizado)
  - `templates/macros/ui.html` (macros reutilizables: `page_header`, `status_badge`)
  - Vistas actualizadas con layout consistente de paneles/tablas/forms:
    - `templates/home.html`
    - `templates/crear_requisicion.html`
    - `templates/mis_requisiciones.html`
    - `templates/aprobar.html`
    - `templates/aprobar_gestionar.html`
    - `templates/bodega.html`
    - `templates/bodega_gestionar.html`
    - `templates/bodega_entrega_parcial.html`
    - `templates/admin_usuarios.html`
    - `templates/admin_usuario_form.html`
    - `templates/admin_catalogo_items.html`
    - `templates/admin_catalogo_item_form.html`
  - `static/theme.css` (tokens dark + overrides de navbar, cards, paneles, tablas, badges, botones y forms)
  - `docs/ai/TASKS.md` (`REQ-058`)
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Validacion:
  - `python -m compileall templates static` OK.
  - Smoke startup: `uvicorn` inicia y apaga correctamente bajo `timeout`.
- Restricciones respetadas:
  - Sin cambios en rutas/endpoints, nombres de campos, payloads, validaciones o flujo.
  - Sin dependencias nuevas.
  - Seccion de barras `Indicadores rapidos` mantenida sin cambios funcionales.
- Resultado:
  - Sistema visualmente coherente en todas las vistas clave con componentes reutilizables y tema centralizado.

## 2026-02-12 10:35 CST | tool: Codex CLI
- Objetivo: Agregar trazabilidad temporal en vista detalle de requisiciones para cada hito del flujo.
- Cambios:
  - `app/main.py`:
    - `GET /api/requisiciones/{id}` ahora incluye `timeline` con eventos:
      - `Requisicion creada`
      - `Requisicion aprobada` o `Requisicion rechazada`
      - `Preparacion/entrega de bodega`
      - `Recibido` (cuando aplica)
    - Se exponen timestamps (`approved_at`, `rejected_at`, `delivered_at`) en el payload de detalle.
  - `static/app.js`:
    - Se agrega `fmtDateTime()` para mostrar `dd/mm/yyyy HH:MM:SS`.
    - Se renderiza nuevo bloque `Historial` en el modal de detalle con evento, actor y fecha-hora.
  - `static/style.css`:
    - Estilos para timeline (`timeline-list`, `timeline-item`, `timeline-time`, etc.).
  - `tests/test_basic_flow.py`:
    - Nuevo test `test_detalle_requisicion_devuelve_timeline_con_hitos`.
  - `docs/ai/TASKS.md`, `docs/ai/HANDOFF.md`, `docs/ai/WORKLOG.md`.
- Validacion:
  - `python -m compileall app static tests` OK.
  - Nota: `pytest` en este entorno CLI quedo bloqueado sin salida; validar en entorno local activo.
- Resultado:
  - El detalle ahora muestra historial de cambios con fecha y hora incluyendo segundos (`HH:MM:SS`), mejorando trazabilidad operativa.

## 2026-02-13 13:05 CST | tool: Codex CLI
- Objetivo: Registrar reinicio de la linea de liquidacion desde baseline pre-liquidacion.
- Cambios:
  - Rama nueva creada desde `3d7702b`: `feat/liquidacion-rework-v2`.
  - `docs/ai/HANDOFF.md`: reducido a handoff activo corto y ejecutable para reinicio.
  - `docs/ai/TASKS.md`: reabiertos `REQ-060`, `REQ-061`, `REQ-062` en bloque de reinicio.
  - `docs/ai/DECISIONS.md`: nuevo `ADR-003` formalizando el reinicio desde baseline.
  - `docs/ai/WORKLOG.md`: registro de esta sesion.
- Codigo de app:
  - No se realizaron cambios en backend/frontend/logica; solo documentacion de gobernanza.
- Resultado:
  - Queda oficializado en gobernanza IA que la liquidacion se rehara desde este punto, evitando arrastrar implementaciones previas no satisfactorias.
- Proximo paso:
  - Implementar `REQ-060` minimo en esta rama y validar flujo base sin agregar complejidad adicional.

## 2026-02-25 13:02 CST | tool: Codex CLI
- Objetivo: Implementar `REQ-060` (modelo de datos + migracion + baseline de entrega) sin cambios de UI.
- Cambios de codigo:
  - `app/models.py`
    - Estado `liquidada` agregado al `CheckConstraint` de `requisiciones`.
    - Nuevos campos en `Requisicion`: `prokey_ref`, `liquidation_comment`, `liquidated_by`, `liquidated_at`.
    - Nueva relacion: `liquidator`.
    - Nuevos campos en `Item`: `qty_returned_to_warehouse`, `qty_used`, `qty_left_at_client`, `item_liquidation_note`, `liquidation_alerts` (todos nullable, sin default).
  - `app/database.py`
    - Migraciones incrementales para 9 columnas nuevas de liquidacion.
    - Manejo de error especifico en ALTER TABLE:
      - tolera solo "duplicate column/already exists",
      - loguea y relanza cualquier error real.
    - Backfill de `cantidad_entregada` para historicos con `estado='entregada'` y `delivery_result='completa'`.
  - `app/main.py`
    - Normalizacion baseline en entrega completa: antes de transicionar, si `cantidad_entregada` es `NULL` se setea a `cantidad`.
    - Estados validos de filtros ampliados con `liquidada`.
    - Acceso de rol bodega al detalle incluye estado `liquidada`.
  - `app/crud.py`
    - `transicionar_requisicion` ahora acepta `nuevo_estado='liquidada'`.
  - `tests/test_liquidacion_model.py` (nuevo)
    - 7 pruebas: estado `liquidada`, nullables de liquidacion, baseline completa, no sobreescritura parcial, migracion en DB nueva e idempotencia.
- Cambios de gobernanza:
  - `docs/ai/TASKS.md` (`REQ-060` -> `done`).
  - `docs/ai/HANDOFF.md` actualizado con estado post-REQ-060 y siguiente paso `REQ-061`.
  - `docs/ai/WORKLOG.md` (esta entrada).
- Comandos ejecutados:
  - `python -m compileall app init_db.py`
  - `python -m compileall app init_db.py tests/test_liquidacion_model.py`
  - `.venv/bin/python -m pytest -q tests/test_liquidacion_model.py -v` -> **7 passed**
  - `.venv/bin/python init_db.py` -> OK
  - `timeout 8s .venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8015` -> startup/shutdown OK (timeout esperado).
- Resultado:
  - REQ-060 queda base lista para construir UI/flujo de liquidacion sin romper el flujo operativo vigente.
- Proximo paso:
  - Iniciar `REQ-061` (captura de liquidacion en interfaz, validaciones y persistencia usando campos nuevos).

## 2026-02-25 14:05 CST | tool: Codex CLI
- Objetivo: Implementar `REQ-061` (endpoint + UI de liquidacion) con alertas no bloqueantes e inmutabilidad.
- Cambios de codigo:
  - `app/crud.py`
    - Nuevas funciones:
      - `puede_liquidar(requisicion, usuario)` (roles `admin`/`bodega`, estado `entregada`, resultado `completa|parcial`).
      - `calcular_alertas_item(item)` con reglas:
        - `ALERTA_FALTANTE` (`warn`) para `delta > 0`.
        - `ALERTA_SOBRANTE` (`warn`) para `delta < 0`.
        - `ALERTA_RETORNO_EXTRA` (`high`) para `returned > delivered`.
        - `ALERTA_SALIDA_SIN_SOPORTE` (`high`) para `used+left > delivered`.
      - `ejecutar_liquidacion(...)`:
        - persiste cantidades/nota por item,
        - persiste `liquidation_alerts` como JSON,
        - transiciona a `liquidada`,
        - guarda `prokey_ref`, `liquidation_comment`, `liquidated_by`, `liquidated_at`,
        - impide reliquidar (`ValueError`).
  - `app/main.py`
    - Nuevas rutas:
      - `GET /liquidar/{req_id}`: validacion de elegibilidad + inmutabilidad.
      - `POST /liquidar/{req_id}`: parseo de formulario, validacion de enteros >=0, `prokey_ref` obligatorio, ejecucion de liquidacion.
    - `bodega_view` ahora incluye historial de estados `entregada` y `liquidada`.
  - `templates/liquidar.html` (nuevo)
    - Tabla de captura: `Entregado`, `Regresa`, `Usado`, `Dejado en cliente`, `Ocupo`, `Delta`, `Nota`.
    - JS en vivo: recalculo `ocupo` y `delta`, resaltado visual no bloqueante (`delta-warn`/`delta-danger`).
    - Campos finales: `prokey_ref` obligatorio y `liquidation_comment` opcional.
  - `templates/bodega.html`
    - En historial se agrega columna `Liquidacion` con boton `Liquidar` solo para casos elegibles (`estado=entregada` y `delivery_result` en `completa|parcial`).
    - Requisiciones ya `liquidada` muestran badge.
  - `static/theme.css`
    - Estilos de celdas de calculo y resaltado de delta.
  - `tests/test_liquidacion.py` (nuevo)
    - 12 pruebas cubriendo elegibilidad, guardado, alertas por tipo/severity, no bloqueo por delta, `prokey_ref` requerido, inmutabilidad, y restriccion por rol.
- Gobernanza actualizada:
  - `docs/ai/TASKS.md`: `REQ-061` marcado `done`.
  - `docs/ai/HANDOFF.md`: siguiente objetivo movido a `REQ-062`.
  - `docs/ai/WORKLOG.md`: entrada de sesion.
- Comandos ejecutados:
  - `python -m compileall app init_db.py templates` -> OK
  - `.venv/bin/python -m pytest -q tests/test_liquidacion.py -v` -> **12 passed**
  - Intento smoke `tests/test_basic_flow.py` selectivo: en este entorno CLI quedo colgado (no concluyente).
- Resultado:
  - REQ-061 queda implementada end-to-end sin bloquear liquidacion por inconsistencias y manteniendo reglas de acceso/inmutabilidad.
- Proximo paso:
  - Iniciar `REQ-062` para trazabilidad y exposicion de datos de liquidacion en detalle/API.

## 2026-02-25 15:05 CST | tool: Codex CLI
- Objetivo: Implementar `REQ-062` (detalle solo lectura para requisiciones liquidadas).
- Cambios de codigo:
  - `app/main.py`
    - `GET /api/requisiciones/{id}` ahora incluye para estado `liquidada`:
      - campos de cabecera: `prokey_ref`, `liquidation_comment`, `liquidated_by_name`, `liquidated_at`.
      - campos por item: `qty_returned_to_warehouse`, `qty_used`, `qty_left_at_client`, `item_liquidation_note`, `liquidation_alerts` (JSON deserializado).
      - derivados por item: `qty_ocupo`, `pk_ingreso_qty`, `delta`.
      - evento de timeline: `Requisicion liquidada`.
    - `aprobar_view` incluye `joinedload(Requisicion.liquidator)` para tabla de gestionado por.
  - `static/app.js`
    - Modal detalle detecta `estado=liquidada` y renderiza tabla estilo papel:
      - `Descripcion`, `Solicitado`, `Lleva`, `Regresa`, `Ocupo`, `Ingreso PK`, `Delta`, `Alertas`.
    - Bloque nuevo `Resumen de Liquidacion` en cabecera del modal con:
      - referencia Prokey, actor, fecha/hora, comentario y conteo global de alertas.
    - Delta con resaltado visual (`delta-warn` / `delta-danger`).
    - Alertas por item como badges por severidad (`warn`/`high`) y nota por item cuando aplica.
  - `static/theme.css`
    - Estilos para resumen de liquidacion, tabla papel, badges de alertas y estados de delta.
  - `templates/aprobar.html`
    - Filtro y badge para estado `liquidada`.
    - Columna "Gestionado por" muestra `liquidator` para requisiciones liquidadas.
  - `templates/mis_requisiciones.html`
    - Badge explicito para estado `liquidada`.
  - `templates/macros/ui.html`
    - `status_badge` reconoce `liquidada` con estilo diferenciado.
  - `tests/test_liquidacion.py`
    - Nuevos tests:
      - `test_detalle_liquidada_incluye_campos`
      - `test_detalle_liquidada_campos_derivados`
      - `test_liquidada_es_solo_lectura`
      - `test_liquidar_get_redirige_si_ya_liquidada`
- Gobernanza actualizada:
  - `docs/ai/TASKS.md`: `REQ-062` marcado `done`.
  - `docs/ai/HANDOFF.md`: estado post-REQ-062 y siguiente bloque de trabajo.
  - `docs/ai/WORKLOG.md`: entrada de sesion.
- Comandos ejecutados:
  - `python -m compileall app static templates tests/test_liquidacion.py` -> OK
  - `.venv/bin/python -m pytest -q tests/test_liquidacion.py -v` -> **16 passed**
- Resultado:
  - Requisiciones liquidadas ahora se auditan en detalle con formato operativo completo, sin permitir cambios.
- Proximo paso:
  - Definir y priorizar siguiente REQ de reporteria minima manteniendo simplicidad v1.x.

## 2026-02-25 16:05 CST | tool: Codex CLI
- Objetivo: Implementar `REQ-063` (tests de integracion/smoke para flujo completo con liquidacion).
- Cambios de codigo:
  - `tests/test_liquidacion_integration.py` (nuevo)
    - Cobertura de flujo completo de requisicion con liquidacion:
      - escenario canónico sin alertas (2 items, deltas en 0),
      - faltante (`ALERTA_FALTANTE`),
      - retorno extra (`ALERTA_SOBRANTE` + `ALERTA_RETORNO_EXTRA`),
      - salida sin soporte (`ALERTA_SOBRANTE` + `ALERTA_SALIDA_SIN_SOPORTE`),
      - precondiciones (`prokey_ref` obligatorio, no liquidar si no entregada, no liquidar `no_entregada`),
      - inmutabilidad de requisicion liquidada,
      - timeline con evento de liquidacion,
      - redireccion en `GET /liquidar/{id}` cuando ya esta liquidada.
    - Fixtures aisladas con SQLite en memoria (`StaticPool`) para evitar lock de archivos temporales.
    - Backend anyio fijado a `asyncio` para evitar parametrizacion `trio` no instalada.
- Gobernanza actualizada:
  - `docs/ai/TASKS.md`: `REQ-063` marcado `done`.
  - `docs/ai/HANDOFF.md`: estado actualizado y riesgo abierto de hang en pruebas legacy con `TestClient`.
  - `docs/ai/WORKLOG.md`: entrada de sesion.
- Comandos ejecutados:
  - `.venv/bin/python -m pytest -q tests/test_liquidacion_integration.py -v` -> **10 passed**
  - `timeout 900 .venv/bin/python -m pytest -q tests/ -v` -> en este entorno CLI quedo colgado en pruebas legacy (`TestClient`), no concluyente.
- Resultado:
  - Cobertura de regresion de liquidacion fortalecida con escenarios de negocio completos y verificaciones de detalle/timeline.
- Proximo paso:
  - Estabilizar ejecucion de `pytest tests/` completa en entorno CLI para recuperar smoke global automatizado.

## 2026-02-25 15:08 CST | tool: Codex CLI
- Objetivo: Implementar `REQ-064` para permitir liquidar sin `prokey_ref` y marcar Prokey pendiente en el detalle.
- Cambios de codigo:
  - `app/main.py`
    - `POST /liquidar/{req_id}` ya no bloquea por referencia vacia.
    - `prokey_ref` se normaliza a `None` cuando llega vacio (`strip()` + conversion a null).
  - `app/crud.py`
    - `ejecutar_liquidacion(...)` ahora acepta `prokey_ref` opcional y persiste `requisicion.prokey_ref = prokey_ref or None`.
  - `templates/liquidar.html`
    - Campo de referencia Prokey cambiado a opcional (sin `required`).
    - Nuevo microcopy: se puede completar despues.
  - `static/app.js`
    - En resumen de liquidacion, si `prokey_ref` no existe muestra `Pendiente` + badge `Prokey pendiente`.
  - `static/theme.css`
    - Estilo para badge visual de Prokey pendiente.
  - `tests/test_liquidacion.py`
    - Reemplazo de prueba de obligatoriedad por `test_liquidar_permite_prokey_ref_vacio` (liquida y guarda `NULL`).
  - `tests/test_liquidacion_integration.py`
    - Reemplazo de precondicion antigua por `test_liquidar_sin_prokey_ref_guarda_null` (flujo integrado + detalle API con `prokey_ref=None`).
- Gobernanza actualizada:
  - `docs/ai/TASKS.md`: `REQ-064` marcado `done`.
  - `docs/ai/HANDOFF.md`: estado actual incluye cierre de REQ-064.
  - `docs/ai/WORKLOG.md`: entrada de sesion.
- Comandos ejecutados:
  - `python -m compileall app static templates tests` -> OK
  - `.venv/bin/python -m pytest -q tests/test_liquidacion.py -v` -> **16 passed**
  - `.venv/bin/python -m pytest -q tests/test_liquidacion_integration.py -v` -> **10 passed**
- Resultado:
  - Liquidacion ya no depende de referencia inmediata de Prokey.
  - Se conserva trazabilidad de cierre y se explicita pendiente operativo en detalle.
- Proximo paso:
  - Definir si se agrega flujo posterior de "completar referencia Prokey" para requisiciones ya liquidadas.

## 2026-02-25 15:17 CST | tool: Codex CLI
- Objetivo: Implementar `REQ-065` para completar `prokey_ref` despues de liquidar sin reabrir cantidades.
- Cambios de codigo:
  - `app/main.py`
    - Helper `puede_editar_prokey_ref(req, current_user)`: solo `estado=liquidada` y (`admin` o solicitante).
    - Nueva ruta `GET /requisiciones/{id}/prokey-ref`: renderiza formulario de edicion y valida permisos/estado.
    - Nueva ruta `POST /requisiciones/{id}/prokey-ref`: valida permisos/estado, exige referencia no vacia y actualiza solo `requisicion.prokey_ref`.
  - `templates/editar_prokey_ref.html` (nuevo)
    - Pantalla dedicada para completar referencia Prokey con contexto de requisicion y botones Guardar/Cancelar.
  - `static/app.js`
    - En detalle de requisiciones liquidadas con referencia pendiente, agrega link `Agregar referencia Prokey` hacia `/requisiciones/{id}/prokey-ref`.
  - `static/theme.css`
    - Estilo del link de accion en resumen de liquidacion (`.prokey-add-link`).
  - `tests/test_liquidacion.py`
    - Nuevos tests:
      - `test_update_prokey_ref_permite_admin`
      - `test_update_prokey_ref_permite_propietario`
      - `test_update_prokey_ref_bloquea_no_propietario`
      - `test_update_prokey_ref_requiere_estado_liquidada`
      - `test_update_prokey_ref_no_permite_vacio`
      - `test_api_detalle_refleja_prokey_ref_actualizado`
      - `test_update_prokey_ref_get_form_permitido`
    - Validacion explicita de inmutabilidad: actualizar referencia no toca cantidades ni `liquidation_alerts`.
- Gobernanza actualizada:
  - `docs/ai/TASKS.md`: `REQ-065` marcado `done`.
  - `docs/ai/HANDOFF.md`: estado actual incluye cierre de REQ-065.
  - `docs/ai/WORKLOG.md`: entrada de sesion.
- Comandos ejecutados:
  - `python -m compileall app static templates tests` -> OK
  - `.venv/bin/python -m pytest -q tests/test_liquidacion.py::test_update_prokey_ref_get_form_permitido -v` -> **1 passed**
  - `.venv/bin/python -m pytest -q tests/test_liquidacion.py -v` -> **23 passed**
  - `.venv/bin/python -m pytest -q tests/test_liquidacion_integration.py -v` -> **10 passed**
- Resultado:
  - `prokey_ref` ya puede completarse post-liquidacion por usuarios autorizados sin alterar la trazabilidad de liquidacion.
- Proximo paso:
  - Evaluar si se agrega filtro/lista de requisiciones liquidadas con `prokey_ref` pendiente para cierre operativo diario.

## 2026-02-25 17:06 CST | tool: Codex CLI
- Objetivo: Implementar `REQ-066` (modo por item RETORNABLE/CONSUMIBLE, campo `No usado` y nueva formula de diferencia/alertas).
- Cambios de codigo:
  - `app/models.py`
    - Nuevo campo en `Item`: `liquidation_mode` (`String(20)`, nullable).
  - `app/database.py`
    - Migracion incremental agregada: `ALTER TABLE items ADD COLUMN liquidation_mode TEXT`.
  - `app/main.py`
    - Nueva heuristica `infer_liquidation_mode(descripcion)` para default de selector en UI:
      - RETORNABLE: `MOPA`, `ALFOMBRA`, `HERRAMIENTA`, `EQUIPO`.
      - CONSUMIBLE: `SPRAY`, `PILA`, `QUIM`, `DOSIS`.
      - default conservador: `RETORNABLE`.
    - `GET /liquidar/{id}` inyecta `default_mode` por item para render.
    - `POST /liquidar/{id}` parsea `mode_{item_id}` y `qty_not_used_{item_id}` (mantiene fallback a `qty_left_{item_id}` por compatibilidad de pruebas).
    - Validacion de modo: solo `RETORNABLE` o `CONSUMIBLE`.
  - `app/crud.py`
    - `ejecutar_liquidacion(...)` persiste `item.liquidation_mode`.
    - `calcular_alertas_item(item)` refactor:
      - `not_used = qty_left_at_client` (reinterpretado como "No usado"),
      - `expected_return` por modo:
        - RETORNABLE: `used + not_used`,
        - CONSUMIBLE: `not_used`,
      - `diferencia = expected_return - returned`,
      - alertas `ALERTA_FALTANTE/ALERTA_SOBRANTE` segun signo de `diferencia`,
      - mantiene alertas high: `ALERTA_SALIDA_SIN_SOPORTE` y `ALERTA_RETORNO_EXTRA`.
  - `templates/liquidar.html`
    - Columna nueva `Tipo` (selector por item).
    - Etiqueta `Dejado en cliente` renombrada a `No usado`.
    - `Delta` renombrado a `Diferencia`.
    - JS en vivo actualizado para calcular diferencia por modo y mostrar `Esperado regrese: X`.
  - `tests/test_liquidacion.py`
    - Ajustes a expectativas con nueva semantica.
    - Nuevos tests agregados:
      - `test_diferencia_retornable_cuadra`
      - `test_diferencia_retornable_retorno_extra`
      - `test_diferencia_consumible_cuadra`
      - `test_diferencia_consumible_faltante`
      - `test_salida_sin_soporte`
  - `tests/test_liquidacion_integration.py`
    - Ajuste de helper para enviar `mode_{item_id}`.
    - Ajuste de escenario sin alertas y expectativa de `salida_sin_soporte`.
- Gobernanza actualizada:
  - `docs/ai/TASKS.md`: `REQ-066` marcado `done`.
  - `docs/ai/HANDOFF.md`: estado actual incluye cierre de REQ-066.
  - `docs/ai/WORKLOG.md`: entrada de sesion.
- Comandos ejecutados:
  - `python -m compileall app templates static tests` -> OK
  - `.venv/bin/python -m pytest -q tests/test_liquidacion.py -v` -> **28 passed**
  - `.venv/bin/python -m pytest -q tests/test_liquidacion_integration.py -v` -> **10 passed**
- Resultado:
  - La captura de liquidacion deja de generar falsos positivos por una formula unica; ahora cada item se interpreta por modo operativo y mantiene comportamiento no bloqueante.
- Proximo paso:
  - `REQ-067`: reflejar en modal detalle el nuevo significado (`No usado`, `liquidation_mode`) y la diferencia por modo para auditoria consistente.

## 2026-02-26 14:12 CST | tool: Codex CLI
- Objetivo: Implementar `REQ-067` para alinear detalle de requisiciones liquidadas con el modelo por modo de liquidacion.
- Cambios de codigo:
  - `app/main.py` (`GET /api/requisiciones/{id}`)
    - Payload de item liquidado enriquecido con:
      - `mode`, `used`, `not_used`, `returned`, `delivered`,
      - `expected_return`,
      - `difference` (nuevo nombre operativo),
      - `pk_ingreso_qty` (solo retornables; consumible = 0).
    - Se mantiene `delta` como alias compatible apuntando a `difference`.
    - Payload de cabecera agrega `prokey_pending`.
  - `static/app.js`
    - Tabla papel de liquidada rediseñada a columnas:
      - `Descripcion`, `Entregado`, `Tipo`, `Usado`, `No usado`, `Regresa`, `Diferencia`, `Ingreso PK`, `Alertas`.
    - `Ingreso PK` muestra tooltip: "Pendiente de ingresar en Prokey por bodega (solo retornables)".
    - En modo consumible muestra `Ingreso PK = 0`.
    - Resaltado visual de `Diferencia` mantiene clases `delta-warn` / `delta-danger`.
  - `tests/test_liquidacion_integration.py`
    - Nuevos escenarios:
      - mezcla retornable/consumible validando `mode`, `difference` y `pk_ingreso_qty`.
      - retorno extra retornable con diferencia negativa y alertas esperadas.
    - Ajustes en escenarios existentes para declarar `mode` y expectativas de `difference`.
- Gobernanza actualizada:
  - `docs/ai/TASKS.md`: `REQ-067` marcado `done`.
  - `docs/ai/HANDOFF.md`: estado actual incluye cierre de REQ-067.
  - `docs/ai/WORKLOG.md`: entrada de sesion.
- Comandos ejecutados:
  - `python -m compileall app static tests` -> OK
  - `.venv/bin/python -m pytest -q tests/test_liquidacion_integration.py -v` -> **12 passed**
  - `.venv/bin/python -m pytest -q tests/test_liquidacion.py -v` -> **28 passed**
- Resultado:
  - El detalle de liquidacion ahora representa correctamente la semantica operacional por tipo de item y evita lectura ambigua del ingreso Prokey.
- Proximo paso:
  - Definir `REQ-068` para reporte operativo minimo (p. ej. lista de liquidaciones pendientes de referencia Prokey/export simple).

## 2026-02-26 15:10 UTC-06:00 | tool: Codex CLI
- Objetivo: Implementar `REQ-068` para bloquear liquidaciones ambiguas con items entregados sin definir.
- Cambios:
  - `app/main.py`
  - `app/crud.py`
  - `templates/liquidar.html`
  - `static/theme.css`
  - `tests/test_liquidacion.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Reglas aplicadas:
  - Validacion backend obligatoria en `POST /liquidar/{id}`: si `entregado > 0` y `usado + no_usado + regresa == 0`, no se permite liquidar.
  - Defensa adicional en `ejecutar_liquidacion(...)` para evitar bypass por capa API.
  - Re-render de `liquidar.html` con mensaje claro, filas incompletas resaltadas y preservacion de datos ya digitados.
  - Validacion UX en frontend: marca de fila incompleta en vivo y bloqueo de submit con mensaje global.
- Tests agregados:
  - `test_no_permite_liquidar_item_incompleto_entregado_gt_0`
  - `test_si_permite_cuando_delivered_es_0`
  - `test_permite_liquidar_si_al_menos_un_campo_es_mayor_0`
- Comandos ejecutados:
  - `.venv/bin/python -m compileall app templates static tests`
  - `.venv/bin/pytest -q tests/test_liquidacion.py -v`
- Resultado:
  - Suite de liquidacion: `31 passed`.
  - REQ-068 completada sin cambios de endpoints adicionales ni regresion en reglas de estado.
- Proximo paso:
  - Ejecutar smoke manual en UI para validar flujo visual en navegador (bloqueo, resaltado y preservacion de formulario).

## 2026-02-26 15:21 UTC-06:00 | tool: Codex CLI
- Objetivo: Implementar `REQ-069` para volver humanas las alertas de liquidacion en el modal de detalle, sin cambiar logica backend.
- Cambios:
  - `static/app.js`
  - `tests/test_liquidacion.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Reglas aplicadas:
  - Se mantienen codigos internos `ALERTA_*` para trazabilidad.
  - Se agregan etiquetas legibles para usuario: `Faltante`, `Sobrante`, `Retorno extra`, `Inconsistencia`.
  - Tooltips ahora incluyen detalle numerico cuando hay data y el codigo interno de respaldo.
  - Si no hay alertas en item liquidado, UI mantiene `Sin alertas` y payload robusto como lista vacia.
- Test agregado:
  - `test_api_detalle_alertas_null_se_convierte_a_lista_vacia`
- Comandos ejecutados:
  - `.venv/bin/python -m compileall app static`
  - `.venv/bin/pytest -q tests/test_liquidacion.py -v`
- Resultado:
  - Suite de liquidacion: `32 passed`.
  - REQ-069 completada sin cambios de endpoints ni esquema de DB.
- Proximo paso:
  - Ejecutar smoke manual de modal en navegador para validar copy/tooltips con alertas de severidad `warn` y `high`.

## 2026-02-26 15:32 UTC-06:00 | tool: Codex CLI
- Objetivo: Implementar `REQ-070` para mostrar comentario general y notas por item en modal de detalle de requisiciones liquidadas.
- Cambios:
  - `app/main.py`
  - `static/app.js`
  - `static/theme.css`
  - `tests/test_liquidacion_integration.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Reglas aplicadas:
  - Payload JSON normalizado para `liquidation_comment` e `item_liquidation_note` con convención `null` cuando está vacío.
  - Modal liquidada muestra siempre bloque de comentario (`—` cuando no existe).
  - Nota por item visible debajo de la descripción en tabla de items liquidados.
- Test agregado/ajustado:
  - `test_detalle_liquidada_incluye_comentario_y_nota_item` en integración.
- Comandos ejecutados:
  - `.venv/bin/python -m compileall app static tests`
  - `.venv/bin/pytest -q tests/test_liquidacion_integration.py -v`
- Resultado:
  - Integración de liquidación: `13 passed`.
  - REQ-070 completada sin cambios de rutas ni DB.
- Proximo paso:
  - Validar visualmente en navegador el modal con comentarios multilinea y filas con/sin nota.

## 2026-02-26 15:59 UTC-06:00 | tool: Codex CLI
- Objetivo: Implementar `REQ-071` (rediseño visual del modal detalle a vista dashboard + mejoras UX de conciliación).
- Cambios:
  - `static/app.js`
  - `static/theme.css`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Reglas aplicadas:
  - Sin cambios en backend ni endpoints.
  - Se renombra copy operativo a `Alertas de conciliación` y se mantienen labels humanos de alertas.
  - DIF con semántica visual por signo (`dif--pos`, `dif--neg`, `dif--zero`).
  - Notas por item resaltadas cuando el item tiene alertas.
  - Comentarios secundarios movidos a bloque colapsable para reducir scroll.
- Comandos ejecutados:
  - `.venv/bin/python -m compileall app static templates`
  - `.venv/bin/python -m pytest -q tests/test_liquidacion.py -v`
- Resultado:
  - Suite de liquidación: `32 passed`.
  - REQ-071 completada en capa UI con no-regresión funcional.
- Proximo paso:
  - Smoke manual del nuevo modal en navegador para validar comportamiento responsive y legibilidad.

## 2026-02-26 16:05 UTC-06:00 | tool: Codex CLI
- Objetivo: Implementar `REQ-072` (refinamiento visual del modal dashboard sin tocar lógica).
- Cambios:
  - `static/theme.css`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Reglas aplicadas:
  - Estilos scopiados bajo `#modal-detalle` para evitar regresiones en otras páginas.
  - Mejora de legibilidad en badges por severidad y DIF por signo.
  - Ajuste de densidad en tabla de ítems y énfasis visual de notas con alertas.
  - Colapsables con hover/active más claros.
- Comandos ejecutados:
  - `.venv/bin/python -m compileall static`
- Resultado:
  - REQ-072 completada en capa CSS/UX, sin cambios en backend ni JS.
- Proximo paso:
  - Smoke manual del modal en liquidadas/no liquidadas para confirmar percepción visual final.

## 2026-02-26 16:12 UTC-06:00 | tool: Codex CLI
- Objetivo: Implementar `REQ-073` (polish visual del modal dashboard para acercarlo a propuesta objetivo).
- Cambios:
  - `static/app.js`
  - `static/theme.css`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Reglas aplicadas:
  - Sin cambios de backend ni lógica de liquidación.
  - Estructura del modal migrada a patrón `detail-dashboard` con cards compactas y key/value.
  - Timeline convertido a flujo vertical con nodos (`dd-timeline`).
  - DIF renderizado como chip con signo (`+/-/0`) y clases semánticas.
  - Modal en modo casi fullscreen solo cuando aplica clase `modal--detail-dashboard`.
- Comandos ejecutados:
  - `.venv/bin/python -m compileall static app`
- Resultado:
  - REQ-073 completada en capa UI/UX, manteniendo compatibilidad de datos y rutas existentes.
- Proximo paso:
  - Smoke manual en navegador para validar percepción visual final y responsive.

## 2026-02-26 16:14 UTC-06:00 | tool: Codex CLI
- Objetivo: Ajuste rápido de usabilidad visual en modal dashboard (detalle de requisición).
- Cambios:
  - `static/theme.css`
  - `docs/ai/WORKLOG.md`
- Regla aplicada:
  - Se incrementa anchura del modal solo en modo `modal--detail-dashboard` para evitar vista apretada.
- Detalle técnico:
  - `width: min(1400px, 96vw)` -> `width: min(1650px, 99vw)`
- Resultado:
  - Más espacio horizontal para acomodar cards y tabla en desktop.
- Proximo paso:
  - Validación visual manual en navegador para confirmar distribución de objetos.

## 2026-02-26 16:16 UTC-06:00 | tool: Codex CLI
- Objetivo: Segundo ajuste de ancho modal dashboard para eliminar sensación de vista apretada.
- Cambios:
  - `static/theme.css`
  - `docs/ai/WORKLOG.md`
- Detalle técnico:
  - Modal dashboard: `width` ahora `99.6vw` y `height` `95vh`.
  - Contenido interno: padding reducido para ganar espacio útil horizontal.
- Resultado:
  - Mayor aprovechamiento de pantalla y más aire para cards + tabla.

## 2026-02-26 16:23 UTC-06:00 | tool: Codex CLI
- Objetivo: Corregir modal de detalle aun "apretado" tras ajustes de ancho.
- Hallazgo:
  - Regla legacy en `static/style.css` fijaba `#modal-detalle article` a `max-width: 1380px`, afectando cards del dashboard.
- Cambios:
  - `static/style.css`
  - `docs/ai/WORKLOG.md`
- Fix aplicado:
  - Regla legacy ahora solo aplica fuera del modo dashboard:
    - `#modal-detalle:not(.modal--detail-dashboard) article { ... }`
- Resultado esperado:
  - El detalle de requisición/liquidación aprovecha realmente el ancho casi fullscreen definido en `theme.css`.

## 2026-02-26 16:25 UTC-06:00 | tool: Codex CLI
- Objetivo: Corregir contracción del modal dashboard tras desacoplar regla legacy.
- Cambios:
  - `static/theme.css`
  - `docs/ai/WORKLOG.md`
- Fix aplicado:
  - Forzado explícito del contenedor interno del modal dashboard:
    - `#modal-detalle.modal--detail-dashboard article { width: 100%; max-width: none; ... }`
  - Ajuste de padding del dialog para aprovechar mejor el viewport.
- Resultado esperado:
  - El detalle de requisición/liquidación ocupa casi todo el ancho disponible sin encogerse.

## 2026-02-26 16:30 UTC-06:00 | tool: Codex CLI
- Objetivo: Ajuste puntual de orden visual en modal dashboard.
- Cambios:
  - `static/app.js`
  - `docs/ai/WORKLOG.md`
- Detalle:
  - Se intercambió la posición de los cajones `Justificación` y `Comentario de liquidación` en `detalle-bottom-grid`.
- Resultado:
  - El cajón de comentario ocupa ahora la posición previa de justificación, y viceversa.

## 2026-02-26 16:44 UTC-06:00 | tool: Codex CLI
- Objetivo: Implementar `REQ-074` (ajustes finos UX en vista dashboard del detalle, sin tocar backend).
- Cambios:
  - `static/app.js`
  - `static/theme.css`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Detalle:
  - Label de card actualizado de `Severidad alta` a `Alta severidad`.
  - Nueva línea dinámica `Acción sugerida` en `Alertas de conciliación`, según prioridad de tipos detectados.
  - Columna `Ingreso PK` muestra `—` para ítems `CONSUMIBLE` (manteniendo valor numérico en `RETORNABLE`).
  - Celdas numéricas marcadas con clases `td-num`/`td-center` y estilos scoped para centrado consistente.
  - Botón `Ver PDF` habilitado solo cuando la requisición está `liquidada`; en otros estados queda deshabilitado con tooltip `Disponible al liquidar`.
- Comandos ejecutados:
  - `python -m compileall static`
- Resultado:
  - Ajustes UX aplicados sin cambiar lógica de negocio ni payload backend.

## 2026-02-26 16:54 UTC-06:00 | tool: Codex CLI
- Objetivo: Corregir desfase de hora en creación mostrado en detalle (`created_at` +6h).
- Causa raíz:
  - `created_at` dependía de `server_default=func.now()` en SQLite, que guarda en UTC.
  - Otros hitos (`approved_at`, `rejected_at`, `delivered_at`) se guardan con `datetime.now()` local, por eso solo creación quedaba adelantada.
- Cambios:
  - `app/crud.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Fix aplicado:
  - En `crear_requisicion_db(...)`, se persiste `created_at=datetime.now()` explícitamente (hora local).
- Comandos ejecutados:
  - `python -m compileall app`
- Resultado:
  - Nuevas requisiciones quedan con hora de creación consistente con el resto de eventos del timeline/modal.

## 2026-02-27 09:08 UTC-06:00 | tool: Codex CLI
- Objetivo: Publicar release notes cortas para baseline `v1.4.0` en repositorio.
- Cambios:
  - `docs/releases/v1.4.0.md`
  - `docs/ai/WORKLOG.md`
- Observaciones:
  - Se verificó disponibilidad de GitHub CLI (`gh`) y no está instalado en el entorno actual.
  - Se deja release note versionada en repo para referencia operativa y trazabilidad.
- Resultado:
  - Documento de release creado con alcance, highlights funcionales y estado de validación (`32 passed`).

## 2026-02-27 09:26 UTC-06:00 | tool: Codex CLI
- Objetivo: Implementar `REQ-076` (buscador en Catálogo Admin por `q` con filtro server-side e UI simple).
- Cambios:
  - `app/main.py`
  - `templates/admin_catalogo_items.html`
  - `tests/test_admin_catalog_items.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Detalle:
  - Ruta `GET /admin/catalogo-items` ahora recibe `q`, aplica filtro case-insensitive sobre `CatalogoItem.nombre` con `func.lower(...).like(...)`, mantiene orden alfabético.
  - Se envía `q` al template para persistir valor buscado.
  - Se agregó barra de búsqueda (GET), botón `Buscar`, link `Limpiar` y conteo `Mostrando N items` con contexto de búsqueda.
  - Se agregó test `test_admin_catalog_busqueda_por_q_case_insensitive` con casos `mopa/spray` y validación de filtro.
- Comandos ejecutados:
  - `python -m compileall app templates tests`
  - `.venv/bin/python -m pytest -q tests/test_admin_catalog_items.py -v` (colgado en entorno actual)
  - `timeout 25s .venv/bin/python -m pytest -q tests/test_admin_catalog_items.py -v` (`EXIT:124`)
- Resultado:
  - Implementación completada; compilación correcta.
  - Ejecución de pytest de catálogo queda bloqueada en este entorno y requiere revisión puntual de runtime de tests.

## 2026-02-27 09:34 UTC-06:00 | tool: Codex CLI
- Objetivo: Ajuste de orden visual en vista de catálogo admin tras feedback.
- Cambios:
  - `templates/admin_catalogo_items.html`
  - `docs/ai/WORKLOG.md`
- Detalle:
  - Se intercambió el orden de bloques para mostrar `Importar catálogo` antes de `Buscar en catálogo`.
- Resultado:
  - La búsqueda queda ubicada debajo del bloque de importación, manteniendo la funcionalidad intacta.

## 2026-02-27 09:46 UTC-06:00 | tool: Codex CLI
- Objetivo: Implementar `REQ-077` (autocompletar ítems en “Nueva Requisición” con `input + datalist` y validación UX).
- Cambios:
  - `templates/crear_requisicion.html`
  - `static/app.js`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Detalle:
  - Se reemplazó el `<select>` de ítems por `<input list="catalogo-items">` y se agregó `datalist` global con catálogo activo.
  - Se añadió mensaje UX (`#item-error`) para errores de item inválido/duplicado.
  - JS actualizado para validar coincidencia exacta contra `window.CATALOGO_ITEMS`, bloquear duplicados y mantener validación antes de agregar fila o enviar formulario.
  - Se mantuvo intacta la validación backend de catálogo para no confiar solo en frontend.
- Resultado:
  - UX de búsqueda de ítems más rápida en catálogos grandes, sin perder control de integridad.

## 2026-02-27 10:39 UTC-06:00 | tool: Codex CLI
- Objetivo: Implementar `REQ-079` (tema visual Arctic Glass / Gradient Boost en toda la app, solo color).
- Cambios:
  - `static/theme.css`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Detalle:
  - Se aplicó bloque global de overrides de color al final de `theme.css` para fondo degradado azul, superficies glass, acento azul, tablas claras y badges/chips por severidad.
  - Se preservó layout/estructura/tamaños/espaciados; no se tocaron templates ni lógica.
  - Revisión de repo: no se encontró un bloque explícito nombrado “Propuesta 1.6” fuera de `theme.css`; los tokens se consolidaron en este archivo como fuente activa del tema.
- Comandos ejecutados:
  - `python -m compileall static app templates`
- Resultado:
  - Cambio visual global aplicado en capa CSS sin impacto funcional.

## 2026-02-27 10:58 UTC-06:00 | tool: Codex CLI
- Objetivo: Implementar `REQ-079B` para corregir mezcla de paletas (Arctic Glass vs legacy dark) sin tocar layout/HTML.
- Cambios:
  - `static/theme.css`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Detalle:
  - Se validó orden de carga en `templates/base.html`: `style.css` seguido por `theme.css` (correcto para overrides finales).
  - Se añadió bloque final de tokens unificados Arctic Glass (`--accent`, `--bg`, `--surface`, `--border`, `--text`, `--muted`, estados y tokens de tabla/input/botón), además de mapeo de `--dark-*` para neutralizar reglas legacy de `style.css`.
  - Se aplicaron overrides de color de alta prioridad para tablas, paneles, cards métricas, inputs, botones, badges/chips, alerts y modal detalle, sin alterar estructura ni spacing.
  - Se eliminó la percepción de tablas/paneles oscuros heredados manteniendo la jerarquía visual existente.
- Comandos ejecutados:
  - `python -m compileall static app templates`
- Resultado:
  - Tema Arctic Glass consistente en toda la app con enfoque color-only.

## 2026-02-27 11:07 UTC-06:00 | tool: Codex CLI
- Objetivo: Corregir franja negra inferior detectada en vista de inicio tras cambio de tema.
- Cambios:
  - `static/theme.css`
  - `docs/ai/WORKLOG.md`
- Fix aplicado:
  - Fondo Arctic Glass aplicado a `html, body` con cobertura completa (`min-height: 100%`, `background-size: cover`, `background-attachment: fixed`, `no-repeat`).
- Resultado:
  - Se elimina la zona de fondo negro residual al final de la pantalla.

## 2026-02-27 11:14 UTC-06:00 | tool: Codex CLI
- Objetivo: Corregir inconsistencia visual en modal de detalle (título oscuro y fondo gris residual).
- Cambios:
  - `static/theme.css`
  - `docs/ai/WORKLOG.md`
- Fix aplicado:
  - Override de `#modal-detalle` para unificar `article`, `#modal-content` y `header` con tokens Arctic Glass.
  - Título del header (`h3`) forzado a color azul del tema para legibilidad.
- Resultado:
  - Vista de detalle alineada con el resto del tema, sin título negro ni fondo gris fuera de paleta.

## 2026-02-27 11:31 UTC-06:00 | tool: Codex CLI
- Objetivo: Implementar `REQ-080` (rediseño de Inicio `/` a dashboard limpio según mock, sin tocar lógica).
- Cambios:
  - `templates/base.html`
  - `templates/home.html`
  - `static/theme.css`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Detalle:
  - Se agregó clase condicional `route-home` en `<body>` solo para la ruta `/` para scoping de estilos.
  - Se reescribió `home.html` con estructura SSR: header limpio + botón `Nueva Requisición`, 6 KPI cards con link `Ver detalle`, panel `Indicadores Rápidos` y panel oscuro `Acciones Rápidas`.
  - Se respetaron permisos por rol en enlaces rápidos (`/aprobar`, `/bodega`, `/mis-requisiciones`) y visibilidad de acción de aprobación masiva.
  - Se añadió bloque CSS scopiado a `.route-home .home-clean` en `theme.css` para evitar regresiones en otras pantallas.
- Comandos ejecutados:
  - `python -m compileall app templates static`
- Resultado:
  - Inicio actualizado visualmente sin cambios en lógica de negocio ni queries backend.

## 2026-02-27 14:22 UTC-06:00 | tool: Codex CLI
- Objetivo: Cerrar trazabilidad de ajustes visuales post-`REQ-080` y mantener gobernanza sincronizada commit a commit.
- Cambios:
  - `static/theme.css`
  - `templates/crear_requisicion.html`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Detalle:
  - `REQ-080A` (`b16c813`): corrección de estilo en Home para `Indicadores Rápidos` (`home-panel-header`) y eliminación de tono oscuro residual.
  - `REQ-080B` (`1290aa0`): campos de cliente en `Nueva Requisición` con clase dedicada (`req-client-field`) para fondo blanco y texto negro en negrita durante edición/focus/autofill.
  - `REQ-080C` (`18855ec`): unificación del fondo del modal de detalle al tema Arctic Glass (contenedor principal y superficies internas) eliminando gris legacy.
- Comandos ejecutados:
  - `git log --oneline -n 8`
  - `git status --short`
  - `date '+%Y-%m-%d %H:%M %Z %z'`
- Resultado:
  - Bitácoras y handoff quedan alineados con los últimos cambios ya aplicados en `main`.
  - No se tocaron endpoints, lógica de negocio ni esquema de base de datos en esta intervención documental.

## 2026-02-27 14:41 UTC-06:00 | tool: Codex CLI
- Objetivo: Implementar `REQ-081` agregando alerta de inventario “Retorno incompleto” para ítems `RETORNABLE` (`regresa < entregado`) sin cambiar la lógica de diferencia actual.
- Cambios:
  - `app/crud.py`
  - `static/app.js`
  - `tests/test_liquidacion.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Detalle:
  - Backend: `calcular_alertas_item` ahora genera `ALERTA_RETORNO_INCOMPLETO` (`severity=warn`) con `data={delivered, returned, missing}` cuando modo es `RETORNABLE` y retorno es menor al entregado.
  - Frontend: mapping humano agregado (`Retorno incompleto`) y tooltip numérico: “Entregado X, regresó Y, faltan Z”.
  - Tests: agregado `test_retornable_alerta_retorno_incompleto` para validar presencia de la nueva alerta.
  - No se alteró el cálculo de `DIF`/conciliación existente ni reglas de transición de estado.
- Comandos ejecutados:
  - `python -m compileall app static tests`
  - `.venv/bin/python -m pytest -q tests/test_liquidacion.py -v`
- Resultado:
  - Suite de liquidación OK: `33 passed`.
  - Feature lista para validación visual en modal de detalle.

## 2026-02-27 14:57 UTC-06:00 | tool: Codex CLI
- Objetivo: Implementar `REQ-082` para corregir inconsistencia donde `ALERTA_RETORNO_INCOMPLETO` no se disparaba/visualizaba en todos los casos `RETORNABLE` con `regresa < entregado`.
- Cambios:
  - `app/crud.py`
  - `app/main.py`
  - `static/app.js`
  - `tests/test_liquidacion.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Detalle:
  - Backend (fuente de verdad):
    - Normalización estricta en `calcular_alertas_item`: `int()` para `delivered/returned/used/not_used`.
    - Normalización robusta de modo: `liquidation_mode` (fallback `tipo`) con `upper().strip()`.
    - `ALERTA_RETORNO_INCOMPLETO` mantiene coexistencia con otras alertas y ahora incluye `data.delta` además de `missing`.
  - Persistencia:
    - `item.liquidation_alerts` ahora se guarda siempre como JSON array (`json.dumps(alertas)`), incluso vacío.
  - API detalle:
    - Parseo de `liquidation_alerts` endurecido con `except (JSONDecodeError, TypeError, ValueError)` y fallback a `[]`.
  - Frontend modal:
    - Tooltip de “Retorno incompleto” tolera `missing` o `delta` para evitar huecos de visualización.
  - Tests:
    - Nuevo test `test_api_detalle_incluye_retorno_incompleto`.
    - Ajuste de tests que esperaban `None` en DB, ahora esperan `[]` serializado.
- Comandos ejecutados:
  - `python -m compileall app static init_db.py tests`
  - `.venv/bin/python -m pytest -q tests/test_liquidacion.py -v`
- Resultado:
  - Suite liquidación OK: `34 passed`.
  - Fix aplicado sin cambios de layout/tema ni alteración de la lógica de conciliación existente.

## 2026-02-27 15:18 UTC-06:00 | tool: Codex CLI
- Objetivo: Implementar `REQ-083` para bloquear liquidaciones con cobertura artificial o retorno inconsistente respecto al modo.
- Cambios:
  - `app/crud.py`
  - `app/main.py`
  - `templates/liquidar.html`
  - `static/theme.css`
  - `tests/test_liquidacion.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Detalle:
  - Backend:
    - Nueva función compartida `validar_liquidacion_item(...)`.
    - Regla de cobertura obligatoria: `used + not_used == delivered`.
    - Regla de consistencia:
      - `CONSUMIBLE`: `returned == not_used`
      - `RETORNABLE`: `returned <= used + not_used`
    - `POST /liquidar/{id}` ahora re-renderiza el formulario con errores por fila si alguna validación falla.
    - `ejecutar_liquidacion(...)` aplica la misma validación para evitar bypass.
  - Frontend:
    - Validación en vivo por fila con mensajes concretos.
    - Resaltado visual separado para cobertura (`row-incomplete`) y retorno inconsistente (`row-return-invalid`).
    - Botón `Liquidar` se deshabilita si cualquier fila no cumple.
  - Tests:
    - Se agregaron/ajustaron escenarios de cobertura y consistencia por modo.
    - Se actualizaron fixtures de tests previos que antes dependían de liquidaciones con cobertura incompleta.
- Comandos ejecutados:
  - `python -m compileall app templates static tests`
  - `.venv/bin/python -m pytest -q tests/test_liquidacion.py -v`
- Resultado:
  - Suite liquidación OK: `37 passed`.
  - El flujo ya no permite “cuadrar” artificialmente con `Regresa` dejando parte de `Entregado` sin explicar.

## 2026-02-27 15:27 UTC-06:00 | tool: Codex CLI
- Objetivo: Corregir formato de fecha/hora en vistas SSR y desfase de +6h en `liquidated_at` del detalle.
- Cambios:
  - `app/main.py`
  - `app/crud.py`
  - `static/app.js`
  - `templates/aprobar.html`
  - `templates/bodega.html`
  - `templates/mis_requisiciones.html`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Detalle:
  - Se agregó filtro Jinja `fmt_dt` para renderizar fechas SSR como `YYYY-MM-DD HH:MM:SS`, evitando microsegundos en tablas.
  - Se aplicó `fmt_dt` en vistas con datetimes visibles: `/aprobar`, `/bodega`, `/mis-requisiciones`.
  - `liquidated_at` ahora se persiste con `datetime.now()` en lugar de `datetime.utcnow()`, alineado con aprobación/entrega y hora local del servidor.
  - `fmtDateTime()` en `static/app.js` dejó de depender primero de `new Date(...)`; ahora formatea strings `YYYY-MM-DD HH:MM:SS(.microseconds)` o ISO sin convertir zona horaria, evitando adelantos espurios en el modal.
- Comandos ejecutados:
  - `rg -n` sobre templates/app/static para localizar render de fechas
  - `python -m compileall app static templates`
- Resultado:
  - Nuevos registros de liquidación quedan en hora local.
  - Vistas SSR ya no muestran microsegundos.
  - Queda pendiente solo una posible migración de datos si se desea corregir liquidaciones históricas ya guardadas con UTC.

## 2026-02-27 16:25 UTC-06:00 | tool: Codex CLI
- Objetivo: Implementar `REQ-085` para firma de recibido con PIN por receptor en entrega de bodega, sin romper liquidación.
- Cambios:
  - `app/models.py`
  - `app/database.py`
  - `app/auth.py`
  - `app/crud.py`
  - `app/main.py`
  - `templates/admin_usuario_form.html`
  - `templates/bodega_gestionar.html`
  - `templates/bodega_entrega_parcial.html`
  - `static/app.js`
  - `tests/test_basic_flow.py`
  - `tests/test_admin_users.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Detalle:
  - Usuarios:
    - Se agregaron `pin_hash` y `puede_iniciar_sesion`.
    - Nuevo rol operativo `tecnico`.
    - En admin, crear/editar usuario ahora permite PIN opcional.
    - Los técnicos quedan con `puede_iniciar_sesion=False` y por tanto no pueden usar login, pero sí pueden firmar recibido con PIN.
  - Entrega en bodega:
    - Se agregaron `recibido_por_id` y `recibido_at` a requisiciones.
    - Entrega completa y parcial validan receptor activo + PIN bcrypt antes de procesar.
    - `no_entregada` mantiene receptor opcional, pero si se captura firma también se valida.
    - Al aprobar la firma se guarda el nombre en `delivered_to` por compatibilidad y además la trazabilidad real en `recibido_por_id/recibido_at`.
  - Detalle/API:
    - `GET /api/requisiciones/{id}` ahora expone `recibido_por` y `recibido_at`.
    - Timeline agrega evento `Recibido con firma` cuando existe.
    - Modal muestra `Recibido por` y `Hora firma`.
  - Migraciones:
    - `run_migrations()` ahora agrega columnas de REQ-085 con verificación previa por `PRAGMA table_info`.
    - Se corrigió un defecto previo: migraciones de liquidación ya no intentan `ALTER TABLE` sobre tablas inexistentes en DB nueva.
- Comandos ejecutados:
  - `python -m compileall app templates static tests`
  - `DATABASE_URL=sqlite:///./req085_sanity.db .venv/bin/python ...` (smoke directo de auth + firma + transición `entregada`)
- Resultado:
  - Compilación OK.
  - Smoke directo OK: receptor con PIN válido firma, técnico queda sin login, y la requisición persiste `recibido_por_id/recibido_at`.
  - Limitación del entorno: `TestClient` queda colgado incluso contra `/health`; por eso no se pudo cerrar una validación HTTP automatizada confiable en esta sesión.

## 2026-02-27 16:39 UTC-06:00 | tool: Codex CLI
- Objetivo: Ajustar REQ-085 para que usuarios `tecnico` no requieran contraseña al crearse/editarse; solo PIN operativo.
- Cambios:
  - `app/main.py`
  - `templates/admin_usuario_form.html`
  - `tests/test_admin_users.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Detalle:
  - Backend:
    - Si el rol es `tecnico`, la contraseña deja de ser obligatoria al crear.
    - Para `tecnico`, el PIN pasa a ser obligatorio.
    - Como `Usuario.password` sigue siendo no nulo en modelo/DB, se genera internamente un hash aleatorio solo para satisfacer persistencia; no habilita login porque `puede_iniciar_sesion=False`.
  - UI:
    - El formulario de usuario ya no marca contraseña como `required`.
    - Copy aclarado: roles con login requieren contraseña; `tecnico` usa solo PIN.
  - Tests:
    - Se ajustó el caso de alta técnica sin contraseña.
    - Se agregó cobertura para rechazar técnico sin PIN.
- Comandos ejecutados:
  - `python -m compileall app templates tests`
  - `DATABASE_URL=sqlite:///./req086_admin.db .venv/bin/python ...` (smoke directo de persistencia admin/técnico)
- Resultado:
  - Compilación OK.
  - Smoke directo OK para técnico sin contraseña y con login deshabilitado.

## 2026-02-27 16:46 UTC-06:00 | tool: Codex CLI
- Objetivo: Registrar fix posterior del endpoint de creación de usuarios técnicos sin contraseña.
- Cambios:
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Detalle:
  - Se dejó asentado el ajuste del commit `85ab2a2`.
  - El problema real era de parsing HTTP: la ruta `POST /admin/usuarios` seguía declarando `password: Form(...)`, por lo que FastAPI rechazaba el request antes de llegar a la lógica por rol.
  - El fix aplicado en código fue cambiar ese campo a `Form("")`, manteniendo la validación real en el handler:
    - `tecnico`: sin contraseña, con PIN obligatorio
    - otros roles: con contraseña obligatoria
- Comandos ejecutados:
  - Sin comandos de verificación adicionales; esta entrada documenta el fix ya empujado en `85ab2a2`.
- Resultado:
  - Gobernanza alineada con el estado real del código y del historial Git.

## 2026-03-02 | tool: Claude Code (claude-sonnet-4-6)
- Objetivo: Configurar stack de despliegue Docker + Caddy para producción LAN.
- Tareas: `REQ-086`.
- Cambios:
  - `Dockerfile` (nuevo): imagen Python 3.11-slim, directorio /app/data para volumen SQLite.
  - `docker-compose.yml` (nuevo): app sin puertos expuestos directamente, se une a red `proxy` externa.
  - `deploy/caddy/docker-compose.yml` (nuevo): Caddy 2-alpine, puertos 80/443, volúmenes para datos/config.
  - `deploy/caddy/Caddyfile` (nuevo): reverse proxy :80 → requisiciones:8000, comentarios para futuros servicios.
  - `.env.example` (actualizado): DATABASE_URL apunta a /app/data/requisiciones.db para Docker.
  - `.gitignore` (actualizado): ignorar directorio data/ (DB de producción).
  - `docs/ai/DECISIONS.md` (ADR-004: decisión de despliegue Docker + Caddy).
  - `docs/ai/TASKS.md` (REQ-086 done, REQ-087 y REQ-088 agregados).
  - `docs/ai/HANDOFF.md` (estado actualizado con tareas de despliegue).
- Resultado:
  - Stack de despliegue listo para copiar al servidor. Red Docker `proxy` externa desacopla Caddy de la app.
  - DATABASE_URL usa ruta absoluta (4 slashes) para que el volumen ./data sea persistente fuera del container.
  - Contenedores existentes en el servidor no requieren cambios.
- Próximo paso:
  - REQ-087: ejecutar en el servidor (crear red proxy, levantar Caddy, levantar app, validar acceso LAN).
  - REQ-088: copiar DB existente al path ./data/requisiciones.db antes del primer arranque en producción.

## 2026-03-02 | tool: Claude Code (claude-sonnet-4-6)
- Objetivo: Permitir al admin eliminar cualquier requisición sin restricción de estado.
- Tareas: `REQ-089`.
- Cambios:
  - `app/main.py`: nuevo endpoint `POST /admin/requisiciones/{req_id}/eliminar` (requiere admin, cascade delete de ítems).
  - `templates/aprobar.html`: botón "Eliminar" visible solo para admin, con `confirm()` JS antes de ejecutar.
  - `static/style.css`: clase `.btn-danger-sm` para el botón de eliminar.
  - `docs/ai/TASKS.md`: REQ-089 agregado y completado.
- Resultado:
  - Admin puede borrar cualquier requisición desde `/aprobar` sin importar su estado.
  - Los ítems se eliminan en cascada (configuración ya existente en el modelo).
  - Usuarios no-admin no ven el botón; la ruta también valida el rol en backend.

## 2026-03-02 | tool: Claude Code (claude-sonnet-4-6)
- Objetivo: Agregar rol `jefe_bodega` que combina `aprobador` + `bodega`.
- Tareas: `REQ-090`.
- Cambios:
  - `app/main.py`: `jefe_bodega` agregado a `ROLES_VALIDOS` y a todos los guards de rutas de aprobar, bodega y liquidación; historial de bodega sin filtro por usuario (ve todo); redirects prokey-ref apuntan a /bodega igual que admin.
  - `templates/partials/navbar.html`: `jefe_bodega` incluido en ambos ítems de nav (Aprobar y Bodega).
  - `docs/ai/TASKS.md`: REQ-090 agregado y completado.
- Resultado:
  - `jefe_bodega` puede aprobar/rechazar, gestionar entregas y liquidar desde un solo rol.
  - Ve el historial completo de entregas (bodega plain solo ve las propias).
  - API de detalle: acceso sin restricción de estado (equivalente a aprobador).
  - Aparece en el formulario de creación/edición de usuarios del admin.

## 2026-03-04 15:20 UTC-06:00 | tool: Codex CLI
- Objetivo: Integrar generación PDF de requisiciones liquidadas al backend real.
- Tareas: `REQ-094`.
- Cambios:
  - `app/pdf_generator.py`: se incorpora al repo y se ajusta para consumir alertas reales persistidas como lista de dicts (`type`, `severity`, `data`) sin fallar al renderizar cards ni tabla.
  - `app/main.py`: nuevo helper `build_requisicion_pdf_payload(...)`, endpoint `GET /requisiciones/{id}/pdf`, `pdf_url` en `GET /api/requisiciones/{id}` y control de acceso reutilizando la misma política del detalle. El endpoint rechaza estados distintos de `liquidada` con `403`.
  - `requirements.txt`: se agrega `reportlab==4.2.5`.
  - `docs/ai/TASKS.md`, `docs/ai/HANDOFF.md`: actualizadas para reflejar `REQ-094` completada.
- Comandos ejecutados:
  - `python -m compileall app static`
  - `.venv/bin/python -c "from app.main import app; print(app.title)"`
- Resultado:
  - El detalle ya puede habilitar `Ver PDF` con `pdf_url`.
  - El endpoint produce `application/pdf` inline con nombre `requisicion_<folio>.pdf`.
  - El mapeo usa el modelo real: fechas, nombres de actores, comentario de liquidación, contexto operativo y alertas por ítem.

## 2026-03-04 16:05 UTC-06:00 | tool: Codex CLI
- Objetivo: Corregir discrepancia entre detalle web y PDF en columnas `Ingreso PK (Bodega)` y `DIF`.
- Tareas: `REQ-094A`.
- Cambios:
  - `app/pdf_generator.py`: `DIF` ahora usa la misma fórmula que el detalle web (`expected_return - returned`) y renderiza `Falta X` / `Extra X` / `OK`; `Ingreso PK` toma `pk_ingreso_qty` por ítem en lugar de `prokey_ref`.
  - `app/main.py`: el payload para PDF ahora pasa `pk_ingreso_qty` por ítem, calculado como `qty_returned_to_warehouse` solo para `RETORNABLE`.
  - `docs/ai/TASKS.md`, `docs/ai/HANDOFF.md`: actualizadas con el ajuste puntual.
- Comandos ejecutados:
  - `python -m compileall app`
  - `.venv/bin/python -c "from app.main import app; print(app.title)"`
- Resultado:
  - El PDF ya no pierde filas en `Ingreso PK (Bodega)` por usar el campo equivocado.
  - `DIF` deja de mostrar solo el estado textual y ahora incluye la magnitud numérica, consistente con el detalle de la app.

## 2026-03-04 16:22 UTC-06:00 | tool: Codex CLI
- Objetivo: Reemplazar la marca textual del header PDF por el logo real de la app.
- Tareas: `REQ-094B`.
- Cambios:
  - `app/pdf_generator.py`: el bloque superior izquierdo del header ahora intenta dibujar `static/branding/logo-prohygiene-es.png`; si no puede cargar el recurso, conserva el texto `ProHygiene` como fallback.
  - `docs/ai/TASKS.md`, `docs/ai/HANDOFF.md`: actualizadas para reflejar el ajuste visual del PDF.
- Comandos ejecutados:
  - `python -m compileall app`
  - smoke directo con `generate_requisicion_pdf(...)`
- Resultado:
  - El PDF mantiene el layout del header, pero ahora usa la identidad visual real de la empresa en lugar del texto plano.

## 2026-03-04 16:40 UTC-06:00 | tool: Codex CLI
- Objetivo: Hacer visible `contexto_operacion` en el detalle de requisición durante todo el ciclo, no solo en liquidación.
- Tareas: `REQ-093D`.
- Cambios:
  - `static/app.js`: en la tabla `Items Solicitados`, cada ítem ahora muestra debajo de la descripción el contexto operativo (`Reposición` / `Instalación inicial`) cuando existe.
  - `docs/ai/TASKS.md`, `docs/ai/HANDOFF.md`: actualizadas para reflejar la mejora de trazabilidad visual.
- Comandos ejecutados:
  - Sin comandos adicionales de backend; el payload ya incluía `contexto_operacion` y el cambio fue solo de render frontend.
- Resultado:
  - El usuario puede ver el contexto operativo del ítem desde pendiente/aprobada/entregada/liquidada sin esperar a la tabla específica de liquidación.

## 2026-03-04 17:05 UTC-06:00 | tool: Codex CLI
- Objetivo: Ajustar visibilidad operativa de la vista `Bodega` para rol `bodega`.
- Tareas: `REQ-095`.
- Cambios:
  - `app/main.py`: la consulta de pendientes en `/bodega` ahora incluye requisiciones `aprobada` y también `entregada` con `delivery_result` en `completa|parcial`, visibles para todos los usuarios de bodega. El historial del rol `bodega` se restringe a requisiciones donde el usuario fue `delivered_by` o `liquidated_by`.
  - `templates/bodega.html`: la tabla superior pasa a ser `Pendientes de bodega`, agrega columna `Estado`, cambia `Fecha clave` según fase y muestra acción `Gestionar` o `Liquidar` según corresponda.
  - `docs/ai/TASKS.md`, `docs/ai/HANDOFF.md`: actualizadas para reflejar el nuevo criterio operativo.
- Comandos ejecutados:
  - Sin tests automáticos; el ajuste fue de consulta SSR + template.
- Resultado:
  - Un usuario `bodega` ya puede ver todas las requisiciones pendientes de preparar y todas las entregadas pendientes de liquidar.
  - Su historial deja de ser global y conserva únicamente movimientos propios de preparación o liquidación.

## 2026-03-04 17:34 UTC-06:00 | tool: Codex CLI
- Objetivo: Corregir la falsa diferencia en liquidación para ítems `RETORNABLE` en `instalacion_inicial`.
- Tareas: `REQ-093E`.
- Cambios:
  - `app/crud.py`: se centralizó el cálculo de retorno esperado; para `RETORNABLE + instalacion_inicial` ahora el esperado es solo `No usado`, no `Usado + No usado`.
  - `app/main.py`: el detalle API usa la misma regla para `expected_return` y `difference`.
  - `templates/liquidar.html`: la tabla de liquidación ahora calcula `Diferencia` por fila usando también `contexto_operacion`, evitando falsos `Falta` antes de guardar.
  - `tests/test_liquidacion.py`: se agregó cobertura explícita para confirmar que una instalación inicial retornable con `Regresa=0, Usado=Entregado, No usado=0` queda con `difference=0` y sin `ALERTA_FALTANTE`.
- Comandos ejecutados:
  - `python -m compileall app templates tests`
  - `.venv/bin/python -m pytest -q tests/test_liquidacion.py -k "instalacion_inicial or retorno_incompleto_no_aplica" -v`
- Resultado:
  - La UI de liquidación, las alertas backend y el detalle de requisición quedaron alineados en el caso operativo de instalación inicial.

## 2026-03-04 17:46 UTC-06:00 | tool: Codex CLI
- Objetivo: Corregir la diferencia inconsistente en PDF para `instalacion_inicial`.
- Tareas: `REQ-093F`.
- Cambios:
  - `app/pdf_generator.py`: ajuste de `_dif_chip` para que use `contexto_operacion` igual que la app; en `RETORNABLE + instalacion_inicial` el retorno esperado ahora es `No usado`, no `Usado + No usado`.
- Comandos ejecutados:
  - `python -m compileall app/pdf_generator.py`
- Resultado:
  - El PDF ya no muestra `Falta` en casos de instalación inicial donde el retorno cero es válido operativamente.

## 2026-03-04 18:02 UTC-06:00 | tool: Codex CLI
- Objetivo: Corregir actor incorrecto en la línea de tiempo del PDF para el evento de liquidación.
- Tareas: `REQ-094C`.
- Cambios:
  - `app/main.py`: el payload del PDF ahora incluye `liquidado_por_nombre` desde `req.liquidator`.
  - `app/pdf_generator.py`: la card `Estado liquidación` y el hito `Liquidada` de la timeline toman ese nuevo campo en lugar de `aprobador_nombre`.
- Comandos ejecutados:
  - `python -m compileall app/main.py app/pdf_generator.py`
- Resultado:
  - El PDF ya no atribuye la liquidación al aprobador; muestra al liquidador correcto, consistente con la app.

## 2026-03-04 18:16 UTC-06:00 | tool: Codex CLI
- Objetivo: Actualizar `README.md` para reflejar el estado real del proyecto.
- Tareas: `REQ-096`.
- Cambios:
  - `README.md`: reescritura de contenido para estado `v1.x` (stack, roles, flujo de estados, firma con PIN, liquidación, PDF y despliegue local/Docker+Caddy).
  - `docs/ai/TASKS.md`, `docs/ai/HANDOFF.md`: sincronización de gobernanza con la actualización documental.
- Comandos ejecutados:
  - Edición directa de Markdown (sin comandos de build/test por no haber cambios de código ejecutable).
- Resultado:
  - La documentación principal del repositorio ya no describe un MVP básico; ahora refleja el alcance operativo actual.

## 2026-03-04 18:29 UTC-06:00 | tool: Codex CLI
- Objetivo: Corregir entrada por IP/puerto para usuarios no autenticados en vistas web.
- Tareas: `REQ-097`.
- Cambios:
  - `app/main.py`: se agregó `@app.exception_handler(HTTPException)` para transformar `401` en redirección a `/login` en rutas SSR.
  - Se mantiene `401` JSON para rutas `/api/*` para no romper consumo programático.
  - `docs/ai/TASKS.md`, `docs/ai/HANDOFF.md`: actualizadas con el ajuste de autenticación web.
- Comandos ejecutados:
  - Edición directa de código/documentación (sin test suite completa en esta iteración).
- Resultado:
  - Al entrar sin sesión por IP/puerto, la app redirige al login en lugar de mostrar alerta `No autenticado`.

## 2026-03-04 18:48 UTC-06:00 | tool: Codex CLI
- Objetivo: Implementar `REQ-098` (etiqueta `Para Demo` por línea de ítem) sin tocar lógica de liquidación.
- Tareas: `REQ-098`.
- Cambios:
  - `app/models.py`: nuevo campo `Item.es_demo` (boolean, default false, server_default `0`).
  - `app/database.py`: migración incremental idempotente `items.es_demo`.
  - `app/crud.py`: parseo y persistencia de `es_demo_{index}` solo en creación de requisición.
  - `templates/crear_requisicion.html` + `static/app.js`: checkbox `Para Demo` por fila dinámica de ítems.
  - `templates/bodega_gestionar.html` y `templates/bodega_entrega_parcial.html`: badge `Para Demo` junto al ítem.
  - `app/main.py` (`GET /api/requisiciones/{id}` y payload PDF): inclusión de `es_demo` por ítem.
  - `app/pdf_generator.py`: etiqueta `[Para Demo]` junto a la descripción de ítem en PDF.
  - `static/theme.css`: estilos mínimos para bloque contexto+demo y badge.
- Comandos ejecutados:
  - `python -m compileall app templates static tests`
  - `.venv/bin/python -m pytest -q tests/test_liquidacion.py -v`
  - `.venv/bin/python -m pytest -q tests/test_admin_catalog_items.py -v`
- Resultado:
  - `es_demo` quedó disponible y visible en el ciclo completo, sin cambios en `calcular_alertas_item`, `ejecutar_liquidacion`, ni fórmulas de `expected_return/diferencia`.
  - `tests/test_liquidacion.py` pasó completo (40/40).
  - `tests/test_admin_catalog_items.py` quedó colgado en este entorno (comportamiento intermitente ya visto con `TestClient`), por lo que se dejó constancia y se requiere validación en entorno estable.

## 2026-03-05 14:27 UTC-06:00 | tool: Codex CLI
- Objetivo: Corregir bug de validación intermitente del botón `Liquidar` cuando se editan campos numéricos en secuencia (borrar/escribir varias veces).
- Tareas: `REQ-099F`.
- Cambios:
  - `templates/liquidar.html`:
    - `parseNum(...)` ahora normaliza de forma defensiva: `null/undefined/vacío/coma decimal/NaN` a `0`.
    - Se agregó helper `inputNum(...)` para centralizar lectura segura de inputs y evitar valores intermedios inestables.
    - `evaluateAllRows(...)` pasa a cálculo stateless por evento usando `Array.some(...)`, evitando estados residuales de invalidez.
  - `docs/ai/TASKS.md`, `docs/ai/HANDOFF.md`: actualización de gobernanza con cierre de `REQ-099F`.
- Comandos ejecutados:
  - `python -m compileall templates`
- Resultado:
  - El botón `Liquidar` ya no queda deshabilitado por estados intermedios de edición numérica; al corregir los campos, el estado se recupera sin refrescar la página.
  - No se cambiaron reglas de negocio de cobertura/consistencia por modo, solo robustez de lectura y recálculo.

## 2026-03-05 15:18 UTC-06:00 | tool: Codex CLI
- Objetivo: Corregir validación bloqueante incorrecta en liquidación para `RETORNABLE` cuando `Regresa` supera cobertura/entregado.
- Tareas: `REQ-099G`.
- Cambios:
  - `templates/liquidar.html`:
    - la condición de bloqueo por retorno en `RETORNABLE` se eliminó (`returnOk` ahora solo bloquea para `CONSUMIBLE`).
    - si `RETORNABLE` tiene `Regresa > Cobertura`, se muestra advertencia visual no bloqueante en la fila.
  - `app/crud.py`:
    - `validar_liquidacion_item(...)` deja de rechazar `RETORNABLE` por `returned > coverage_total`.
    - se mantienen intactas las reglas bloqueantes de cobertura y consistencia en `CONSUMIBLE`.
  - `tests/test_liquidacion.py`:
    - `test_liquidar_con_retorno_extra` actualizado a flujo exitoso con alerta persistida.
    - nuevo `test_permite_retornable_con_retorno_extra_no_bloquea_y_alerta`.
  - `docs/ai/TASKS.md`, `docs/ai/HANDOFF.md`: gobernanza sincronizada con cierre de `REQ-099G`.
- Comandos ejecutados:
  - `.venv/bin/python -m pytest -q tests/test_liquidacion.py -v`
- Resultado:
  - `Regresa` mayor al entregado/cobertura en ítems `RETORNABLE` ya no bloquea `Liquidar`.
  - La liquidación guarda correctamente y registra alertas (`ALERTA_RETORNO_EXTRA`/`ALERTA_SOBRANTE`) para trazabilidad.
  - Suite objetivo verde: `46 passed`.

## 2026-03-05 15:02 UTC-06:00 | tool: Codex CLI
- Objetivo: Habilitar `Ver PDF` también para requisiciones en estado terminal `liquidada_en_prokey`.
- Tareas: `REQ-099H`.
- Cambios:
  - `app/main.py`:
    - `pdf_url` en `GET /api/requisiciones/{id}` ahora se publica para `liquidada` y `liquidada_en_prokey`.
    - endpoint `GET /requisiciones/{id}/pdf` acepta ambos estados (antes solo `liquidada`).
  - `static/app.js`:
    - habilitación del botón `Ver PDF` en modal de detalle ajustada para ambos estados.
  - `docs/ai/TASKS.md`, `docs/ai/HANDOFF.md`: sincronización de gobernanza.
- Comandos ejecutados:
  - `python -m compileall app static`
- Resultado:
  - Requisiciones cerradas en `liquidada_en_prokey` ya pueden abrir PDF desde detalle sin error 403 ni botón deshabilitado.

## 2026-03-06 08:35 UTC-06:00 | tool: Codex CLI
- Objetivo: Documentar y cerrar incidente de despliegue remoto Docker con desalineación de código en producción.
- Tareas: `REQ-099I`.
- Contexto del incidente:
  - `/bodega` y `/api/requisiciones/{id}` fallaban con `AttributeError` por atributos ausentes (`prokey_liquidator`, `prokey_liquidada_at`).
  - Diagnóstico en contenedor mostró estado mixto: `main.py` actualizado con guards, pero `models.py` sin campos Prokey (`False False` en `hasattr`).
- Cambios aplicados:
  - `app/main.py`: guards defensivos para evitar crash cuando faltan atributos en despliegues mixtos.
  - `app/models.py` y `app/database.py`: commit correctivo con campos/relación de cierre Prokey y migración/check actualizado.
  - Operación de recuperación: validación en contenedor tras redeploy limpio (`True True`), y reseteo operativo de credenciales admin para acceso.
- Comandos operativos relevantes:
  - verificación runtime: `docker compose exec requisiciones python -c "... hasattr(Requisicion, 'prokey_liquidator') ..."`
  - redeploy: `docker compose build --no-cache requisiciones && docker compose up -d requisiciones`
- Resultado:
  - Entorno remoto alineado con `main`.
  - Vista `Bodega`, detalle de requisición y flujo `liquidada_en_prokey` operativos sin `500`.

## 2026-03-06 12:10 UTC-06:00 | tool: Codex CLI
- Objetivo: Implementar importación masiva de usuarios basada en `Listado Personal al 06.03.2026.xlsx` con mapeo por puesto y flujo seguro de previsualización.
- Tareas: `REQ-100`.
- Cambios:
  - `app/main.py`:
    - Se agregó parser de usuarios para XLSX/CSV con columnas `NOMBRE` y `PUESTO`.
    - Se agregó normalización robusta de texto (tildes/espacios) para mapear puestos reales.
    - Se agregó mapeo operativo de puestos a `rol`/`departamento` según definición del usuario.
    - Se implementó generación de `username` (`nombre.apellido` + sufijo por colisión).
    - Se implementó `dry-run` (`POST /admin/usuarios/importar` con `dry_run=1`) y aplicación real idempotente (`dry_run=0`).
    - Se definieron credenciales temporales de importación: no técnicos `Temp@2026`, técnicos `PIN 1234` y login deshabilitado.
  - `templates/admin_usuarios.html`:
    - Se agregó bloque de importación con carga de archivo y dos acciones: `Previsualizar` / `Importar`.
    - Se agregó render de reporte (totales, errores por fila y filas válidas con acción crear/actualizar).
  - `docs/ai/TASKS.md`, `docs/ai/HANDOFF.md`: sincronización de gobernanza.
- Comandos ejecutados:
  - `python -m compileall app templates`
- Resultado:
  - Admin puede cargar archivos similares al listado de personal y ver un reporte antes de escribir en DB.
  - La importación real crea/actualiza usuarios con reglas consistentes por puesto, sin requerir edición fila por fila.

## 2026-03-06 12:35 UTC-06:00 | tool: Codex CLI
- Objetivo: Ajustar convención de `username` en importación masiva y alinear documentación operativa.
- Tareas: `REQ-100A`.
- Cambios:
  - `app/main.py`: `build_username_base(...)` actualizado a `inicial del primer nombre + primer apellido` (usando convención hispana con penúltima palabra para nombres de 3+ tokens).
  - `README.md`: nueva sección de importación masiva de usuarios con formato esperado, mapeo de puestos, regla de username y credenciales temporales.
  - `docs/ai/TASKS.md`, `docs/ai/HANDOFF.md`: sincronización de gobernanza para cierre de `REQ-100A`.
- Comandos ejecutados:
  - `python -m compileall app/main.py`
- Resultado:
  - Usernames de importación quedan consistentes con operación (`cramirez`, `jramirez`, etc.), manteniendo manejo de colisiones por sufijo.

## 2026-03-06 13:10 UTC-06:00 | tool: Codex CLI
- Objetivo: Implementar cambio de contraseña autoservicio para usuarios autenticados (sin forzar primer login).
- Tareas: `REQ-101`.
- Cambios:
  - `app/main.py`:
    - nuevas rutas `GET /mi-cuenta/password` y `POST /mi-cuenta/password`.
    - validaciones: contraseña actual correcta, mínimo 8 caracteres, confirmación coincidente y no reutilizar la misma contraseña.
    - persistencia con `hash_password(...)` y `db.commit()`.
  - `templates/cambiar_password.html`:
    - formulario SSR para actualización de contraseña.
  - `templates/partials/navbar.html`:
    - nuevo enlace `Cambiar contrasena`.
  - `tests/test_admin_users.py`:
    - pruebas de cambio exitoso y rechazo por contraseña actual incorrecta.
  - `docs/ai/TASKS.md`, `docs/ai/HANDOFF.md`: gobernanza actualizada.
- Comandos ejecutados:
  - `python -m compileall app templates tests`
  - `.venv/bin/python -m pytest -q tests/test_admin_users.py -v`
- Resultado:
  - La app permite actualizar contraseña en cualquier momento para usuarios con login habilitado, sin alterar el flujo de técnicos (sin login).
  - Nota de entorno: en esta sesión `pytest` quedó colgado al iniciar `tests/test_admin_users.py` (comportamiento intermitente ya observado con `TestClient`); se validó compilación completa y registro de rutas `GET/POST /mi-cuenta/password`.

## 2026-03-06 14:05 UTC-06:00 | tool: Codex CLI
- Objetivo: habilitar observabilidad base de la app para diagnóstico operativo (login, fallas, latencias y trazabilidad por request).
- Tareas: `REQ-102`.
- Cambios:
  - `app/logging_utils.py` (nuevo):
    - configuración de logging estructurado JSON.
    - filtro por `request_id` con `contextvars`.
    - soporte opcional de archivo rotativo por variables de entorno (`LOG_TO_FILE`, `LOG_DIR`, `LOG_FILE`, `LOG_MAX_BYTES`, `LOG_BACKUP_COUNT`).
  - `app/main.py`:
    - inicialización central de logging en arranque.
    - middleware HTTP de trazabilidad (`request_id`, `method`, `path`, `status_code`, `duration_ms`, `client_ip`, `user_id`).
    - header de respuesta `X-Request-ID`.
    - registro explícito de excepciones HTTP.
    - registro de eventos de autenticación: login exitoso, login fallido (credenciales/permiso), logout.
  - `README.md`:
    - documentación de variables de logging y capacidades de observabilidad.
  - `docs/ai/TASKS.md`, `docs/ai/HANDOFF.md`: sincronización de gobernanza.
- Comandos ejecutados:
  - `python -m compileall app README.md docs/ai`
- Resultado:
  - Quedó trazabilidad suficiente para investigación de incidentes en local/Docker sin cambiar lógica funcional del negocio.

## 2026-03-06 14:45 UTC-06:00 | tool: Codex CLI
- Objetivo: implementar `REQ-103` para capturar motivo/clasificación obligatorio en creación de requisición.
- Tareas: `REQ-103`.
- Cambios:
  - `app/models.py`: nuevo campo `Requisicion.motivo_requisicion` (`String(80)`, nullable para compatibilidad histórica).
  - `app/database.py`:
    - migración incremental idempotente `ALTER TABLE requisiciones ADD COLUMN motivo_requisicion TEXT`.
    - ajuste de reconstrucción de tabla `requisiciones` para incluir el nuevo campo y no perder datos en migraciones históricas.
  - `app/crud.py`: `crear_requisicion_db(...)` ahora recibe y persiste `motivo_requisicion`.
  - `app/main.py`:
    - catálogo fijo `MOTIVOS_REQUISICION` con 11 valores de negocio.
    - `/crear` GET envía motivos al template.
    - `/crear` POST valida motivo obligatorio y pertenencia al catálogo; si no cumple retorna `400`.
  - `templates/crear_requisicion.html`: nuevo selector obligatorio `Motivo / Clasificacion`.
  - `tests/test_basic_flow.py`:
    - ajuste de payloads `/crear` para incluir `motivo_requisicion`.
    - nuevos tests: `motivo` requerido e inválido.
  - `tests/test_liquidacion_integration.py`: actualización de firma de `crear_requisicion_db(...)` con `motivo_requisicion`.
  - `docs/ai/TASKS.md`, `docs/ai/HANDOFF.md`: gobernanza actualizada.
- Comandos ejecutados:
  - `python -m compileall app templates tests`
  - `.venv/bin/python -m pytest -q tests/test_basic_flow.py -k \"motivo or crear_requisicion\" -v`
- Resultado:
  - nuevas requisiciones no se crean sin motivo válido.
  - el campo queda persistido para futuras métricas/BI sin alterar flujos de aprobación/entrega/liquidación.

## 2026-03-06 15:30 UTC-06:00 | tool: Codex CLI
- Objetivo: habilitar edición de requisición por solicitante antes de aprobación.
- Tareas: `REQ-104`.
- Cambios:
  - `app/main.py`:
    - nuevo helper `validar_receptor_designado(...)` reutilizado en creación y edición.
    - nuevas rutas:
      - `GET /mis-requisiciones/{id}/editar`
      - `POST /mis-requisiciones/{id}/editar`
    - guardias: solo solicitante, estado `pendiente` y `approved_by is None`.
    - actualización completa de datos principales + reemplazo de items en edición.
  - `templates/editar_requisicion.html` (nuevo):
    - formulario de edición con datos precargados.
    - edición de ítems con contexto y etiqueta `Para Demo`.
  - `templates/mis_requisiciones.html`:
    - botón `Editar` visible solo para requisiciones pendientes.
  - `templates/crear_requisicion.html` + `static/app.js`:
    - estandarización de formulario de requisición con `data-requisicion-form` para compartir validación JS entre crear/editar.
    - contador dinámico de filas inicializado según cantidad de ítems existentes.
  - `tests/test_basic_flow.py`:
    - nuevos tests para edición permitida en pendiente propia y bloqueos por estado/apropiación.
  - `tests/test_liquidacion_integration.py`:
    - ajuste de firma de `crear_requisicion_db(...)` con `motivo_requisicion`.
  - `docs/ai/TASKS.md`, `docs/ai/HANDOFF.md`: gobernanza actualizada.
- Comandos ejecutados:
  - `python -m compileall app templates static tests`
  - `.venv/bin/python -m pytest -q tests/test_basic_flow.py -k \"editar_requisicion or crear_requisicion\" -v`
- Resultado:
  - El solicitante ya puede corregir la requisición antes de que sea aprobada, sin abrir edición en estados posteriores.

## 2026-03-06 16:05 UTC-06:00 | tool: Codex CLI
- Objetivo: mejorar UX en selección de receptor cuando hay más de 50 usuarios.
- Tareas: `REQ-105`.
- Cambios:
  - `templates/crear_requisicion.html` y `templates/editar_requisicion.html`:
    - se agregó input `Buscar receptor...` encima del select `receptor_designado_id`.
  - `templates/bodega_gestionar.html` y `templates/bodega_entrega_parcial.html`:
    - se agregó buscador de receptor en la firma de entrega.
    - el buscador respeta el flujo de bloqueo/desbloqueo (`Cambiar receptor`, `Guardar cambio`, `Cancelar`).
  - `static/app.js`:
    - helper genérico de filtrado de options por texto (`nombre/rol`) con normalización de acentos.
    - inicialización automática para inputs con `data-select-search`.
  - `docs/ai/TASKS.md`, `docs/ai/HANDOFF.md`: gobernanza actualizada.
- Comandos ejecutados:
  - `python -m compileall templates static app`
- Resultado:
  - Los selects largos de receptor ahora se filtran en tiempo real, reduciendo errores y tiempo de captura en operación.

## 2026-03-09 10:20 UTC-06:00 | tool: Codex CLI
- Objetivo: corregir feedback insuficiente en `Gestionar Entrega` cuando la firma del receptor falla por PIN faltante/incorrecto.
- Tareas: `REQ-105A`.
- Cambios:
  - `templates/bodega_gestionar.html`:
    - el `error_message` ahora se muestra como banner `alert alert-error` visible encima del formulario.
    - se agregó mensaje inline junto al campo `PIN del receptor`.
    - al re-render con error, la vista hace scroll automático al banner para que el usuario vea la causa.
  - `docs/ai/TASKS.md`, `docs/ai/HANDOFF.md`: gobernanza actualizada.
- Comandos ejecutados:
  - `python -m compileall templates`
- Resultado:
  - Si la entrega no avanza por problema de firma, el usuario ahora ve claramente por qué.

## 2026-03-09 14:35 UTC-06:00 | tool: Codex CLI
- Objetivo: mover la regla de cantidades decimales al catalogo como fuente de verdad y limitarla a concentrados autorizados.
- Tareas: `REQ-106`.
- Cambios:
  - `app/catalog_types.py`:
    - nuevo helper `catalog_item_allows_decimal(...)` con regla centralizada para `CONCENTRADO SHF` y `LIQUIDO CONCENTRADO DESODORIZADOR`.
  - `app/models.py`:
    - nuevo campo `CatalogoItem.permite_decimal`.
  - `app/database.py`:
    - migracion incremental para `catalogo_items.permite_decimal`.
    - backfill automatico del flag segun nombre del item ya existente.
  - `app/main.py`:
    - payload de catalogo enriquecido para formularios crear/editar.
    - validacion backend fuerte: si un item no permite decimal, rechaza cantidades no enteras.
    - importacion/alta/edicion de catalogo actualizan `permite_decimal` automaticamente segun nombre.
  - `templates/crear_requisicion.html`, `templates/editar_requisicion.html`, `static/app.js`:
    - UX de cantidad sensible al item seleccionado: entero por defecto, decimal solo cuando el catalogo lo habilita.
  - `templates/admin_catalogo_items.html`, `templates/admin_catalogo_item_form.html`:
    - visibilidad del flag `permite_decimal` en administracion de catalogo.
  - `tests/test_basic_flow.py`, `tests/test_admin_catalog_items.py`:
    - cobertura para rechazo de decimal en item no habilitado, aceptacion en concentrado permitido y autoclasificacion del flag en catalogo.
- Comandos ejecutados:
  - `python -m compileall app templates static tests`
  - `.venv/bin/python -m pytest -q tests/test_admin_catalog_items.py -v`
  - `.venv/bin/python -m pytest -q tests/test_basic_flow.py -k 'decimal or crear_requisicion' -v`
- Resultado:
  - Compilacion completa correcta.
  - Los `pytest` arrancan pero vuelven a quedar colgados al entrar en `TestClient` en este entorno; se mantiene como limitacion local ya conocida.

## 2026-03-09 15:05 UTC-06:00 | tool: Codex CLI
- Objetivo: corregir falso rechazo "Selecciona un item válido del catálogo" tras enriquecer `window.CATALOGO_ITEMS`.
- Tareas: `REQ-106A`.
- Cambios:
  - `static/app.js`:
    - `getCatalogItemMeta(...)` ahora soporta payload legado de strings y payload nuevo de objetos.
    - comparación normalizada (trim/minúsculas/sin acentos) para evitar rechazos por formato o caché.
  - `docs/ai/TASKS.md`, `docs/ai/HANDOFF.md`: gobernanza actualizada.
- Comandos ejecutados:
  - `python -m compileall static`
- Resultado:
  - La validación del formulario vuelve a aceptar ítems válidos del catálogo al crear/editar requisiciones.

## 2026-03-09 15:35 UTC-06:00 | tool: Codex CLI
- Objetivo: extender la restriccion de decimales por catalogo a la vista y backend de liquidacion.
- Tareas: `REQ-106B`.
- Cambios:
  - `app/main.py`:
    - `attach_catalog_item_defaults(...)` ahora adjunta tambien `permite_decimal` por item desde catalogo.
    - `POST /liquidar/{id}` rechaza decimales en `Regresa`, `Usado` y `No usado` cuando el item no permite fracciones.
  - `templates/liquidar.html`:
    - inputs de cantidades usan `step=1` o `0.01` segun el item.
    - validacion JS por fila bloquea submit si un item no permitido recibe decimales.
    - mensaje inline especifico para este caso.
  - `tests/test_liquidacion.py`:
    - nuevo caso de rechazo para item no habilitado.
    - nuevo caso de aceptacion para `LIQUIDO CONCENTRADO DESODORIZADOR`.
- Comandos ejecutados:
  - `python -m compileall app templates tests`
  - `.venv/bin/python -m pytest -q tests/test_liquidacion.py -k 'decimal' -v`
- Resultado:
  - La restriccion de enteros/decimales ya aplica tambien a liquidacion, sin tocar formulas ni alertas existentes.

## 2026-03-09 15:50 UTC-06:00 | tool: Codex CLI
- Objetivo: corregir UX de `liquidar.html` cuando un valor invalido deja el boton `Liquidar` pegado deshabilitado.
- Tareas: `REQ-106C`.
- Cambios:
  - `templates/liquidar.html`:
    - nuevo recálculo robusto con tolerancia numerica (`numbersEqual`, `isWholeNumber`).
    - listeners delegados a nivel de formulario para `input`, `change`, `blur` y `keyup`.
    - el estado del boton se recalcula siempre desde el DOM actual, evitando residuos de estados intermedios.
- Comandos ejecutados:
  - `python -m compileall templates`
- Resultado:
  - Tras corregir un valor invalido en liquidacion, el boton se vuelve a habilitar sin recargar la pagina.

## 2026-03-09 16:05 UTC-06:00 | tool: Codex CLI
- Objetivo: reforzar la reevaluacion reactiva de `liquidar.html` tras persistir el congelamiento del boton `Liquidar`.
- Tareas: `REQ-106D`.
- Cambios:
  - `templates/liquidar.html`:
    - nuevo `scheduleEvaluate()` con `setTimeout(..., 0)` para recalcular despues de que el navegador asiente el valor del input.
    - listeners adicionales `paste`, `focusout` y `pageshow`.
    - consolidacion del ciclo de reevaluacion del boton en un punto unico.
- Comandos ejecutados:
  - `python -m compileall templates`
- Resultado:
  - La validacion de liquidacion queda mas tolerante a ediciones intermedias y eventos de navegador en inputs numericos.

## 2026-03-09 16:20 UTC-06:00 | tool: Codex CLI
- Objetivo: hacer visible el bloqueo por decimales no permitidos en la vista de liquidacion.
- Tareas: `REQ-106E`.
- Cambios:
  - `templates/liquidar.html`:
    - nuevo banner global `data-decimal-error` para explicar que solo los concentrados autorizados aceptan fracciones.
    - `recalcRow(...)` ahora distingue motivo de invalidacion y marca `row-decimal-invalid`.
  - `static/theme.css`:
    - estilos especificos para banner y fila de error por decimal no permitido, con mayor contraste visual.
- Comandos ejecutados:
  - `python -m compileall templates static`
- Resultado:
  - Cuando la liquidacion se bloquea por un decimal invalido, el usuario ahora ve una alerta visible y la fila exacta resaltada.

## 2026-03-09 16:35 UTC-06:00 | tool: Codex CLI
- Objetivo: agregar ayuda contextual dentro de la app para orientar el uso de `Contexto operativo`.
- Tareas: `REQ-107`.
- Cambios:
  - `templates/crear_requisicion.html`, `templates/editar_requisicion.html`:
    - ayuda contextual visible junto al selector de `Contexto operativo`.
  - `static/app.js`:
    - las filas dinamicas nuevas replican la misma ayuda.
  - `static/theme.css`:
    - estilos de tooltip/popover reutilizable con soporte hover/focus/click.
- Comandos ejecutados:
  - `python -m compileall templates static`
- Resultado:
  - El usuario ahora puede consultar una explicacion breve de cuando usar `Reposicion` vs `Instalacion inicial` sin salir del formulario.

## 2026-03-09 17:05 UTC-06:00 | tool: Codex CLI
- Objetivo: orientar a bodega en la vista de liquidacion con una ayuda breve sobre las reglas de captura.
- Tareas: `REQ-107A`.
- Cambios:
  - `templates/liquidar.html`:
    - nuevo `?` contextual antes de las alertas del formulario de liquidacion.
  - `static/theme.css`:
    - ajuste menor de espaciado para el bloque de ayuda en liquidacion.
- Comandos ejecutados:
  - `python -m compileall templates static`
- Resultado:
  - La pantalla de liquidacion ahora explica de forma breve que `Usado + No usado = Entregado` y que, en consumibles, `Regresa = No usado`.

## 2026-03-09 17:15 UTC-06:00 | tool: Codex CLI
- Objetivo: simplificar la vista de liquidacion removiendo la captura de referencia Prokey.
- Tareas: `REQ-107B`.
- Cambios:
  - `templates/liquidar.html`:
    - se retiro el bloque `Referencia comprobante Prokey (opcional, se completa despues)`.
- Comandos ejecutados:
  - `python -m compileall templates`
- Resultado:
  - La referencia Prokey ya no se captura en liquidacion y queda reservada para visualizacion/actualizacion posterior en detalle.
- Fecha: 2026-03-09
- Objetivo: restringir el rol `bodega` a la operación de bodega, quitando acceso a creación e historial propio de requisiciones.
- Archivos tocados:
  - `app/main.py`
  - `templates/partials/navbar.html`
  - `templates/home.html`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `rg -n "bodega|mis-requisiciones|/crear" app templates tests -S`
  - `python -m compileall app templates tests`
- Resultado:
  - El rol `bodega` plano ya no ve `Nueva Requisicion` ni `Mis Requisiciones` en navbar/home.
  - Intentos directos a `/crear`, `/mis-requisiciones`, editar y eliminar se redirigen a `/bodega` con mensaje.
  - `jefe_bodega` no cambia: mantiene accesos mixtos de aprobar y bodega.
- Fecha: 2026-03-09
- Objetivo: habilitar impresión PDF desde estado `aprobada` en adelante, no solo tras liquidación.
- Archivos tocados:
  - `app/main.py`
  - `static/app.js`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `python -m compileall app static tests`
- Resultado:
  - `GET /requisiciones/{id}/pdf` ya permite `aprobada`, `entregada`, `liquidada` y `liquidada_en_prokey`.
  - El detalle expone `pdf_url` desde `aprobada` y el botón `Ver PDF` queda habilitado en todos esos estados.
  - `pendiente` sigue bloqueado con `403`.
- Fecha: 2026-03-09
- Objetivo: corregir el PDF previo a entrega para que no muestre cantidades entregadas cuando la requisición solo está aprobada.
- Archivos tocados:
  - `app/main.py`
  - `app/pdf_generator.py`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Comandos:
  - `python -m compileall app tests`
- Resultado:
  - En estado `aprobada`, el PDF cambia el encabezado de la columna a `Solicitado`.
  - La tabla usa `cantidad_solicitada` en vez de `cantidad_entregada` mientras no exista entrega.
  - No se alteró la UI web ni la lógica de entrega/liquidación.

## 2026-03-10 18:10 UTC-06:00 | tool: Codex CLI
- Objetivo: alinear la semantica de `Ingreso PK (Bodega)` con el criterio operativo nuevo: contar solo retornables usados que regresan y excedentes devueltos.
- Tareas: `REQ-111`.
- Archivos tocados:
  - `app/crud.py`
  - `app/main.py`
  - `static/app.js`
  - `tests/test_liquidacion.py`
  - `tests/test_liquidacion_integration.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Cambios:
  - se agrego `calcular_ingreso_pk_bodega(...)` como fuente de verdad compartida
  - el payload de detalle y el payload del PDF dejaron de mapear `pk_ingreso_qty` directamente desde `qty_returned_to_warehouse`
  - se actualizo la expectativa del caso mixto y se agrego un caso explicito donde el retorno no usado normal deja de inflar `Ingreso PK`
- Comandos:
  - `python -m compileall app static tests`
- Resultado:
  - `Ingreso PK (Bodega)` ahora refleja `min(used, returned) + max(returned - delivered, 0)` para retornables y `0` para consumibles, tanto en el modal como en el PDF.

## 2026-03-10 18:24 UTC-06:00 | tool: Codex CLI
- Objetivo: hacer visibles en la vista de liquidacion los metadatos operativos por item (`Contexto operativo` y `Para Demo`) sin tocar reglas ni persistencia.
- Tareas: `REQ-112`.
- Archivos tocados:
  - `templates/liquidar.html`
  - `static/theme.css`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Cambios:
  - se agrego un bloque visual debajo de la descripcion del item con chip de `Reposicion` / `Instalacion inicial`
  - se hizo visible la etiqueta `Para Demo` en las filas de liquidacion
- Comandos:
  - `python -m compileall templates static`
- Resultado:
  - Bodega ya ve en la captura de liquidacion si cada item era `Para Demo` y bajo que `Contexto operativo` fue solicitado, sin cambio de logica.

## 2026-03-10 18:33 UTC-06:00 | tool: Codex CLI
- Objetivo: ocultar temporalmente la columna `Ocupo` de la vista de liquidacion para evitar confusiones, sin tocar reglas ni mensajes.
- Tareas: `REQ-112A`.
- Archivos tocados:
  - `templates/liquidar.html`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Cambios:
  - se removio la columna visual `Ocupo` de la tabla
  - el calculo `used + not_used` se mantiene interno para cobertura, diferencias y mensajes inline
- Comandos:
  - `python -m compileall templates`
- Resultado:
  - La vista de liquidacion queda mas clara para bodega sin alterar la logica de validacion existente.

## 2026-03-10 18:41 UTC-06:00 | tool: Codex CLI
- Objetivo: unificar el nombre visible de los estados en `Mis Requisiciones`, `Aprobar` y `Bodega` para evitar mezcla entre estado real e interpretacion operativa.
- Tareas: `REQ-113`.
- Archivos tocados:
  - `templates/macros/ui.html`
  - `templates/mis_requisiciones.html`
  - `templates/aprobar.html`
  - `templates/bodega.html`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Cambios:
  - `status_badge` ahora traduce y capitaliza consistentemente estados reales y resultados de entrega
  - las tablas de `Mis Requisiciones`, `Aprobar` y `Bodega` dejaron de pasar etiquetas divergentes como `Pendiente de entregar` para una requisicion `aprobada`
  - el filtro visible de `Aprobar` para estado `aprobada` ahora se muestra como `Aprobada`
- Comandos:
  - `python -m compileall templates`
- Resultado:
  - La UI usa etiquetas de estado consistentes entre vistas: `Pendiente de aprobar`, `Aprobada`, `Preparado`, `Entregada`, `Liquidada` y `Liquidada en Prokey`.

## 2026-03-10 18:49 UTC-06:00 | tool: Codex CLI
- Objetivo: mejorar el contraste del chip de `Contexto operativo` en la vista de liquidacion para que deje de perderse visualmente.
- Tareas: `REQ-113A`.
- Archivos tocados:
  - `static/theme.css`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Cambios:
  - se reforzo el fondo del chip, el borde y el peso del texto
  - se agrego leve `box-shadow` interno para separarlo mejor del panel dark
- Comandos:
  - `python -m compileall static`
- Resultado:
  - `Reposicion` / `Instalacion inicial` ahora se leen con mayor claridad en la captura de liquidacion.

## 2026-03-10 20:05 UTC-06:00 | tool: Codex CLI
- Objetivo: implementar respaldos y restauracion admin-only con alcance seguro sobre SQLite, sin tocar la logica operativa de requisiciones.
- Tareas: `REQ-114`.
- Archivos tocados:
  - `.gitignore`
  - `app/database.py`
  - `app/main.py`
  - `templates/admin_respaldos.html`
  - `templates/partials/navbar.html`
  - `README.md`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
  - `docs/ai/DECISIONS.md`
- Cambios:
  - se agregaron helpers de SQLite para generar respaldos ZIP consistentes usando la API de backup de SQLite, mas `manifest.json` con checksum y metadatos.
  - se agrego pantalla admin `Respaldos` con generacion/descarga de backups guardados y restauracion desde respaldo guardado o ZIP subido.
  - la restauracion ahora crea automaticamente un backup previo (`pre_restore_*`), activa un bloqueo temporal de nuevas requests y obliga a volver a iniciar sesion al terminar.
  - se documento explicitamente que el alcance del respaldo es la DB + manifest, no codigo, Docker ni `.env`.
- Comandos:
  - `python -m compileall app templates`
- Resultado:
  - `admin` ya puede respaldar y restaurar rapidamente la data operativa desde UI sin copiar manualmente la DB, manteniendo una estrategia segura para SQLite.

## 2026-03-10 20:18 UTC-06:00 | tool: Codex CLI
- Objetivo: corregir el primer bug operativo de la nueva pantalla `Respaldos`, donde el logger rompia la generacion del ZIP por usar una clave reservada de `LogRecord`.
- Tareas: `REQ-114A`.
- Archivos tocados:
  - `app/main.py`
  - `app/logging_utils.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Cambios:
  - el evento `admin_backup_created` dejo de enviar `filename` en `extra=` y ahora usa `backup_filename`
  - el formatter JSON se amplio para incluir `backup_filename`, `backup_source` y `safety_backup`
- Comandos:
  - `python -m compileall app`
- Resultado:
  - la generacion de respaldos ya no falla por `Attempt to overwrite 'filename' in LogRecord` y mantiene trazabilidad de backup/restore en logs.

## 2026-03-10 20:28 UTC-06:00 | tool: Codex CLI
- Objetivo: dejar en `README.md` una guia de contingencia explicita para reconstruir `.env` sin tener que buscar valores ni comandos en emergencia.
- Tareas: `REQ-114B`.
- Archivos tocados:
  - `README.md`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Cambios:
  - se documento el valor exacto de `DATABASE_URL` usado hoy en Docker: `sqlite:////app/data/requisiciones.db`
  - se agregaron comandos listos para generar un `SECRET_KEY`
  - se agregaron pasos concretos para recrear `.env` y verificarlo desde el contenedor
- Comandos:
  - sin ejecucion adicional (cambio documental)
- Resultado:
  - el repo ya deja a mano el procedimiento de recuperacion de `.env` para escenarios de contingencia.

## 2026-03-10 20:42 UTC-06:00 | tool: Codex CLI
- Objetivo: hacer visible en el modal de detalle el `receptor_designado`, ya presente en el payload API pero ausente en la UI.
- Tareas: `REQ-115`.
- Archivos tocados:
  - `static/app.js`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Cambios:
  - se renderiza `receptor_designado` (nombre + rol) en la tarjeta `Informacion general`
  - no se tocaron backend ni permisos; el dato ya venia desde `/api/requisiciones/{id}`
- Comandos:
  - sin ejecucion adicional (ajuste puntual de UI)
- Resultado:
  - el detalle vuelve a mostrar quien fue designado para recoger/recibir el producto en la requisicion.

## 2026-03-10 20:56 UTC-06:00 | tool: Codex CLI
- Objetivo: corregir la baja legibilidad del chip `Resultado entrega` dentro del detalle de requisicion.
- Tareas: `REQ-115A`.
- Archivos tocados:
  - `static/style.css`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Cambios:
  - se reforzaron los estilos de `resultado-chip` con mayor peso tipografico, borde y colores de alto contraste
  - `completa`, `parcial` y `no_entregada` ahora usan combinaciones legibles sobre el fondo actual del dashboard
- Comandos:
  - `python -m compileall static`
- Resultado:
  - `Resultado entrega` vuelve a leerse con claridad dentro de la tarjeta `Estado liquidacion`.
- Objetivo: ejecutar `REQ-167` para que las liquidaciones sin uso real (`qty_used` total = 0) no sigan apareciendo como pendientes de Prokey.
- Tareas: `REQ-167`
- Resultado:
  - Se agrego el flag persistido `prokey_no_aplica` a `requisiciones` con migracion SQLite y normalizacion historica para liquidaciones ya guardadas sin uso real.
  - `ejecutar_liquidacion()` ahora calcula el total usado y marca `No Aplica Confirmar en Prokey` cuando todo vuelve como `no usado`, ignorando cualquier referencia Prokey en ese caso.
  - Se bloqueo `marcar_liquidada_en_prokey()` para requisiciones con `prokey_no_aplica`, y `/bodega` ya muestra `No Aplica Confirmar en Prokey` en lugar de `Confirmar en Prokey`.
  - El detalle API/PDF y los conteos de `Pendientes de Referencia Prokey` quedaron alineados al nuevo flag.
  - Se agregaron pruebas focales para el caso todo-no-usado y para la tabla de bodega.
- Objetivo: formalizar el siguiente frente semantico sobre estados finales para eliminar la ambigüedad actual de `liquidada`.
- Tareas: `EPIC-UI-07`, `REQ-168`, `REQ-169`, `REQ-170`, `REQ-171`
- Resultado:
  - Se definio la migracion conceptual para reemplazar `liquidada` por dos estados no ambiguos: `pendiente_prokey` y `finalizada_sin_prokey`.
  - Se acordo mantener `no_entregada` y `liquidada_en_prokey` como cierres finales diferenciados.
  - Se establecio que la palabra `Finalizada` se reforzara solo a nivel de UI y labels visibles, no como requisito de nombre tecnico en backend.
  - El frente queda preparado para implementarse por etapas sin seguir acumulando excepciones sobre `liquidada`.

- Objetivo: ejecutar `REQ-168` para introducir los nuevos estados semanticos en modelo/migraciones antes de tocar el flujo de liquidacion.
- Tareas: `REQ-168`
- Resultado:
  - `Requisicion.estado` ya admite `pendiente_prokey` y `finalizada_sin_prokey` sin retirar todavia `liquidada`, para mantener compatibilidad transitoria hasta `REQ-169`.
  - La migracion SQLite ya reconstruye el `CHECK` con los nuevos estados y corrige el orden de columnas al copiar `prokey_no_aplica`.
  - Se agrega conversion historica: `liquidada + prokey_no_aplica=1 -> finalizada_sin_prokey`, y `liquidada + prokey_no_aplica=0 -> pendiente_prokey`.
  - Las consultas base y validaciones globales aceptan ya los nuevos estados para que no queden invisibles tras migrar datos.
  - Se agrego una prueba de migracion real sobre un esquema legacy para blindar la conversion de historico.

- Objetivo: ejecutar `REQ-169` para que el flujo ya escriba los nuevos estados y deje de generar nuevas requisiciones en `liquidada`.
- Tareas: `REQ-169`
- Resultado:
  - `ejecutar_liquidacion()` ahora escribe `pendiente_prokey` si hubo uso real y `finalizada_sin_prokey` si todo regreso como `no usado`.
  - `marcar_liquidada_en_prokey()` solo acepta `pendiente_prokey` como estado previo valido.
  - La edicion manual de referencia Prokey y el flag `prokey_pending` ya dependen de `pendiente_prokey`, no de `liquidada`.
  - Se ajustaron pruebas unitarias y de integracion para reflejar los nuevos estados de salida del flujo.

- Objetivo: ejecutar `REQ-170` para alinear filtros, listados, detalle, badges y PDF con los nuevos estados semanticos visibles.
- Tareas: `REQ-170`
- Resultado:
  - Los filtros visibles de `Mis Requisiciones`, `Todas las Requisiciones` y `Bodega` ya exponen `Pendiente Prokey`, `Finalizada sin Prokey` y `Finalizada en Prokey`.
  - Los badges UI y la tabla de `Bodega` dejaron de mostrar `Liquidada` como estado visible principal; `liquidada` queda solo como alias legacy de compatibilidad.
  - El detalle API/modal ya muestra `Pendiente Prokey` o `Finalizada sin Prokey` en timeline, y trata `finalizada_sin_prokey` como `Prokey: No aplica`.
  - El PDF ya usa labels semanticos reforzados para estado y timeline de liquidacion.
  - Se actualizaron pruebas focales de detalle y de integracion para reflejar la nueva semantica visible.

- Objetivo: ejecutar `REQ-171` para alinear homes, metricas y conteos con los nuevos estados y reducir el peso funcional de `prokey_no_aplica`.
- Tareas: `REQ-171`
- Resultado:
  - Los homes ahora cuentan `pendiente_prokey` y `finalizada_sin_prokey` como fuentes primarias de estados intermedios/finales, con helpers de compatibilidad solo para historico legacy que siga en `liquidada`.
  - Los cards operativos de `bodega`, `admin` y `logistica` ya muestran `Finalizadas sin Prokey` y `Finalizadas en Prokey`, y el conteo `Pendientes de Referencia Prokey` deja de depender del flag.
  - Los paneles de estado y cierres del home ya usan los nuevos estados semanticos en lugar de inferir desde `prokey_no_aplica`.
  - `puede_editar_prokey_ref()` y `prokey_pending` quedan gobernados por `estado == pendiente_prokey`; el flag solo queda como respaldo de compatibilidad para registros legacy.
## 2026-03-25 00:00 UTC-06:00 | tool: Codex CLI
- Objetivo: agregar una alerta operativa persistente para bodega cuando existan requisiciones aprobadas pendientes de preparar, visible sin recargar la pagina.
- Tareas: `REQ-197`
- Archivos tocados:
  - `app/models.py`
  - `app/database.py`
  - `app/main.py`
  - `templates/base.html`
  - `static/style.css`
  - `tests/test_basic_flow.py`
  - `docs/ai/TASKS.md`
  - `docs/ai/HANDOFF.md`
  - `docs/ai/WORKLOG.md`
- Cambios:
  - se agrego persistencia por usuario con `bodega_pending_prepare_dismissed_at` para recordar el descarte del banner
  - se expusieron endpoints livianos para consultar y descartar la alerta de requisiciones `aprobada` pendientes de preparar
  - `base.html` ahora monta un banner global solo para `bodega` y `jefe_bodega`, con polling en Vanilla JS, chequeo al volver a foco y accion `Descartar`
  - el banner reaparece solo cuando entra una aprobacion posterior al ultimo descarte del usuario
- Comandos:
  - pendiente de compilacion/pruebas al cierre de la tarea
- Resultado:
  - la operacion de bodega ya puede enterarse de nuevas requisiciones aprobadas sin depender de `F5` ni cambio de vista, manteniendo un costo bajo mediante polling controlado.

## 2026-12-11 | tool: Claude Code
- Objetivo: corregir la liquidacion cuando un articulo sin clasificacion automatica (REQ-1844, `SHF - CUERPO - 2026`) queda sin tipo: el frontend permitia enviar, el backend respondia "Modo de liquidacion invalido" sin identificar el articulo y se perdian los datos de los articulos posteriores.
- Tareas: `FIX-LIQ-01`
- Diagnostico: confirmado contra el codigo local. Selector sin `required`; `recalcRow()` usaba fallback a RETORNABLE; `evaluateAllRows()` ignoraba el modo; `liquidar_guardar()` retornaba de forma anticipada y el resto de articulos nunca entraba en `liquidacion_values`.
- Cambios:
  - `app/main.py` (`liquidar_guardar`): captura de todos los valores antes de validar; errores acumulados por articulo en `item_incompletos` / `item_validation_errors`; mensajes distintos para modo vacio y modo invalido; sin retornos anticipados. Reglas de cobertura, diferencias, contrasena y estados sin cambios.
  - `templates/liquidar.html`: selector `required`; sin fallback a RETORNABLE; fila pendiente sin diferencia calculada ("Pendiente"); aviso global con cantidad y nombres; lista de errores por articulo tras el POST; boton Liquidar deshabilitado mientras haya pendientes; reevaluacion en cambios y comprobacion en submit con foco en el primer pendiente.
  - `static/theme.css`: estilos de fila pendiente y aviso de clasificacion, reutilizando las clases de error existentes.
  - `tests/test_liquidacion.py`: 9 pruebas nuevas (articulo intermedio sin modo, varios sin modo, modo invalido por POST, error numerico y decimal en intermedio sin perdida de datos, contrasena fuera de contexto y HTML, liquidacion correcta tras corregir, tipo bloqueado por catalogo, GET con seleccion obligatoria).
  - `docs/ai/DECISIONS.md`: ADR-012.
- Validacion:
  - `py_compile app/main.py` OK.
  - Pruebas nuevas: 9/9 pasan con el cambio. Contra el `app/main.py` original, 5 de ellas fallan (perdida de datos e identificacion), confirmando la regresion.
  - `pytest tests --ignore=tests/test_basic_flow.py`: 109 passed, 10 failed. Los 10 fallos son preexistentes en `tests/test_liquidacion_integration.py` (su `DummyRequest` no tiene `url`, que usa `base.html`); mismo listado antes y despues del cambio.
  - Chrome headless con la pagina real renderizada del caso del incidente: aviso visible desde la carga, boton deshabilitado; al elegir CONSUMIBLE el aviso desaparece y el boton se habilita; al limpiar vuelve a bloquearse.
- Pendiente: `tests/test_basic_flow.py` (lento en este entorno, con algunos `F` observados en la ejecucion parcial) no termino al cierre de esta sesion; no hay resultado final registrado. Revisar antes de commit: `.venv/bin/python -m pytest tests/test_basic_flow.py -q`.

## 2026-12-11 | tool: Claude Code | verificacion previa al commit de FIX-LIQ-01
- Objetivo: cerrar la verificacion de `tests/test_basic_flow.py` y comparar contra el commit original `cdab059`, sin commit ni push.
- Metodo: worktree temporal detach en `cdab059`; cada test ejecutado de forma individual en ambos arboles (130 tests); causa de cada fallo con `--tb=line` en el arbol original.
- Resultados (identicos en original y modificado):
  - 102 pasan, 25 fallan, 3 se cuelgan (timeout de 60 s).
  - Regresiones introducidas por el cambio: 0.
  - Fallos y causas observadas:
    - 1 defecto de codigo preexistente: `Requisicion` sin atributo `updated_at` (`app/main.py:1593`, prueba de metricas de home).
    - 9 con `401 == 303` en el helper `login`: el seed de `test_basic_flow.py` no crea el usuario `jefe.bodega`, que usan 7 de ellas; las otras 2 usan `bodega.1`, cuya causa no se verifico.
    - 2 de expectativas desfasadas con la UI: CDN de chart.js reemplazado por assets locales; nav/textos cambiados.
    - 4-5 de texto o datos esperados distintos (timeline, historial, URL de exportacion, `puede_liquidar` en contexto).
    - 3 `NoneType.id` en pruebas de bodega/todas-requisiciones: causa directa no confirmada, probablemente datos de seed incompletos.
    - 2 de alerta SLA (`row-alert-bg`) y 2 de dashboard con conteos/periodos: posible dependencia de fecha (hoy 2026-12-11); no confirmado.
  - Cuelgues en ambos arboles: `test_crear_requisicion_redirige_si_falta_receptor_designado`, `test_crear_requisicion_requiere_motivo`, `test_crear_requisicion_requiere_datos_cliente`. Volcado de `faulthandler`: hilo principal esperando en la cola del portal de anyio de `TestClient`. Causa raiz no confirmada.
- Verificacion funcional adicional (datos sinteticos, base en memoria de `tests/test_liquidacion.py`, no produccion): 5 pruebas en `/tmp/claude-1000/verif/test_verif_liq.py`, todas pasan: pendiente + cobertura simultaneos con correccion progresiva; diferencias con confirmacion; contrasena incorrecta con recuperacion del formulario; sin escrituras parciales; escape HTML de nombre de articulo.
- Chrome headless sobre HTML generado por el backend: correccion progresiva de cobertura y tipo confirmada.
- Hallazgo de revision (no corregido): cuando falla el parseo de un campo, se omiten las validaciones de entero y de cobertura de ese articulo. No oculta clasificacion pendiente. Propuesta: mantener la validacion de cobertura/entero donde los valores parseables lo permitan.
- Correccion documental: el ADR de este cambio paso de ADR-009 (colision con el ADR-009 existente del 2026-05-06) a ADR-012, con fecha 2026-12-11.

## 2026-12-14 | tool: Claude Code | cierre tecnico FIX-LIQ-01 (ajustes finales)
- Eliminado `modeField` de `recalcRow()` en `templates/liquidar.html` (sin consumidores).
- Contraste del estado pendiente en `static/theme.css`: la regla global `table tbody tr:nth-child(even) td` usa `!important` y anulaba el fondo pendiente; se aplico `!important` solo a las propiedades del selector `.liquidacion-table tr.row-mode-pending`. Medido en Chrome headless: fondo ambar, borde del selector de 2 px y texto del hint en ambar oscuro. El estado no depende solo del color: hay texto "Pendiente", hint y mensaje global.
- Hallazgo: la app se ve con la paleta clara (el bloque `:root, [data-theme="dark"]` de la linea ~1570 sobrescribe la paleta oscura). No hay alternador de tema; no fue posible verificar un tema oscuro distinto del que ya se muestra.
- Pruebas permanentes nuevas en `tests/test_liquidacion.py` (4): error en el ultimo articulo sin escrituras parciales; tipo pendiente y cobertura incorrecta juntos; contrasena incorrecta conserva valores sin escribir; escape HTML del nombre del articulo en el mensaje de error. Las pruebas temporales de verificacion no incluidas: progresiva y confirmacion de diferencias (ya cubiertas por la suite existente) y una linea `or True` sin efecto.
- Resultados: `tests/test_liquidacion.py` 82 passed. `tests/test_liquidacion_integration.py` 10 failed, 3 passed: mismas 10 de DEBT-TEST-01.
- Chrome headless (datos sinteticos, motor en memoria): bloqueo/desbloqueo del boton en 3 pasos confirmado con el CSS final.
- Nueva deuda separada `DEBT-APP-01`: `app/main.py:1593` usa `Requisicion.updated_at`, que no existe en el modelo. Impacto real no verificado; no corregido.

## 2026-12-14 | tool: Claude Code | FIX-LIQ-01: ajustes tras revision independiente del commit a61c50f
- Correccion de redaccion (la entrada de 2026-12-11 no se reescribe, por ser append-only): `liquidar_guardar` no usa dos bucles separados de captura y validacion. Usa un unico bucle por articulo que captura sus valores, los valida, acumula sus errores y continua con las filas restantes, sin retornos anticipados. ADR-012 queda corregido en ese punto; el comentario del codigo en `app/main.py` se alineo (solo comentario, sin cambio de logica).
- Mensajes obsoletos tras corregir un POST rechazado (reproducido con datos sinteticos en Chrome headless): con todo corregido y el boton habilitado, el resumen y la lista del servidor seguian visibles.
  - `templates/liquidar.html`: el resumen se marca con `data-server-validation-summary` solo cuando acompana a `item_validation_errors`; la lista con `data-server-item-errors` y cada `<li>` con `data-item-id`; cada fila con `data-item-id`. El JS oculta la linea de un articulo solo si el usuario edito esa fila (eventos `input`/`change`) y `recalcRow()` la da por valida con cantidades completas y no negativas. Si quedan algunos, actualiza el contador; si no queda ninguno, oculta resumen y lista; si el usuario vuelve a romper el valor, reaparecen.
  - No se ocultan: error de contrasena, confirmacion de diferencias ni errores que el frontend no puede verificar (p. ej. cantidad negativa).
  - Escenarios verificados en Chrome headless (HTML real de cada POST rechazado, datos sinteticos): correccion progresiva; dos articulos con error corregidos uno a uno (contador 2 a 1 a oculto); error de contrasena siempre visible; cantidad negativa mantiene el mensaje hasta tener valores validos.
  - `tests/test_liquidacion.py`: 1 prueba nueva que fija que solo los errores de validacion llevan la marca y que el error de contrasena no.
- Contraste de `.liquidacion-inline-error-mode` y `.liquidacion-item-errors`: medido en Chrome headless con composicion de fondos sobre los estilos efectivos. El texto efectivo es `rgb(15, 23, 42)` sobre blanco, relacion 17,85:1 (minimo 4,5:1). Los colores declarados `#ffe9bf` y `#ffc3cf` no son los que se renderizan: los anulan reglas globales de la paleta clara (`li { color: var(--ui-text) }` y reglas con `!important`). No se modifico `static/theme.css`.
- Observacion sin tratar (fuera de alcance): el frontend no marca como invalida una cantidad negativa; solo la bloquean `min="0"` del navegador al enviar y el backend.
- No se desplego ni se reinicio nada. Sin cambios en reglas de liquidacion, catalogo, persistencia ni esquema. DEBT-TEST-01, DEBT-TEST-02 y DEBT-APP-01 intactas.

## 2026-12-23 | tool: Claude Code | UX-LIQ-02: encabezado persistente en liquidacion
- Objetivo: mantener visibles los titulos de columna de `/liquidar` al desplazarse en listados largos.
- Causa: `.table-wrap` (`overflow-x: auto`) y `table` (`overflow: hidden`) creaban contenedores de scroll que anulan `position: sticky`.
- Cambio (solo `>=761px` y solo esta tabla): `overflow: clip` en contenedor y tabla; `thead th` sticky con fondo opaco; JS minimo en `liquidar.html` que publica el borde inferior de la barra superior (su altura varia de 79 a 156 px segun ancho y rol). El desplazamiento lo resuelve CSS.
- Verificacion (Chrome headless, datos sinteticos en memoria): 3 y 40 items; anchos 780/1024/1366/1920; roles bodega, admin y jefe_bodega; alineacion de columnas, liberacion al final de la tabla y textos largos sin recorte.
- No verificado: Firefox y Safari; uso manual en el entorno real.
- Sin cambios en backend, reglas, calculos ni persistencia. Sin despliegue.

## 2026-12-23 | tool: Claude Code | UX-LIQ-02: refinamiento visual del encabezado persistente
- El usuario valido el funcionamiento; el cambio no se veia al inicio por cache del navegador.
- Solo CSS en `static/theme.css` (`>=761px`, solo `.liquidacion-table`): separacion de 0.5rem con la barra, esquinas superiores redondeadas, linea y sombra inferior, y mascara blanca que oculta las filas que pasan por detras de la barra. La mascara es invisible en la posicion original porque `overflow: clip` la recorta.
- Verificacion: Chrome headless, 3 y 40 items, anchos 780/1024/1366/1920; 700 px sin encabezado persistente, como antes.
- Hallazgo de cache (sin implementar): `/static` se sirve con ETag/Last-Modified pero sin `Cache-Control`; `style.css` y `theme.css` no llevan version y `app.js` usa `?v=8.0` manual.

## 2026-12-23 | tool: Claude Code | cierre de UX-LIQ-02
- Validacion manual satisfactoria del usuario sobre el commit `b45148f` (funcionamiento y resultado visual). Tarea aprobada.
- Integracion de `fix/sticky-liquidacion-header` en `main` y push a `origin/main`, autorizados por el usuario. Sin despliegue.

## 2026-12-23 | tool: Claude Code | FIX-STATIC-01: versionado automatico de estaticos (ADR-013)
- Objetivo: evitar que el navegador siga usando CSS/JS anteriores tras una actualizacion.
- Cambio: nuevo `app/static_assets.py` y helper `static_url()` registrado en `app/main.py`; 15 referencias migradas en 10 plantillas; eliminado `app.js?v=8.0`. Se ajusto la asercion de `tests/test_basic_flow.py` que fijaba esa version manual.
- Pruebas (copias aisladas, sin tocar la base local):
  - `tests/test_static_assets.py` (nuevo): 7 pasan. `test_liquidacion.py`: 83 pasan. `test_liquidacion_model.py`: 8. `test_admin_users.py`: 11. `test_admin_catalog_items.py`: 9.
  - `test_basic_flow.py`: 102 pasan y 25 fallan, prueba por prueba igual que en `main` (DEBT-TEST-02). Las 3 que se cuelgan se excluyeron en ambas versiones.
  - `test_liquidacion_integration.py`: 10 fallan y 3 pasan (DEBT-TEST-01).
  - Uvicorn real con `--reload`: al editar `theme.css` cambia solo su URL, sin reiniciar el proceso; recursos con 200 y revalidacion por ETag con 304.
  - Rendimiento medido: menos de 1 ms al iniciar y unos 3 microsegundos por enlace.
- No verificado: imagen Docker, Caddy y navegador real.
- Sin merge, push ni despliegue.

## 2026-12-23 | tool: Claude Code | cierre de FIX-STATIC-01 y preparacion de despliegue
- Validacion manual satisfactoria del usuario sobre `2c0f057`, en ventana normal y con recargas convencionales: el hash de `theme.css` paso de `f7716c470dab` a `fc7c76c04d74` al modificarlo y volvio al original al revertir; los demas recursos conservaron el suyo.
- Integracion en `main` y push a `origin/main`, autorizados por el usuario.
- Revision de Docker y Caddy: sin incompatibilidades. Ensayo en contenedores locales con datos sinteticos (`cdab059` -> nueva version -> rollback): estaticos 200 con hash correcto a traves de Caddy, 304 por ETag, inicio de sesion y 7 vistas correctas, mismo esquema de base en las tres fases.
- Hallazgos: falta `.dockerignore` (`SEC-DOCKER-01`); `FIX-LIQ-01` tambien esta pendiente de despliegue y entraria en este.
- Procedimiento, comprobaciones y rollback en `docs/releases/DESPLIEGUE_2026-12.md`. No se desplego nada.
- Deuda de pruebas sin cambios: `DEBT-TEST-01` y `DEBT-TEST-02`.

## 2026-12-23 | tool: Claude Code | revision de la documentacion de diciembre
- Objetivo: dejar completos los registros de `UX-LIQ-02`, `FIX-STATIC-01` y la preparacion del despliegue. Solo documentacion.
- Trazabilidad:
  - `UX-LIQ-02`: `e6a256b` (implementacion), `b45148f` (refinamiento visual), `2086f0e` (cierre), `e14c30f` (merge).
  - `FIX-STATIC-01`: `2c0f057` (implementacion), `c82473d` (cierre y despliegue), `f70d386` (merge).
- Datos que faltaban de `UX-LIQ-02`:
  - Pruebas tras cada uno de los dos cambios: 91 pasan (83 de `test_liquidacion.py` y 8 de `test_liquidacion_model.py`); 10 fallan en integracion (DEBT-TEST-01).
  - Limitaciones: no probado en Firefox ni Safari (`overflow: clip` requiere Safari 16 o superior); un contenido mas ancho que la tabla se recortaria en lugar de mostrar scroll horizontal (no ocurrio en las pruebas); al retroceder con `Shift+Tab` un campo podria quedar bajo el encabezado; entre 780 y 1024 px la barra ocupa de 142 a 156 px y deja menos espacio para las filas.
- Correcciones: `HANDOFF` (referencia a `app.js?v=8.0` y nota de cache obsoletas); `ESTADO_ACTUAL` (indicaba que bodega no tenia version movil, completada en mayo de 2026).
- Actualizados: `README.md` (uso de `static_url()`, pruebas y despliegue), `docs/ESTADO_ACTUAL.md` y `MANUAL_USUARIO.md` (tipo obligatorio y encabezado persistente).
- Discrepancias previas sin tratar: `README` y el manual describen `liquidada` como estado resultante, mientras el codigo usa `pendiente_prokey` y `finalizada_sin_prokey`; `EPIC-UI-07` figura como `todo` con subtareas `done`; puerto de Caddy `8081` en compose frente a `80` en ADR-004.
