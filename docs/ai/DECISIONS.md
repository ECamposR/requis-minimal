# Decisions Log

## ADR-011 | 2026-06-12 | Semantica del reporte Productos no utilizados
- Contexto:
  - El monitor necesita identificar productos entregados que regresaron a bodega sin uso total o parcial.
  - La liquidacion ya persiste cantidades entregadas, usadas, dejadas en cliente y retornadas a bodega por item.
- Decision:
  - Definir `No usado` como `Item.qty_returned_to_warehouse`.
  - No exigir `qty_used == 0`; un retorno parcial tambien cuenta como cantidad no utilizada.
  - Filtrar el periodo por `coalesce(Requisicion.liquidated_at, Requisicion.prokey_liquidada_at)`.
  - Agrupar el ranking por la descripcion normalizada del producto y mostrar solo productos con retorno mayor que cero.
  - Considerar como correlativos involucrados unicamente las requisiciones donde ese producto tuvo retorno.
  - Generar el XLSX con dos hojas: `Ranking no utilizados` y `Detalle requisiciones`.
  - Reutilizar el modal existente y `verDetalle(id)` para abrir una requisicion desde su correlativo, en lugar de crear otro modal o endpoint.
  - Exponer `requisicion_id` solo en el detalle JSON usado por la UI; no agregarlo como columna del XLSX.
- Motivo:
  - La cantidad retornada expresa directamente el volumen que salio de bodega y no termino utilizado.
  - Excluir retornos parciales ocultaria merma operativa relevante.
  - La fecha de liquidacion representa el momento real en que las cantidades quedan conciliadas.
- Impacto:
  - El ranking suma `cantidad_entregada` y `qty_returned_to_warehouse`, calcula porcentaje no usado y permite abrir el detalle por requisicion.
  - El reporte no incluye productos sin retorno, aunque hayan sido entregados dentro del periodo.
  - JSON, UI y XLSX reutilizan el mismo snapshot backend.
  - `/monitor` debe cargar `static/app.js` y montar la estructura `modal-detalle`/`modal-content` requerida por el modal compartido.

## ADR-010 | 2026-05-22 | Priorizar documentación y UX móvil de bodega antes de cambios mayores
- Contexto:
  - La app ya opera como producción interna controlada v1.x.
  - La prioridad actual es ordenar documentación y hacer usable bodega en móviles sin tocar reglas de negocio.
- Decision:
  - Priorizar documentación de estado, roadmap y blueprint móvil antes de ampliar o reestructurar funcionalidades.
  - Encauzar el siguiente frente funcional hacia la adaptación móvil de las vistas de bodega.
- Motivo:
  - Reduce deriva documental.
  - Alinea el trabajo con la necesidad operativa inmediata.
  - Evita introducir cambios grandes antes de validar el uso móvil real.
- Impacto:
  - La documentación de continuidad debe reflejar este frente como prioridad activa.
  - El trabajo funcional siguiente debe concentrarse en `/bodega` y sus vistas operativas relacionadas.

## ADR-009 | 2026-05-06 | Reconfirmacion por contrasena para liquidacion
- Contexto:
  - La liquidacion cierra cantidades operativas, diferencias y estado de la requisicion.
  - Se necesita una accion explicita atribuible al usuario de bodega antes de ejecutar el cierre.
- Decision:
  - Exigir la contrasena del usuario autenticado en `POST /liquidar/{id}` antes de llamar a `ejecutar_liquidacion()`.
  - Validar contra el hash existente del usuario con el helper de autenticacion actual.
  - No persistir, registrar ni repoblar el valor de contrasena cuando la vista se re-renderiza por error.
- Motivo:
  - Reutiliza el mecanismo de credenciales ya gobernado por login sin introducir PINs paralelos ni nuevos campos de modelo.
  - Mantiene el control en backend, por lo que llamadas directas al endpoint quedan igualmente protegidas.
- Alternativas descartadas:
  - Confirmacion solo en frontend: no protege llamadas directas ni automatizadas.
  - PIN operativo de receptor: pertenece al flujo de firma de recibido, no a la autenticacion del bodeguero.
- Impacto:
  - Todo submit real de liquidacion debe incluir `bodega_password`.
  - Los tests de liquidacion deben enviar una contrasena valida en los flujos exitosos.

## ADR-001 | 2026-02-10 | Auth por sesion en lugar de HTTP Basic
- Contexto:
  - El MVP usa server-side rendering con menu, login y logout.
- Decision:
  - Usar login por formulario + cookie de sesion firmada.
- Motivo:
  - Mejor UX para usuarios internos no tecnicos.
  - Coherencia con templates y flujo de navegacion.
- Alternativas descartadas:
  - HTTP Basic: simple, pero fricciona con logout real y experiencia web.
- Impacto:
  - Requiere middleware de sesion y control explicito de permisos por ruta.

## ADR-002 | 2026-02-10 | Gobernanza multi-IA en repo
- Contexto:
  - Se trabajara con Codex/Claude/Gemini desde CLI.
- Decision:
  - Adoptar `CONTRACT`, `HANDOFF`, `TASKS`, `WORKLOG`, `DECISIONS`.
- Motivo:
  - Evitar perdida de contexto y reducir onboarding entre sesiones.
- Impacto:
  - Overhead minimo de documentacion, alto retorno en continuidad.

## ADR-004 | 2026-03-02 | Despliegue con Docker + Caddy como reverse proxy
- Contexto:
  - La app entra a producción dentro de la LAN de la empresa.
  - El servidor Proxmox ya corre ~5 contenedores Docker; este es el primero de cara al usuario.
  - No existía reverse proxy en el servidor.
- Decisión:
  - Desplegar la app como contenedor Docker (`Dockerfile` + `docker-compose.yml` en raíz del repo).
  - Usar Caddy 2 como reverse proxy en contenedor separado (`deploy/caddy/`).
  - Compartir red Docker externa llamada `proxy` entre Caddy y la app.
  - Persistir SQLite en volumen local `./data/requisiciones.db` (fuera del container).
- Motivo:
  - Uniformidad con infraestructura Docker existente.
  - Caddy es la opción más simple para "configurar y olvidar" en LAN (sin base de datos, config mínima).
  - Red externa desacopla Caddy de cada servicio: agregar futuro servicio = nuevo compose + bloque en Caddyfile.
- Alternativas descartadas:
  - LXC en Proxmox: válido en aislamiento, pero rompe uniformidad con el resto de la infra Docker.
  - Nginx Proxy Manager: GUI útil, pero requiere base de datos MariaDB y mayor complejidad operacional.
  - Systemd en el host Docker: sin aislamiento, riesgo de conflictos con otros servicios del VM.
- Impacto:
  - `DATABASE_URL` cambia de `sqlite:///./requisiciones.db` a `sqlite:////app/data/requisiciones.db`.
  - La app no expone puertos directamente; todo el tráfico entra por Caddy en puerto 80.
  - Contenedores existentes en el servidor no requieren ningún cambio.

## ADR-003 | 2026-02-13 | Reinicio de liquidacion desde baseline pre-feature
- Contexto:
  - La primera implementacion de liquidacion resulto insatisfactoria a nivel funcional/UX.
  - Se necesita rehacerla con menor complejidad, partiendo de un estado estable previo.
- Decision:
  - Reanclar el trabajo en commit `3d7702b` (estado pre-liquidacion) en rama dedicada `feat/liquidacion-rework-v2`.
  - Reabrir `REQ-060+` como nueva linea de ejecucion para liquidacion.
- Motivo:
  - Reducir deuda de decisiones iterativas y evitar arrastrar logica confusa.
  - Mantener simplicidad operativa y trazabilidad clara para multi-IA.
- Impacto:
  - No cambia la base funcional previa (`REQ-001` a `REQ-059`).
  - A partir de este punto, liquidacion se rediseña incrementalmente y cada paso debe quedar registrado en `TASKS` + `WORKLOG` + `HANDOFF`.

## ADR-005 | 2026-03-03 | Separar tipo fisico del item y contexto operativo
- Contexto:
  - `CatalogoItem.tipo_item` ya clasifica el item como `RETORNABLE` o `CONSUMIBLE`.
  - Esa clasificacion no alcanza para decidir si un retorno debe esperarse en todos los casos.
  - En instalacion inicial de un item retornable, `regresa = 0` es un caso valido y generaba falsos positivos en `ALERTA_RETORNO_INCOMPLETO`.
- Decision:
  - Agregar `Item.contexto_operacion` por linea de requisicion con valores `instalacion_inicial` o `reposicion`.
  - Mantener `tipo_item`/`liquidation_mode` como definicion fisica del item.
  - Usar `contexto_operacion` para modular solo la alerta de retorno incompleto, sin alterar el resto de validaciones y flujo.
- Motivo:
  - Separar el contexto operativo del comportamiento fisico evita sobrecargar `RETORNABLE` con semantica de negocio que no siempre aplica.
  - Reduce falsos positivos sin degradar trazabilidad.
- Alternativas descartadas:
  - Reinterpretar `RETORNABLE` para que no implique expectativa de retorno.
  - Resolver el caso manualmente via comentarios o excepciones operativas.
- Impacto:
  - Nueva columna en `items`.
  - El formulario de creacion captura el contexto por linea.
  - El detalle de liquidacion puede mostrar `RETORNABLE / Instalacion inicial` para auditoria.

## ADR-006 | 2026-03-10 | Respaldo/restauracion admin con alcance a datos, no a infraestructura
- Contexto:
  - La app necesita una recuperacion rapida ante fallos operativos sin introducir complejidad de infraestructura desde la propia UI.
  - La persistencia actual es SQLite y la configuracion critica llega por variables de entorno, no por un archivo administrado por la app.
- Decision:
  - Implementar una pantalla exclusiva de `admin` para generar respaldos ZIP y restaurarlos.
  - El respaldo incluye solo:
    - copia consistente de la base SQLite
    - `manifest.json` con fecha, checksum y metadatos de compatibilidad
  - La restauracion opera sobre la DB activa, crea un backup automatico previo y bloquea temporalmente nuevas requests mientras copia la base.
- Motivo:
  - Recuperar la data de negocio en minutos sin asumir control sobre Docker, codigo o `.env`.
  - Evitar copias crudas inseguras de SQLite mientras la app esta escribiendo.
- Alternativas descartadas:
  - Copiar el archivo `.db` directamente desde la UI sin bloqueo ni backup API de SQLite.
  - Intentar respaldar/restaurar tambien codigo, contenedor o `.env` desde la aplicacion.
- Impacto:
  - Nueva ruta admin para `Respaldos`.
  - Nuevo directorio runtime `backups/` fuera de control de versiones.
  - La restauracion obliga a volver a iniciar sesion y puede invalidar sesiones activas.

## ADR-007 | 2026-03-11 | Cambio formal de fase a beta operativa en produccion y continuidad agnostica al LLM
- Contexto:
  - La app ya no es un MVP teorico ni un prototipo local.
  - Entro en produccion beta el `2026-03-10` dentro de la LAN, con usuarios y operacion real.
  - El proyecto continuara evolucionando via `vibe coding`, potencialmente con distintas IAs y herramientas a lo largo del tiempo.
- Decision:
  - Declarar la fase actual como `beta operativa en produccion controlada`.
  - Mantener como principio rector la solucion mas simple posible, privilegiando mantenibilidad y continuidad operativa.
  - Tratar la gobernanza documental del repo como fuente de verdad transversal y agnostica al proveedor/modelo de IA.
- Motivo:
  - El lenguaje de `MVP` ya no describe correctamente el estado del producto ni el riesgo operativo actual.
  - Con usuarios reales, cada cambio requiere mayor disciplina de trazabilidad, handoff y registro de decisiones/bugs.
  - La continuidad del proyecto no debe depender del contexto de un chat ni de una herramienta especifica.
- Alternativas descartadas:
  - Mantener el lenguaje de MVP por inercia documental.
  - Mover el conocimiento operativo a conversaciones aisladas o a una sola herramienta de IA.
- Impacto:
  - `CONTRACT.md` y `README.md` deben reflejar la fase beta operativa.
  - Todo cambio relevante debe seguir registrandose en `WORKLOG`, `TASKS`, `HANDOFF` y `DECISIONS` cuando corresponda.
  - El foco de trabajo se desplaza de construir base funcional a endurecer operacion, corregir, mantener y ampliar de forma incremental.

## ADR-008 | 2026-03-12 | Rol `logistica` con consulta global y trazabilidad de referencia Prokey
- Contexto:
  - Se necesita un perfil de consulta que pueda revisar todas las requisiciones sin asumir capacidades de aprobacion, bodega o administracion.
  - Tambien se requiere que ese perfil pueda completar `prokey_ref` en requisiciones `liquidada`, dejando claro quien hizo el registro.
- Decision:
  - Agregar el rol `logistica` como extension de `user` con visibilidad global en `/mis-requisiciones` y acceso de solo consulta al detalle/PDF de cualquier requisicion.
  - Permitir que `logistica` complete `prokey_ref` en requisiciones `liquidada`, sin abrir permisos de aprobacion o bodega.
  - Persistir actor y fecha de la ultima actualizacion de `prokey_ref` dentro de la requisicion.
- Motivo:
  - Evita usar roles mas poderosos solo para consulta transversal.
  - Mantiene trazabilidad clara de cierres administrativos sin tocar cantidades ni flujo operativo.
- Alternativas descartadas:
  - Reutilizar `aprobador` o `admin` para funciones de auditoria.
  - Permitir a cualquier `user` editar `prokey_ref` de requisiciones ajenas.
- Impacto:
  - Nuevo rol disponible en administracion de usuarios.
  - `/mis-requisiciones` muestra vista global solo para `logistica`.
  - El detalle registra nombre/rol/fecha del usuario que actualizo la referencia Prokey.

## ADR-012 | 2026-12-11 | Clasificacion manual obligatoria en liquidacion, sin fallback silencioso
- Contexto: un articulo sin clasificacion automatica (p. ej. `SHF - CUERPO - 2026`) mostraba el selector vacio, el frontend permitia enviar y el backend respondia "Modo de liquidacion invalido" sin identificar el articulo, perdiendo los datos de los articulos siguientes.
- Decision:
  - La clasificacion manual RETORNABLE/CONSUMIBLE sigue siendo deliberada para articulos no reconocidos; no se asigna automaticamente ni se amplian prefijos.
  - El frontend no asume RETORNABLE en filas sin modo: la fila queda como pendiente, no calcula retorno esperado ni diferencia, y bloquea el boton Liquidar.
  - El backend recorre los articulos en un unico bucle: captura los valores enviados de cada articulo, los valida, acumula sus errores en `item_validation_errors` y continua con las filas restantes. No hay retornos anticipados: solo responde despues de procesar todos los articulos, de modo que un error no hace perder los datos de los siguientes.
  - Los mensajes de validacion que el servidor devuelve tras un POST rechazado (resumen y lista por articulo) se marcan en el HTML y el frontend los oculta solo para articulos que el usuario edito y que el frontend verifica como validos (tipo elegido, cobertura, enteros, cantidades completas y no negativas). Los demas mensajes del servidor, como contrasena incorrecta o confirmacion de diferencias, no se ocultan.
  - Un modo vacio y un modo invalido enviado manualmente tienen mensajes distintos.
- Alternativas descartadas:
  - Asignar RETORNABLE por defecto a articulos desconocidos.
  - Reconocer `SHF` como prefijo para resolver el caso puntual.
- Impacto:
  - Ninguna regla de cobertura, retorno esperado, confirmacion de diferencias, contrasena, estados o ProKey cambia.
  - Sin cambios de esquema de base de datos.

## ADR-013 | 2026-12-23 | Versionado de estaticos por hash de contenido
- Contexto: `/static` se sirve sin `Cache-Control` y los CSS se enlazaban sin version, por lo que el navegador podia seguir usando un archivo anterior tras una actualizacion (ocurrio con `theme.css` en UX-LIQ-02). `app.js` dependia de un `?v=8.0` manual repetido en 7 plantillas.
- Decision:
  - `app/static_assets.py` genera `/static/<ruta>?v=<12 caracteres del SHA-256>`; las plantillas usan `{{ static_url('ruta') }}`.
  - Los hashes se calculan al iniciar y quedan en memoria. En cada uso solo se consultan fecha y tamano del archivo; el contenido se relee unicamente si cambiaron.
  - Mismo comportamiento en desarrollo y produccion, sin variable de entorno: `uvicorn --reload` solo vigila `.py`, y un modo por entorno podria quedar mal configurado.
  - Un recurso ausente devuelve la URL sin version y registra un aviso, sin romper la pagina.
- Alternativas descartadas:
  - Version manual: depende de recordarla.
  - `Cache-Control: no-cache` en `/static`: funciona, pero revalida cada recurso en cada carga.
  - Hash solo al iniciar: en desarrollo obligaria a reiniciar tras cada cambio de CSS/JS.
- Impacto:
  - Regla: no escribir `/static/...` directamente en plantillas (lo vigila `tests/test_static_assets.py`).
  - Sin dependencias nuevas ni cambios de logica de negocio, rutas o cabeceras HTTP.
  - Las fuentes referenciadas dentro de los CSS de `static/vendor/fonts` no se versionan; si se reemplaza una, debe cambiar su nombre.
