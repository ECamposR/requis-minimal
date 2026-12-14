import json
from datetime import datetime, timedelta
from unittest.mock import patch

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import Session, sessionmaker

from app.auth import hash_password
from app.crud import (
    agregar_item_db,
    calcular_alertas_item,
    marcar_liquidada_en_prokey,
    puede_liquidar,
    transicionar_requisicion,
)
from app.main import (
    build_home_cards,
    calcular_diferencias_liquidacion,
    detalle_requisicion,
    editar_prokey_ref_form,
    editar_prokey_ref_guardar,
    liquidar_en_prokey,
    liquidar_form,
    liquidar_guardar,
)
from app.models import Base, CatalogoItem, Item, Requisicion, Usuario

TEST_DB_URL = "sqlite://"


def fixed_datetime_class(fixed_now: datetime):
    class FixedDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            if tz is None:
                return fixed_now
            if fixed_now.tzinfo is None:
                return fixed_now.replace(tzinfo=tz)
            return fixed_now.astimezone(tz)

    return FixedDateTime


@pytest.fixture
def test_engine():
    engine = create_engine(
        TEST_DB_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    testing_session_local = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    with testing_session_local() as seed_db:
        seed_db.add_all(
            [
                Usuario(
                    username="user.ops",
                    password=hash_password("pass123"),
                    nombre="Usuario Ops",
                    rol="user",
                    departamento="Operaciones",
                ),
                Usuario(
                    username="aprob.ops",
                    password=hash_password("pass123"),
                    nombre="Aprobador Ops",
                    rol="aprobador",
                    departamento="Operaciones",
                ),
                Usuario(
                    username="logistica.1",
                    password=hash_password("pass123"),
                    nombre="Logistica Uno",
                    rol="logistica",
                    departamento="Admon",
                ),
                Usuario(
                    username="bodega.1",
                    password=hash_password("pass123"),
                    nombre="Bodega Uno",
                    rol="bodega",
                    departamento="Bodega",
                ),
                Usuario(
                    username="admin.1",
                    password=hash_password("pass123"),
                    nombre="Admin Uno",
                    rol="admin",
                    departamento="Admon",
                ),
                Usuario(
                    username="jefe.bodega",
                    password=hash_password("pass123"),
                    nombre="Jefe Bodega",
                    rol="jefe_bodega",
                    departamento="Bodega",
                ),
                Usuario(
                    username="user.otro",
                    password=hash_password("pass123"),
                    nombre="Usuario Otro",
                    rol="user",
                    departamento="Operaciones",
                ),
            ]
        )
        seed_db.add_all(
            [
                CatalogoItem(nombre="CONCENTRADO SHF", activo=True, permite_decimal=True),
                CatalogoItem(nombre="LIQUIDO CONCENTRADO DESODORIZADOR", activo=True, permite_decimal=True),
            ]
        )
        seed_db.commit()

    try:
        yield engine
    finally:
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture
def db_session(test_engine):
    testing_session_local = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    db = testing_session_local()
    try:
        yield db
    finally:
        db.close()


class DummyRequest:
    def __init__(self, data: dict[str, str]):
        self._data = data
        self.url = type("URL", (), {"path": "/liquidar/test"})()
        self.query_params: dict[str, str] = {}

    async def form(self):
        return self._data


@pytest.fixture
def anyio_backend():
    return "asyncio"


def create_req_entregada(
    db_session: Session,
    *,
    delivery_result: str = "completa",
    estado: str = "entregada",
    cantidad: float = 10.0,
    cantidad_entregada: float | None = None,
    descripcion: str = "Item Test",
) -> Requisicion:
    user = db_session.query(Usuario).filter(Usuario.username == "user.ops").first()
    aprob = db_session.query(Usuario).filter(Usuario.username == "aprob.ops").first()
    bode = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    req = Requisicion(
        folio=f"REQ-LIQ-{datetime.now().timestamp()}",
        solicitante_id=user.id,
        departamento="Operaciones",
        estado=estado,
        justificacion="Test liquidacion",
        approved_by=aprob.id,
        approved_at=datetime.now(),
        delivered_by=bode.id if estado in ("entregada", "no_entregada", "liquidada", "liquidada_en_prokey") else None,
        delivered_at=datetime.now() if estado in ("entregada", "no_entregada", "liquidada", "liquidada_en_prokey") else None,
        delivered_to="Cliente Test" if estado in ("entregada", "no_entregada", "liquidada", "liquidada_en_prokey") else None,
        delivery_result=delivery_result if estado in ("entregada", "no_entregada", "liquidada", "liquidada_en_prokey") else None,
    )
    db_session.add(req)
    db_session.commit()
    db_session.refresh(req)
    db_session.add(
        Item(
            requisicion_id=req.id,
            descripcion=descripcion,
            cantidad=cantidad,
            cantidad_entregada=cantidad if cantidad_entregada is None else cantidad_entregada,
            unidad="unidad",
        )
    )
    db_session.commit()
    db_session.refresh(req)
    return req


def get_item(db_session: Session, req: Requisicion) -> Item:
    return db_session.query(Item).filter(Item.requisicion_id == req.id).first()


def test_puede_liquidar_requisicion_entregada_completa(db_session: Session):
    req = create_req_entregada(db_session, delivery_result="completa")
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    assert puede_liquidar(req, bodega) is True


def test_puede_liquidar_rechaza_estado_aprobada(db_session: Session):
    req = create_req_entregada(db_session, estado="aprobada")
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    assert puede_liquidar(req, bodega) is False


def test_puede_liquidar_rechaza_no_entregada(db_session: Session):
    req = create_req_entregada(db_session, estado="no_entregada", delivery_result="no_entregada")
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    assert puede_liquidar(req, bodega) is False


def test_transicionar_requisicion_permite_estado_no_entregada(db_session: Session):
    req = create_req_entregada(db_session, estado="preparado")
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()

    updated = transicionar_requisicion(
        db_session,
        req,
        nuevo_estado="no_entregada",
        actor_id=bodega.id,
        delivery_comment="Sin inventario",
    )

    assert updated.estado == "no_entregada"
    assert updated.delivered_by == bodega.id
    assert updated.delivered_at is not None
    assert updated.delivery_result == "no_entregada"
    assert updated.delivery_comment == "Sin inventario"
    assert updated.delivered_to is None
    assert updated.recibido_por_id is None


def test_puede_liquidar_rechaza_rol_user(db_session: Session):
    req = create_req_entregada(db_session, delivery_result="completa")
    user = db_session.query(Usuario).filter(Usuario.username == "user.ops").first()
    assert puede_liquidar(req, user) is False


def test_agregar_item_db_persiste_contexto_operacion(db_session: Session):
    user = db_session.query(Usuario).filter(Usuario.username == "user.ops").first()
    req = Requisicion(
        folio=f"REQ-CTX-{datetime.now().timestamp()}",
        solicitante_id=user.id,
        departamento="Operaciones",
        estado="pendiente",
        justificacion="Test contexto",
        created_at=datetime.now(),
    )
    db_session.add(req)
    db_session.commit()
    db_session.refresh(req)

    item = agregar_item_db(
        db_session,
        req.id,
        descripcion="MOPA AZUL",
        cantidad=2,
        contexto_operacion="instalacion_inicial",
    )

    assert item.contexto_operacion == "instalacion_inicial"


@pytest.mark.anyio
async def test_liquidar_flujo_feliz_sin_alertas(db_session: Session):
    req = create_req_entregada(db_session, delivery_result="completa", cantidad=10)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    response = await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "2",
                f"qty_used_{item.id}": "8",
                f"qty_left_{item.id}": "2",
                f"mode_{item.id}": "CONSUMIBLE",
                f"note_{item.id}": "",
                "prokey_ref": "PK-001",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
                "liquidation_comment": "",
            }
        ),
        current_user=bodega,
        db=db_session,
    )
    assert response.status_code == 303
    db_session.refresh(req)
    db_session.refresh(item)
    assert req.estado == "pendiente_prokey"
    assert req.prokey_ref == "PK-001"
    assert json.loads(item.liquidation_alerts) == []


@pytest.mark.anyio
async def test_liquidar_con_faltante(db_session: Session):
    req = create_req_entregada(db_session, cantidad=5)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "1",
                f"qty_used_{item.id}": "3",
                f"qty_left_{item.id}": "2",
                f"mode_{item.id}": "RETORNABLE",
                f"note_{item.id}": "",
                "prokey_ref": "PK-002",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
                "liquidation_comment": "",
            }
        ),
        current_user=bodega,
        db=db_session,
    )
    db_session.refresh(item)
    alertas = json.loads(item.liquidation_alerts)
    assert any(a["type"] == "ALERTA_FALTANTE" and a["severity"] == "warn" for a in alertas)


@pytest.mark.anyio
async def test_liquidar_con_retorno_extra(db_session: Session):
    req = create_req_entregada(db_session, cantidad=3)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    response = await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "5",
                f"qty_used_{item.id}": "0",
                f"qty_left_{item.id}": "3",
                f"mode_{item.id}": "RETORNABLE",
                f"note_{item.id}": "",
                "prokey_ref": "PK-003",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
                "liquidation_comment": "",
            }
        ),
        current_user=bodega,
        db=db_session,
    )
    assert response.status_code == 303
    db_session.refresh(req)
    db_session.refresh(item)
    assert req.estado == "finalizada_sin_prokey"
    tipos = {a["type"] for a in json.loads(item.liquidation_alerts)}
    assert {"ALERTA_SOBRANTE", "ALERTA_RETORNO_EXTRA"}.issubset(tipos)


@pytest.mark.anyio
async def test_liquidar_salida_sin_soporte(db_session: Session):
    req = create_req_entregada(db_session, cantidad=2)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    response = await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "0",
                f"qty_used_{item.id}": "3",
                f"qty_left_{item.id}": "0",
                f"mode_{item.id}": "RETORNABLE",
                f"note_{item.id}": "",
                "prokey_ref": "PK-004",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
                "liquidation_comment": "",
            }
        ),
        current_user=bodega,
        db=db_session,
    )
    assert response.status_code == 200
    db_session.refresh(req)
    assert req.estado == "entregada"


def test_diferencia_retornable_cuadra(db_session: Session):
    req = create_req_entregada(db_session, cantidad=5)
    item = get_item(db_session, req)
    item.qty_used = 3
    item.qty_left_at_client = 2
    item.qty_returned_to_warehouse = 5
    item.liquidation_mode = "RETORNABLE"
    alertas = calcular_alertas_item(item)
    tipos = {a["type"] for a in alertas}
    assert "ALERTA_FALTANTE" not in tipos
    assert "ALERTA_SOBRANTE" not in tipos


def test_diferencia_retornable_retorno_extra(db_session: Session):
    req = create_req_entregada(db_session, cantidad=2)
    item = get_item(db_session, req)
    item.qty_used = 1
    item.qty_left_at_client = 1
    item.qty_returned_to_warehouse = 3
    item.liquidation_mode = "RETORNABLE"
    alertas = calcular_alertas_item(item)
    tipos = {a["type"] for a in alertas}
    assert {"ALERTA_SOBRANTE", "ALERTA_RETORNO_EXTRA"}.issubset(tipos)


def test_diferencia_consumible_cuadra(db_session: Session):
    req = create_req_entregada(db_session, cantidad=5)
    item = get_item(db_session, req)
    item.qty_used = 3
    item.qty_left_at_client = 2
    item.qty_returned_to_warehouse = 2
    item.liquidation_mode = "CONSUMIBLE"
    alertas = calcular_alertas_item(item)
    tipos = {a["type"] for a in alertas}
    assert "ALERTA_FALTANTE" not in tipos
    assert "ALERTA_SOBRANTE" not in tipos


def test_diferencia_consumible_faltante(db_session: Session):
    req = create_req_entregada(db_session, cantidad=5)
    item = get_item(db_session, req)
    item.qty_used = 3
    item.qty_left_at_client = 2
    item.qty_returned_to_warehouse = 1
    item.liquidation_mode = "CONSUMIBLE"
    alertas = calcular_alertas_item(item)
    assert any(a["type"] == "ALERTA_FALTANTE" and a["severity"] == "warn" for a in alertas)


def test_salida_sin_soporte(db_session: Session):
    req = create_req_entregada(db_session, cantidad=2)
    item = get_item(db_session, req)
    item.qty_used = 2
    item.qty_left_at_client = 1
    item.qty_returned_to_warehouse = 0
    item.liquidation_mode = "CONSUMIBLE"
    alertas = calcular_alertas_item(item)
    assert any(a["type"] == "ALERTA_SALIDA_SIN_SOPORTE" and a["severity"] == "high" for a in alertas)


def test_sla_reference_at_usa_fecha_del_estado_activo(db_session: Session):
    user = db_session.query(Usuario).filter(Usuario.username == "user.ops").first()
    fixed_now = datetime(2026, 3, 26, 12, 0)
    req = Requisicion(
        folio="REQ-SLA-MODEL-01",
        solicitante_id=user.id,
        departamento="Operaciones",
        estado="aprobada",
        justificacion="SLA activo",
        created_at=datetime(2026, 3, 23, 10, 0),
        approved_at=datetime(2026, 3, 23, 11, 0),
    )

    with patch("app.models.datetime", fixed_datetime_class(fixed_now)):
        assert req.sla_reference_at == req.approved_at
        assert req.is_delayed_sla is True


def test_is_delayed_sla_no_cuenta_fin_de_semana(db_session: Session):
    user = db_session.query(Usuario).filter(Usuario.username == "user.ops").first()
    fixed_now = datetime(2026, 3, 23, 12, 0)
    req = Requisicion(
        folio="REQ-SLA-WEEKEND-01",
        solicitante_id=user.id,
        departamento="Operaciones",
        estado="aprobada",
        justificacion="SLA fin de semana",
        created_at=datetime(2026, 3, 19, 9, 0),
        approved_at=datetime(2026, 3, 20, 11, 0),
    )

    with patch("app.models.datetime", fixed_datetime_class(fixed_now)):
        assert req.sla_reference_at == req.approved_at
        assert req.is_delayed_sla is False


@pytest.mark.parametrize(
    "estado, campo_fecha",
    [
        ("rechazada", "rejected_at"),
        ("liquidada_en_prokey", "prokey_liquidada_at"),
        ("finalizada_sin_prokey", "liquidated_at"),
        ("no_entregada", "delivered_at"),
    ],
)
def test_is_delayed_sla_devuelve_false_en_estados_terminales(db_session: Session, estado: str, campo_fecha: str):
    user = db_session.query(Usuario).filter(Usuario.username == "user.ops").first()
    fixed_now = datetime(2026, 3, 26, 12, 0)
    fecha_kwargs = {campo_fecha: datetime(2026, 3, 23, 12, 0)}
    req = Requisicion(
        folio=f"REQ-SLA-TERM-{estado}",
        solicitante_id=user.id,
        departamento="Operaciones",
        estado=estado,
        justificacion="SLA terminal",
        created_at=datetime(2026, 3, 19, 12, 0),
        **fecha_kwargs,
    )

    with patch("app.models.datetime", fixed_datetime_class(fixed_now)):
        assert req.is_delayed_sla is False


def test_retornable_alerta_retorno_incompleto(db_session: Session):
    req = create_req_entregada(db_session, cantidad=3)
    item = get_item(db_session, req)
    item.qty_used = 2
    item.qty_left_at_client = 0
    item.qty_returned_to_warehouse = 2
    item.liquidation_mode = "RETORNABLE"
    alertas = calcular_alertas_item(item)
    assert any(a["type"] == "ALERTA_RETORNO_INCOMPLETO" and a["severity"] == "warn" for a in alertas)


def test_retorno_incompleto_no_aplica_en_instalacion_inicial(db_session: Session):
    req = create_req_entregada(db_session, cantidad=3)
    item = get_item(db_session, req)
    item.qty_used = 3
    item.qty_left_at_client = 0
    item.qty_returned_to_warehouse = 0
    item.liquidation_mode = "RETORNABLE"
    item.contexto_operacion = "instalacion_inicial"
    alertas = calcular_alertas_item(item)
    assert not any(a["type"] == "ALERTA_RETORNO_INCOMPLETO" for a in alertas)
    assert not any(a["type"] == "ALERTA_FALTANTE" for a in alertas)


@pytest.mark.anyio
async def test_detalle_liquidada_instalacion_inicial_retornable_no_marca_diferencia(db_session: Session):
    req = create_req_entregada(db_session, cantidad=2)
    item = get_item(db_session, req)
    item.contexto_operacion = "instalacion_inicial"
    db_session.commit()
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()

    await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "0",
                f"qty_used_{item.id}": "2",
                f"qty_not_used_{item.id}": "0",
                f"mode_{item.id}": "RETORNABLE",
                "prokey_ref": "",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )

    payload = detalle_requisicion(req.id, current_user=bodega, db=db_session)
    liq_item = payload["items"][0]
    assert liq_item["contexto_operacion"] == "instalacion_inicial"
    assert liq_item["expected_return"] == 0
    assert liq_item["difference"] == 0
    assert not any(alert["type"] == "ALERTA_FALTANTE" for alert in liq_item["liquidation_alerts"])


@pytest.mark.anyio
async def test_liquidar_no_bloquea_por_delta(db_session: Session):
    req = create_req_entregada(db_session, cantidad=5)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    response = await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "0",
                f"qty_used_{item.id}": "5",
                f"qty_left_{item.id}": "0",
                f"mode_{item.id}": "RETORNABLE",
                "prokey_ref": "PK-005",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )
    assert response.status_code == 303
    db_session.refresh(req)
    assert req.estado == "pendiente_prokey"


@pytest.mark.anyio
async def test_liquidar_permite_prokey_ref_vacio(db_session: Session):
    req = create_req_entregada(db_session)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    response = await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "1",
                f"qty_used_{item.id}": "1",
                f"qty_left_{item.id}": "9",
                f"mode_{item.id}": "RETORNABLE",
                "prokey_ref": "",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )
    assert response.status_code == 303
    db_session.refresh(req)
    assert req.estado == "pendiente_prokey"
    assert req.prokey_ref is None


@pytest.mark.anyio
async def test_no_permite_liquidar_item_incompleto_entregado_gt_0(db_session: Session):
    req = create_req_entregada(db_session, cantidad=4)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()

    response = await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "0",
                f"qty_used_{item.id}": "0",
                f"qty_not_used_{item.id}": "0",
                f"mode_{item.id}": "RETORNABLE",
                "prokey_ref": "",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )

    assert response.status_code == 200
    db_session.refresh(req)
    assert req.estado == "entregada"
    assert req.liquidated_at is None


@pytest.mark.anyio
async def test_si_permite_cuando_delivered_es_0(db_session: Session):
    req = create_req_entregada(db_session, delivery_result="parcial", cantidad=3, cantidad_entregada=0)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()

    response = await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "0",
                f"qty_used_{item.id}": "0",
                f"qty_not_used_{item.id}": "0",
                f"mode_{item.id}": "RETORNABLE",
                "prokey_ref": "",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )

    assert response.status_code == 303
    db_session.refresh(req)
    assert req.estado == "finalizada_sin_prokey"


@pytest.mark.anyio
async def test_bloquea_si_no_cubre_entregado_retornable(db_session: Session):
    req = create_req_entregada(db_session, cantidad=5)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()

    response = await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "3",
                f"qty_used_{item.id}": "3",
                f"qty_not_used_{item.id}": "0",
                f"mode_{item.id}": "RETORNABLE",
                "prokey_ref": "",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )

    assert response.status_code == 200
    db_session.refresh(req)
    assert req.estado == "entregada"


@pytest.mark.anyio
async def test_bloquea_si_no_cubre_entregado_consumible(db_session: Session):
    req = create_req_entregada(db_session, cantidad=10)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()

    response = await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "0",
                f"qty_used_{item.id}": "8",
                f"qty_not_used_{item.id}": "0",
                f"mode_{item.id}": "CONSUMIBLE",
                "prokey_ref": "",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )

    assert response.status_code == 200
    db_session.refresh(req)
    assert req.estado == "entregada"


@pytest.mark.anyio
async def test_permite_consumible_con_diferencia_si_cobertura_ok(db_session: Session):
    req = create_req_entregada(db_session, cantidad=10)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()

    response = await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "2",
                f"qty_used_{item.id}": "7",
                f"qty_not_used_{item.id}": "3",
                f"mode_{item.id}": "CONSUMIBLE",
                "prokey_ref": "",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )

    assert response.status_code == 303
    db_session.refresh(req)
    assert req.estado == "pendiente_prokey"


def test_calcular_diferencias_liquidacion_ignora_ruido_float(db_session: Session):
    req = create_req_entregada(db_session, cantidad=1)
    item = get_item(db_session, req)

    diferencias = calcular_diferencias_liquidacion(
        req,
        {
            item.id: {
                "qty_returned_to_warehouse": 0.3,
                "qty_used": 0.1,
                "qty_left_at_client": 0.2,
                "liquidation_mode": "RETORNABLE",
                "item_liquidation_note": None,
            }
        },
    )

    assert diferencias == []


@pytest.mark.anyio
async def test_liquidar_requiere_confirmacion_cuando_hay_diferencias(db_session: Session):
    req = create_req_entregada(db_session, cantidad=10)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()

    response = await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "7",
                f"qty_used_{item.id}": "8",
                f"qty_not_used_{item.id}": "2",
                f"mode_{item.id}": "CONSUMIBLE",
                "prokey_ref": "",
                "bodega_password": "pass123",
                "liquidation_comment": "Con diferencias",
            }
        ),
        current_user=bodega,
        db=db_session,
    )

    assert response.status_code == 200
    assert response.context["difference_confirmation_required"] is True
    assert response.context["difference_warning_message"].startswith("La liquidacion presenta")
    assert response.context["liquidacion_values"][item.id]["qty_returned"] == "7"
    assert response.context["liquidacion_meta"]["liquidation_comment"] == "Con diferencias"
    db_session.refresh(req)
    assert req.estado == "entregada"


@pytest.mark.anyio
async def test_liquidar_sin_diferencias_no_requiere_confirmacion(db_session: Session):
    req = create_req_entregada(db_session, cantidad=10)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()

    response = await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "4",
                f"qty_used_{item.id}": "6",
                f"qty_not_used_{item.id}": "4",
                f"mode_{item.id}": "CONSUMIBLE",
                "prokey_ref": "",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )

    assert response.status_code == 303
    db_session.refresh(req)
    assert req.estado == "pendiente_prokey"


@pytest.mark.anyio
async def test_liquidar_requiere_contrasena_bodega(db_session: Session):
    req = create_req_entregada(db_session, cantidad=10)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()

    response = await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "4",
                f"qty_used_{item.id}": "6",
                f"qty_not_used_{item.id}": "4",
                f"mode_{item.id}": "CONSUMIBLE",
                "prokey_ref": "",
            }
        ),
        current_user=bodega,
        db=db_session,
    )

    assert response.status_code == 200
    assert response.context["error_message"] == "Debes confirmar la liquidacion con tu contrasena"
    assert response.context["liquidacion_values"][item.id]["qty_used"] == "6"
    assert "bodega_password" not in response.context["liquidacion_meta"]
    db_session.refresh(req)
    assert req.estado == "entregada"


@pytest.mark.anyio
async def test_liquidar_rechaza_contrasena_bodega_incorrecta(db_session: Session):
    req = create_req_entregada(db_session, cantidad=10)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()

    response = await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "4",
                f"qty_used_{item.id}": "6",
                f"qty_not_used_{item.id}": "4",
                f"mode_{item.id}": "CONSUMIBLE",
                "prokey_ref": "",
                "bodega_password": "incorrecta",
            }
        ),
        current_user=bodega,
        db=db_session,
    )

    assert response.status_code == 200
    assert response.context["error_message"] == "La contrasena no es correcta"
    db_session.refresh(req)
    assert req.estado == "entregada"


@pytest.mark.anyio
async def test_liquidar_confirma_diferencias_y_procesa_cierre(db_session: Session):
    req = create_req_entregada(db_session, cantidad=10)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()

    response = await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "7",
                f"qty_used_{item.id}": "8",
                f"qty_not_used_{item.id}": "2",
                f"mode_{item.id}": "CONSUMIBLE",
                "prokey_ref": "",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
                "liquidation_comment": "Con diferencias",
            }
        ),
        current_user=bodega,
        db=db_session,
    )

    assert response.status_code == 303
    db_session.refresh(req)
    assert req.estado == "pendiente_prokey"


@pytest.mark.anyio
async def test_permite_consumible_faltante_totalmente_no_usado(db_session: Session):
    req = create_req_entregada(db_session, cantidad=15)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()

    response = await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "14",
                f"qty_used_{item.id}": "0",
                f"qty_not_used_{item.id}": "15",
                f"mode_{item.id}": "CONSUMIBLE",
                "prokey_ref": "",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )

    assert response.status_code == 303
    db_session.refresh(req)
    assert req.estado == "finalizada_sin_prokey"


@pytest.mark.anyio
async def test_permite_retornable_con_retorno_incompleto_pero_cobertura_ok(db_session: Session):
    req = create_req_entregada(db_session, cantidad=5)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()

    response = await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "3",
                f"qty_used_{item.id}": "3",
                f"qty_not_used_{item.id}": "2",
                f"mode_{item.id}": "RETORNABLE",
                "prokey_ref": "",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )

    assert response.status_code == 303
    db_session.refresh(req)
    db_session.refresh(item)
    assert req.estado == "pendiente_prokey"
    assert any(a["type"] == "ALERTA_RETORNO_INCOMPLETO" for a in json.loads(item.liquidation_alerts))


@pytest.mark.anyio
async def test_permite_retornable_con_retorno_extra_no_bloquea_y_alerta(db_session: Session):
    req = create_req_entregada(db_session, cantidad=5)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()

    response = await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "6",
                f"qty_used_{item.id}": "5",
                f"qty_not_used_{item.id}": "0",
                f"mode_{item.id}": "RETORNABLE",
                "prokey_ref": "",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )

    assert response.status_code == 303
    db_session.refresh(req)
    db_session.refresh(item)
    assert req.estado == "pendiente_prokey"
    tipos = {a["type"] for a in json.loads(item.liquidation_alerts)}
    assert "ALERTA_RETORNO_EXTRA" in tipos


@pytest.mark.anyio
async def test_liquidacion_rechaza_decimales_para_item_no_habilitado(db_session: Session):
    req = create_req_entregada(db_session, cantidad=5, descripcion="Item Test")
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()

    response = await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "1.5",
                f"qty_used_{item.id}": "3",
                f"qty_not_used_{item.id}": "2",
                f"mode_{item.id}": "RETORNABLE",
                "prokey_ref": "",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )

    assert response.status_code == 200
    db_session.refresh(req)
    assert req.estado == "entregada"


@pytest.mark.anyio
async def test_liquidacion_permite_decimales_para_concentrado_habilitado(db_session: Session):
    req = create_req_entregada(
        db_session,
        cantidad=2.5,
        descripcion="LIQUIDO CONCENTRADO DESODORIZADOR",
    )
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()

    response = await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "0.5",
                f"qty_used_{item.id}": "2",
                f"qty_not_used_{item.id}": "0.5",
                f"mode_{item.id}": "CONSUMIBLE",
                "prokey_ref": "",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )

    assert response.status_code == 303
    db_session.refresh(req)
    db_session.refresh(item)
    assert req.estado == "pendiente_prokey"
    assert item.qty_returned_to_warehouse == 0.5


@pytest.mark.anyio
async def test_liquidar_inmutable_no_reliquidar(db_session: Session):
    req = create_req_entregada(db_session)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    first = await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "1",
                f"qty_used_{item.id}": "1",
                f"qty_left_{item.id}": "9",
                f"mode_{item.id}": "RETORNABLE",
                "prokey_ref": "PK-006",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )
    assert first.status_code == 303
    db_session.refresh(req)
    first_ref = req.prokey_ref

    second = await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "0",
                f"qty_used_{item.id}": "10",
                f"qty_left_{item.id}": "0",
                "prokey_ref": "PK-CHANGED",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )
    assert second.status_code == 303
    db_session.refresh(req)
    assert req.estado == "pendiente_prokey"
    assert req.prokey_ref == first_ref


@pytest.mark.anyio
async def test_liquidar_rechaza_rol_no_permitido(db_session: Session):
    req = create_req_entregada(db_session)
    item = get_item(db_session, req)
    user = db_session.query(Usuario).filter(Usuario.username == "user.ops").first()
    with pytest.raises(HTTPException) as exc_info:
        await liquidar_guardar(
            req.id,
            DummyRequest(
                {
                    f"qty_returned_{item.id}": "0",
                    f"qty_used_{item.id}": "1",
                    f"qty_left_{item.id}": "1",
                    "prokey_ref": "PK-007",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
                }
            ),
            current_user=user,
            db=db_session,
        )
    assert exc_info.value.status_code == 403


@pytest.mark.anyio
async def test_detalle_liquidada_incluye_campos(db_session: Session):
    req = create_req_entregada(db_session, cantidad=5)
    item = get_item(db_session, req)
    item.contexto_operacion = "instalacion_inicial"
    db_session.commit()
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "4",
                f"qty_used_{item.id}": "2",
                f"qty_left_{item.id}": "3",
                f"mode_{item.id}": "RETORNABLE",
                f"note_{item.id}": "Retiro de equipo",
                "prokey_ref": "PK-DET-01",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
                "liquidation_comment": "Cierre liquidacion",
            }
        ),
        current_user=bodega,
        db=db_session,
    )
    db_session.refresh(req)
    payload = detalle_requisicion(req.id, current_user=bodega, db=db_session)

    assert payload["prokey_ref"] == "PK-DET-01"
    assert payload["liquidated_by_name"] == bodega.nombre
    assert payload["liquidated_at"] is not None
    assert any(t["evento"] == "Pendiente Prokey" for t in payload["timeline"])
    liq_item = payload["items"][0]
    assert "qty_returned_to_warehouse" in liq_item
    assert "qty_used" in liq_item
    assert "qty_left_at_client" in liq_item
    assert "item_liquidation_note" in liq_item
    assert "liquidation_alerts" in liq_item
    assert liq_item["contexto_operacion"] == "instalacion_inicial"


@pytest.mark.anyio
async def test_api_detalle_alertas_null_se_convierte_a_lista_vacia(db_session: Session):
    req = create_req_entregada(db_session, cantidad=10)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "2",
                f"qty_used_{item.id}": "8",
                f"qty_not_used_{item.id}": "2",
                f"mode_{item.id}": "CONSUMIBLE",
                "prokey_ref": "PK-DET-NULL-01",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )
    db_session.refresh(item)
    assert json.loads(item.liquidation_alerts) == []

    payload = detalle_requisicion(req.id, current_user=bodega, db=db_session)
    liq_item = payload["items"][0]
    assert isinstance(liq_item["liquidation_alerts"], list)
    assert liq_item["liquidation_alerts"] == []


@pytest.mark.anyio
async def test_api_detalle_incluye_retorno_incompleto(db_session: Session):
    req = create_req_entregada(db_session, cantidad=3)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "2",
                f"qty_used_{item.id}": "2",
                f"qty_not_used_{item.id}": "1",
                f"mode_{item.id}": "RETORNABLE",
                "prokey_ref": "PK-DET-INC-01",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )
    db_session.refresh(item)
    db_alertas = json.loads(item.liquidation_alerts)
    assert any(a["type"] == "ALERTA_RETORNO_INCOMPLETO" for a in db_alertas)

    payload = detalle_requisicion(req.id, current_user=bodega, db=db_session)
    liq_item = payload["items"][0]
    assert any(a.get("type") == "ALERTA_RETORNO_INCOMPLETO" for a in liq_item["liquidation_alerts"])


@pytest.mark.anyio
async def test_detalle_liquidada_campos_derivados(db_session: Session):
    req = create_req_entregada(db_session, cantidad=10)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "3",
                f"qty_used_{item.id}": "4",
                f"qty_left_{item.id}": "6",
                f"mode_{item.id}": "RETORNABLE",
                "prokey_ref": "PK-DET-02",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )
    payload = detalle_requisicion(req.id, current_user=bodega, db=db_session)
    liq_item = payload["items"][0]
    assert liq_item["qty_ocupo"] == 10
    assert liq_item["pk_ingreso_qty"] == 3
    assert liq_item["delta"] == 7


@pytest.mark.anyio
async def test_detalle_liquidada_ingreso_pk_excluye_no_usado_normal(db_session: Session):
    req = create_req_entregada(db_session, cantidad=3)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "3",
                f"qty_used_{item.id}": "1",
                f"qty_left_{item.id}": "2",
                f"mode_{item.id}": "RETORNABLE",
                "prokey_ref": "PK-DET-02B",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )
    payload = detalle_requisicion(req.id, current_user=bodega, db=db_session)
    liq_item = payload["items"][0]
    assert liq_item["returned"] == 3
    assert liq_item["used"] == 1
    assert liq_item["not_used"] == 2
    assert liq_item["pk_ingreso_qty"] == 1


@pytest.mark.anyio
async def test_detalle_liquidada_instalacion_inicial_no_genera_ingreso_pk(db_session: Session):
    req = create_req_entregada(db_session, cantidad=3)
    item = get_item(db_session, req)
    item.contexto_operacion = "instalacion_inicial"
    db_session.commit()
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "3",
                f"qty_used_{item.id}": "1",
                f"qty_left_{item.id}": "2",
                f"mode_{item.id}": "RETORNABLE",
                "prokey_ref": "PK-DET-02C",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )
    payload = detalle_requisicion(req.id, current_user=bodega, db=db_session)
    liq_item = payload["items"][0]
    assert liq_item["contexto_operacion"] == "instalacion_inicial"
    assert liq_item["pk_ingreso_qty"] == 0


@pytest.mark.anyio
async def test_liquidacion_todo_no_usado_marca_prokey_no_aplica(db_session: Session):
    req = create_req_entregada(db_session, cantidad=3)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()

    await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "3",
                f"qty_used_{item.id}": "0",
                f"qty_left_{item.id}": "3",
                f"mode_{item.id}": "RETORNABLE",
                "prokey_ref": "",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )
    db_session.refresh(req)
    payload = detalle_requisicion(req.id, current_user=bodega, db=db_session)

    assert req.estado == "finalizada_sin_prokey"
    assert req.prokey_no_aplica is True
    assert req.prokey_ref is None
    assert payload["prokey_not_applicable"] is True
    assert payload["prokey_pending"] is False


@pytest.mark.anyio
async def test_liquidada_es_solo_lectura(db_session: Session):
    req = create_req_entregada(db_session, cantidad=8)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "2",
                f"qty_used_{item.id}": "3",
                f"qty_left_{item.id}": "5",
                f"mode_{item.id}": "RETORNABLE",
                "prokey_ref": "PK-DET-03",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )
    db_session.refresh(req)
    prev_ref = req.prokey_ref

    response = await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "0",
                f"qty_used_{item.id}": "8",
                f"qty_left_{item.id}": "0",
                "prokey_ref": "PK-NEW",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )
    assert response.status_code == 303
    assert "Ya+fue+liquidada" in response.headers["location"]
    db_session.refresh(req)
    assert req.prokey_ref == prev_ref


def test_liquidar_get_redirige_si_ya_liquidada(db_session: Session):
    req = create_req_entregada(db_session, estado="pendiente_prokey")
    req.prokey_ref = "PK-LIQ"
    db_session.commit()
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()

    class ReqStub:
        session = {}

    response = liquidar_form(req.id, request=ReqStub(), current_user=bodega, db=db_session)
    assert response.status_code == 303
    assert "ya+fue+liquidada" in response.headers["location"].lower()


@pytest.mark.anyio
async def test_update_prokey_ref_permite_admin(db_session: Session):
    req = create_req_entregada(db_session, cantidad=5)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "2",
                f"qty_used_{item.id}": "2",
                f"qty_left_{item.id}": "3",
                f"mode_{item.id}": "RETORNABLE",
                "prokey_ref": "",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )
    db_session.refresh(item)
    original_qty_used = item.qty_used
    original_alerts = item.liquidation_alerts

    admin = db_session.query(Usuario).filter(Usuario.username == "admin.1").first()
    response = await editar_prokey_ref_guardar(
        req.id,
        DummyRequest({"prokey_ref": "PK-POST-001"}),
        current_user=admin,
        db=db_session,
    )
    assert response.status_code == 303
    db_session.refresh(req)
    db_session.refresh(item)
    assert req.estado == "pendiente_prokey"
    assert req.prokey_ref == "PK-POST-001"
    assert item.qty_used == original_qty_used
    assert item.liquidation_alerts == original_alerts


@pytest.mark.anyio
async def test_update_prokey_ref_permite_propietario(db_session: Session):
    req = create_req_entregada(db_session, cantidad=4)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    owner = db_session.query(Usuario).filter(Usuario.username == "user.ops").first()
    await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "1",
                f"qty_used_{item.id}": "2",
                f"qty_left_{item.id}": "2",
                f"mode_{item.id}": "RETORNABLE",
                "prokey_ref": "",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )
    response = await editar_prokey_ref_guardar(
        req.id,
        DummyRequest({"prokey_ref": "PK-OWNER-001"}),
        current_user=owner,
        db=db_session,
    )
    assert response.status_code == 303
    db_session.refresh(req)
    assert req.prokey_ref == "PK-OWNER-001"


@pytest.mark.anyio
async def test_update_prokey_ref_permite_logistica_y_registra_actor(db_session: Session):
    req = create_req_entregada(db_session, cantidad=4)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    logistica = db_session.query(Usuario).filter(Usuario.username == "logistica.1").first()
    await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "1",
                f"qty_used_{item.id}": "2",
                f"qty_left_{item.id}": "2",
                f"mode_{item.id}": "RETORNABLE",
                "prokey_ref": "",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )
    response = await editar_prokey_ref_guardar(
        req.id,
        DummyRequest({"prokey_ref": "PK-AUD-001"}),
        current_user=logistica,
        db=db_session,
    )
    assert response.status_code == 303
    db_session.refresh(req)
    assert req.prokey_ref == "PK-AUD-001"
    assert req.prokey_ref_actualizada_por == logistica.id
    assert req.prokey_ref_actualizada_at is not None


@pytest.mark.anyio
async def test_update_prokey_ref_bloquea_no_propietario(db_session: Session):
    req = create_req_entregada(db_session, cantidad=3)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    otro = db_session.query(Usuario).filter(Usuario.username == "user.otro").first()
    await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "1",
                f"qty_used_{item.id}": "1",
                f"qty_left_{item.id}": "2",
                f"mode_{item.id}": "RETORNABLE",
                "prokey_ref": "",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )
    with pytest.raises(HTTPException) as exc_info:
        await editar_prokey_ref_guardar(
            req.id,
            DummyRequest({"prokey_ref": "PK-NOPE-001"}),
            current_user=otro,
            db=db_session,
        )
    assert exc_info.value.status_code == 403


@pytest.mark.anyio
async def test_update_prokey_ref_requiere_estado_liquidada(db_session: Session):
    req = create_req_entregada(db_session, estado="entregada", cantidad=3)
    admin = db_session.query(Usuario).filter(Usuario.username == "admin.1").first()
    response = await editar_prokey_ref_guardar(
        req.id,
        DummyRequest({"prokey_ref": "PK-SHOULD-NOT-SAVE"}),
        current_user=admin,
        db=db_session,
    )
    assert response.status_code == 303
    db_session.refresh(req)
    assert req.estado == "entregada"
    assert req.prokey_ref is None


@pytest.mark.anyio
async def test_update_prokey_ref_no_permite_vacio(db_session: Session):
    req = create_req_entregada(db_session, cantidad=3)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    owner = db_session.query(Usuario).filter(Usuario.username == "user.ops").first()
    await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "1",
                f"qty_used_{item.id}": "1",
                f"qty_left_{item.id}": "2",
                f"mode_{item.id}": "RETORNABLE",
                "prokey_ref": "",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )
    response = await editar_prokey_ref_guardar(
        req.id,
        DummyRequest({"prokey_ref": "  "}),
        current_user=owner,
        db=db_session,
    )
    assert response.status_code == 303
    assert f"/requisiciones/{req.id}/prokey-ref" in response.headers["location"]
    db_session.refresh(req)
    assert req.prokey_ref is None


@pytest.mark.anyio
async def test_api_detalle_refleja_prokey_ref_actualizado(db_session: Session):
    req = create_req_entregada(db_session, cantidad=3)
    item = get_item(db_session, req)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    admin = db_session.query(Usuario).filter(Usuario.username == "admin.1").first()
    await liquidar_guardar(
        req.id,
        DummyRequest(
            {
                f"qty_returned_{item.id}": "1",
                f"qty_used_{item.id}": "1",
                f"qty_left_{item.id}": "2",
                f"mode_{item.id}": "RETORNABLE",
                "prokey_ref": "",
                "bodega_password": "pass123",
                "confirmar_diferencias": "1",
            }
        ),
        current_user=bodega,
        db=db_session,
    )
    await editar_prokey_ref_guardar(
        req.id,
        DummyRequest({"prokey_ref": "PK-API-001"}),
        current_user=admin,
        db=db_session,
    )
    payload = detalle_requisicion(req.id, current_user=admin, db=db_session)
    assert payload["prokey_ref"] == "PK-API-001"
    assert payload["prokey_ref_actualizada_por_nombre"] == admin.nombre
    assert payload["prokey_ref_actualizada_por_rol"] == admin.rol
    assert payload["prokey_ref_actualizada_at"] is not None


def test_update_prokey_ref_get_form_permitido(db_session: Session):
    req = create_req_entregada(db_session, estado="pendiente_prokey")
    owner = db_session.query(Usuario).filter(Usuario.username == "user.ops").first()

    class ReqStub:
        session = {}
        url = type("URL", (), {"path": "/requisiciones/1/prokey-ref"})()
        query_params: dict[str, str] = {}

    response = editar_prokey_ref_form(req.id, request=ReqStub(), current_user=owner, db=db_session)
    assert response.status_code == 200


def test_marcar_liquidada_en_prokey_ok(db_session: Session):
    req = create_req_entregada(db_session, estado="pendiente_prokey")
    jefe = db_session.query(Usuario).filter(Usuario.username == "jefe.bodega").first()

    updated = marcar_liquidada_en_prokey(db_session, req.id, jefe.id)

    assert updated.estado == "liquidada_en_prokey"
    assert updated.prokey_liquidada_por == jefe.id
    assert updated.prokey_liquidada_at is not None


def test_marcar_liquidada_en_prokey_requiere_estado_pendiente_prokey(db_session: Session):
    req = create_req_entregada(db_session, estado="entregada")
    jefe = db_session.query(Usuario).filter(Usuario.username == "jefe.bodega").first()

    with pytest.raises(ValueError) as exc_info:
        marcar_liquidada_en_prokey(db_session, req.id, jefe.id)
    assert "estado pendiente_prokey" in str(exc_info.value).lower()


def test_marcar_liquidada_en_prokey_bloquea_caso_no_aplica(db_session: Session):
    req = create_req_entregada(db_session, estado="pendiente_prokey")
    req.prokey_no_aplica = True
    db_session.commit()
    jefe = db_session.query(Usuario).filter(Usuario.username == "jefe.bodega").first()

    with pytest.raises(ValueError) as exc_info:
        marcar_liquidada_en_prokey(db_session, req.id, jefe.id)
    assert "no requiere confirmacion en prokey" in str(exc_info.value).lower()


def test_marcar_liquidada_en_prokey_es_inmutable(db_session: Session):
    req = create_req_entregada(db_session, estado="pendiente_prokey")
    jefe = db_session.query(Usuario).filter(Usuario.username == "jefe.bodega").first()
    bode = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()

    marcar_liquidada_en_prokey(db_session, req.id, jefe.id)
    db_session.refresh(req)
    assert req.estado == "liquidada_en_prokey"

    with pytest.raises(ValueError):
        transicionar_requisicion(db_session, req, nuevo_estado="entregada", actor_id=bode.id)


def test_marcar_liquidada_en_prokey_permite_admin_y_jefe_bodega(db_session: Session):
    req = create_req_entregada(db_session, estado="pendiente_prokey")
    admin = db_session.query(Usuario).filter(Usuario.username == "admin.1").first()
    bode = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    aprob = db_session.query(Usuario).filter(Usuario.username == "aprob.ops").first()

    response = liquidar_en_prokey(req.id, current_user=admin, db=db_session)
    assert response.status_code == 303
    db_session.refresh(req)
    assert req.estado == "liquidada_en_prokey"

    req2 = create_req_entregada(db_session, estado="pendiente_prokey")

    with pytest.raises(HTTPException) as exc_bode:
        liquidar_en_prokey(req2.id, current_user=bode, db=db_session)
    assert exc_bode.value.status_code == 403

    with pytest.raises(HTTPException) as exc_aprob:
        liquidar_en_prokey(req2.id, current_user=aprob, db=db_session)
    assert exc_aprob.value.status_code == 403


def test_detalle_liquidada_en_prokey_incluye_campos(db_session: Session):
    req = create_req_entregada(db_session, estado="pendiente_prokey")
    jefe = db_session.query(Usuario).filter(Usuario.username == "jefe.bodega").first()
    owner = db_session.query(Usuario).filter(Usuario.username == "user.ops").first()

    marcar_liquidada_en_prokey(db_session, req.id, jefe.id)
    payload = detalle_requisicion(req.id, current_user=owner, db=db_session)

    assert payload["estado"] == "liquidada_en_prokey"
    assert payload["prokey_liquidada_at"] is not None
    assert payload["prokey_liquidado_por_nombre"] == jefe.nombre
    assert any((e.get("evento") or "") == "Liquidada en Prokey" for e in payload.get("timeline", []))


def test_detalle_no_entregada_no_marca_prokey_pendiente(db_session: Session):
    req = create_req_entregada(db_session, estado="no_entregada", delivery_result="no_entregada")
    owner = db_session.query(Usuario).filter(Usuario.username == "user.ops").first()

    payload = detalle_requisicion(req.id, current_user=owner, db=db_session)

    assert payload["estado"] == "no_entregada"
    assert payload["prokey_not_applicable"] is True
    assert payload["prokey_pending"] is False
    assert payload["pdf_url"] == f"/requisiciones/{req.id}/pdf"
    assert any((e.get("evento") or "") == "Cierre no entregada" for e in payload.get("timeline", []))


def test_home_cards_trata_no_entregada_como_requisicion_finalizada(db_session: Session):
    owner = db_session.query(Usuario).filter(Usuario.username == "user.ops").first()
    aprob = db_session.query(Usuario).filter(Usuario.username == "aprob.ops").first()
    bode = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()

    req = Requisicion(
        folio=f"REQ-NOENT-{datetime.now().timestamp()}",
        solicitante_id=owner.id,
        departamento="Operaciones",
        estado="no_entregada",
        justificacion="Cierre final sin entrega",
        approved_by=aprob.id,
        approved_at=datetime.now(),
        delivered_by=bode.id,
        delivered_at=datetime.now(),
        delivery_result="no_entregada",
        delivery_comment="Sin stock",
    )
    db_session.add(req)
    db_session.commit()

    cards = {card["label"]: card["value"] for card in build_home_cards(owner, db_session)}

    assert cards["Todas Mis Requisiciones"] == 1
    assert cards["Requisiciones Pendientes"] == 0
    assert cards["Requisiciones Finalizadas"] == 1


# --- Regresión: clasificación obligatoria y conservación de datos (incidencia REQ-1844) ---


def _agregar_items(db_session: Session, req: Requisicion, filas: list[tuple[str, float]]) -> None:
    for descripcion, cantidad in filas:
        db_session.add(
            Item(
                requisicion_id=req.id,
                descripcion=descripcion,
                cantidad=cantidad,
                cantidad_entregada=cantidad,
                unidad="unidad",
            )
        )
    db_session.commit()
    db_session.refresh(req)


def _item_por_descripcion(req: Requisicion, descripcion: str) -> Item:
    return next(item for item in req.items if item.descripcion == descripcion)


def _payload_liquidacion(req: Requisicion, valores: dict[str, dict[str, str]], *, password: str = "pass123") -> dict[str, str]:
    """valores: descripcion -> {returned, used, not_used, mode, note}. mode "" = sin seleccion."""
    data = {
        "prokey_ref": "",
        "liquidation_comment": "Comentario general de prueba",
        "bodega_password": password,
        "confirmar_diferencias": "0",
    }
    for item in req.items:
        v = valores[item.descripcion]
        data[f"qty_returned_{item.id}"] = v["returned"]
        data[f"qty_used_{item.id}"] = v["used"]
        data[f"qty_not_used_{item.id}"] = v["not_used"]
        data[f"mode_{item.id}"] = v.get("mode", "")
        data[f"note_{item.id}"] = v.get("note", "")
    return data


TRES_ARTICULOS = [
    ("CONCENTRADO SHF", 4),          # catalogo: tipo bloqueado CONSUMIBLE, decimal permitido
    ("SHF - CUERPO - 2026", 4),      # sin clasificacion automatica: requiere seleccion manual
    ("Articulo Final Prueba", 4),    # sin clasificacion automatica, con seleccion valida
]


def _req_tres_articulos(db_session: Session) -> Requisicion:
    req = create_req_entregada(db_session, cantidad=TRES_ARTICULOS[0][1], descripcion=TRES_ARTICULOS[0][0])
    _agregar_items(db_session, req, TRES_ARTICULOS[1:])
    return req


@pytest.mark.anyio
async def test_modo_vacio_en_articulo_intermedio_rechaza_e_identifica_articulo(db_session: Session):
    req = _req_tres_articulos(db_session)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    shf = _item_por_descripcion(req, "CONCENTRADO SHF")
    cuerpo = _item_por_descripcion(req, "SHF - CUERPO - 2026")
    final = _item_por_descripcion(req, "Articulo Final Prueba")

    data = _payload_liquidacion(
        req,
        {
            "CONCENTRADO SHF": {"returned": "1", "used": "3", "not_used": "1", "mode": "CONSUMIBLE"},
            "SHF - CUERPO - 2026": {"returned": "2", "used": "2", "not_used": "2", "mode": "", "note": "nota intermedia"},
            "Articulo Final Prueba": {"returned": "4", "used": "1", "not_used": "3", "mode": "RETORNABLE", "note": "nota final"},
        },
    )
    response = await liquidar_guardar(req.id, DummyRequest(data), current_user=bodega, db=db_session)

    assert response.status_code == 200
    assert response.context["item_incompletos"] == [cuerpo.id]
    mensaje = response.context["item_validation_errors"][cuerpo.id]
    assert "SHF - CUERPO - 2026" in mensaje
    assert "RETORNABLE o CONSUMIBLE" in mensaje

    valores = response.context["liquidacion_values"]
    assert valores[shf.id]["mode"] == "CONSUMIBLE"
    assert valores[shf.id]["qty_used"] == "3"
    assert valores[cuerpo.id]["qty_returned"] == "2"
    assert valores[cuerpo.id]["note"] == "nota intermedia"
    assert valores[final.id]["qty_returned"] == "4"
    assert valores[final.id]["mode"] == "RETORNABLE"
    assert valores[final.id]["note"] == "nota final"
    assert response.context["liquidacion_meta"]["liquidation_comment"] == "Comentario general de prueba"

    db_session.refresh(req)
    assert req.estado == "entregada"
    assert req.liquidated_at is None
    assert all(item.liquidation_mode is None for item in req.items)


@pytest.mark.anyio
async def test_varios_articulos_sin_clasificacion_se_listan_todos(db_session: Session):
    req = _req_tres_articulos(db_session)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    cuerpo = _item_por_descripcion(req, "SHF - CUERPO - 2026")
    final = _item_por_descripcion(req, "Articulo Final Prueba")

    data = _payload_liquidacion(
        req,
        {
            "CONCENTRADO SHF": {"returned": "1", "used": "3", "not_used": "1"},
            "SHF - CUERPO - 2026": {"returned": "2", "used": "2", "not_used": "2", "mode": ""},
            "Articulo Final Prueba": {"returned": "2", "used": "2", "not_used": "2", "mode": ""},
        },
    )
    response = await liquidar_guardar(req.id, DummyRequest(data), current_user=bodega, db=db_session)

    assert response.status_code == 200
    assert set(response.context["item_incompletos"]) == {cuerpo.id, final.id}
    assert "SHF - CUERPO - 2026" in response.context["item_validation_errors"][cuerpo.id]
    assert "Articulo Final Prueba" in response.context["item_validation_errors"][final.id]
    db_session.refresh(req)
    assert req.estado == "entregada"


@pytest.mark.anyio
async def test_modo_invalido_enviado_directamente_se_rechaza(db_session: Session):
    req = _req_tres_articulos(db_session)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    cuerpo = _item_por_descripcion(req, "SHF - CUERPO - 2026")

    data = _payload_liquidacion(
        req,
        {
            "CONCENTRADO SHF": {"returned": "1", "used": "3", "not_used": "1"},
            "SHF - CUERPO - 2026": {"returned": "4", "used": "0", "not_used": "4", "mode": "OTRO"},
            "Articulo Final Prueba": {"returned": "4", "used": "0", "not_used": "4", "mode": "RETORNABLE"},
        },
    )
    response = await liquidar_guardar(req.id, DummyRequest(data), current_user=bodega, db=db_session)

    assert response.status_code == 200
    assert response.context["item_incompletos"] == [cuerpo.id]
    assert "tipo no válido" in response.context["item_validation_errors"][cuerpo.id]
    db_session.refresh(req)
    assert req.estado == "entregada"


@pytest.mark.anyio
async def test_error_numerico_intermedio_conserva_articulos_posteriores(db_session: Session):
    req = _req_tres_articulos(db_session)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    cuerpo = _item_por_descripcion(req, "SHF - CUERPO - 2026")
    final = _item_por_descripcion(req, "Articulo Final Prueba")

    data = _payload_liquidacion(
        req,
        {
            "CONCENTRADO SHF": {"returned": "1", "used": "3", "not_used": "1", "mode": "CONSUMIBLE", "note": "shf"},
            "SHF - CUERPO - 2026": {"returned": "2", "used": "-1", "not_used": "5", "mode": "CONSUMIBLE", "note": "negativo"},
            "Articulo Final Prueba": {"returned": "4", "used": "1", "not_used": "3", "mode": "RETORNABLE", "note": "final"},
        },
    )
    response = await liquidar_guardar(req.id, DummyRequest(data), current_user=bodega, db=db_session)

    assert response.status_code == 200
    assert response.context["item_incompletos"] == [cuerpo.id]
    assert "no puede ser negativo" in response.context["item_validation_errors"][cuerpo.id]
    valores = response.context["liquidacion_values"]
    assert len(valores) == 3
    assert valores[final.id] == {"qty_returned": "4", "qty_used": "1", "qty_not_used": "3", "mode": "RETORNABLE", "note": "final"}


@pytest.mark.anyio
async def test_decimal_no_permitido_en_intermedio_conserva_posteriores(db_session: Session):
    req = _req_tres_articulos(db_session)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    cuerpo = _item_por_descripcion(req, "SHF - CUERPO - 2026")
    final = _item_por_descripcion(req, "Articulo Final Prueba")

    data = _payload_liquidacion(
        req,
        {
            "CONCENTRADO SHF": {"returned": "1", "used": "3", "not_used": "1"},
            "SHF - CUERPO - 2026": {"returned": "1.5", "used": "2", "not_used": "2", "mode": "CONSUMIBLE"},
            "Articulo Final Prueba": {"returned": "4", "used": "1", "not_used": "3", "mode": "RETORNABLE", "note": "final"},
        },
    )
    response = await liquidar_guardar(req.id, DummyRequest(data), current_user=bodega, db=db_session)

    assert response.status_code == 200
    assert response.context["item_incompletos"] == [cuerpo.id]
    assert "solo permite cantidades enteras" in response.context["item_validation_errors"][cuerpo.id]
    assert response.context["liquidacion_values"][final.id]["note"] == "final"


@pytest.mark.anyio
async def test_contrasena_no_aparece_en_contexto_ni_html_tras_error(db_session: Session):
    req = _req_tres_articulos(db_session)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()

    data = _payload_liquidacion(
        req,
        {
            "CONCENTRADO SHF": {"returned": "1", "used": "3", "not_used": "1", "mode": "CONSUMIBLE"},
            "SHF - CUERPO - 2026": {"returned": "2", "used": "2", "not_used": "2", "mode": ""},
            "Articulo Final Prueba": {"returned": "4", "used": "0", "not_used": "4", "mode": "RETORNABLE"},
        },
        password="ClaveSecretaXyz",
    )
    response = await liquidar_guardar(req.id, DummyRequest(data), current_user=bodega, db=db_session)

    assert response.status_code == 200
    assert "ClaveSecretaXyz" not in str(response.context["liquidacion_values"])
    assert "ClaveSecretaXyz" not in str(response.context["liquidacion_meta"])
    assert "ClaveSecretaXyz" not in response.body.decode("utf-8")


@pytest.mark.anyio
async def test_liquidar_correctamente_tras_seleccionar_modo_valido(db_session: Session):
    req = _req_tres_articulos(db_session)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    cuerpo = _item_por_descripcion(req, "SHF - CUERPO - 2026")

    fallido = _payload_liquidacion(
        req,
        {
            "CONCENTRADO SHF": {"returned": "1", "used": "3", "not_used": "1"},
            "SHF - CUERPO - 2026": {"returned": "4", "used": "0", "not_used": "4", "mode": ""},
            "Articulo Final Prueba": {"returned": "4", "used": "0", "not_used": "4", "mode": "RETORNABLE"},
        },
    )
    primera = await liquidar_guardar(req.id, DummyRequest(fallido), current_user=bodega, db=db_session)
    assert primera.status_code == 200
    db_session.refresh(req)
    assert req.estado == "entregada"

    correcto = _payload_liquidacion(
        req,
        {
            "CONCENTRADO SHF": {"returned": "1", "used": "3", "not_used": "1", "mode": "CONSUMIBLE"},
            "SHF - CUERPO - 2026": {"returned": "4", "used": "0", "not_used": "4", "mode": "RETORNABLE"},
            "Articulo Final Prueba": {"returned": "4", "used": "0", "not_used": "4", "mode": "RETORNABLE"},
        },
    )
    segunda = await liquidar_guardar(req.id, DummyRequest(correcto), current_user=bodega, db=db_session)

    assert segunda.status_code == 303
    db_session.refresh(req)
    assert req.estado == "pendiente_prokey"
    assert _item_por_descripcion(req, "SHF - CUERPO - 2026").liquidation_mode == "RETORNABLE"


@pytest.mark.anyio
async def test_tipo_bloqueado_por_catalogo_no_se_modifica_desde_el_post(db_session: Session):
    db_session.add(CatalogoItem(nombre="BOTELLA BLOQUEADA PRUEBA", activo=True, tipo_item="RETORNABLE"))
    db_session.commit()
    req = create_req_entregada(db_session, cantidad=2, descripcion="BOTELLA BLOQUEADA PRUEBA")
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    item = get_item(db_session, req)

    # Un POST manipulado intenta cambiar el tipo a CONSUMIBLE: el catalogo manda.
    # Con RETORNABLE el retorno esperado es used+not_used = 2, por lo que la liquidacion debe cuadrar.
    data = {
        "prokey_ref": "",
        "liquidation_comment": "",
        "bodega_password": "pass123",
        "confirmar_diferencias": "0",
        f"qty_returned_{item.id}": "2",
        f"qty_used_{item.id}": "1",
        f"qty_not_used_{item.id}": "1",
        f"mode_{item.id}": "CONSUMIBLE",
        f"note_{item.id}": "",
    }
    response = await liquidar_guardar(req.id, DummyRequest(data), current_user=bodega, db=db_session)

    assert response.status_code == 303
    db_session.refresh(item)
    assert item.liquidation_mode == "RETORNABLE"


@pytest.mark.anyio
async def test_get_formulario_marca_seleccion_de_tipo_obligatoria(db_session: Session):
    req = _req_tres_articulos(db_session)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    cuerpo = _item_por_descripcion(req, "SHF - CUERPO - 2026")

    response = liquidar_form(req.id, DummyRequest({}), current_user=bodega, db=db_session)

    html = response.body.decode("utf-8")
    assert f'name="mode_{cuerpo.id}" data-mode required' in html
    assert "data-mode-error" in html
    assert "data-mode-hint" in html


@pytest.mark.anyio
async def test_error_en_ultimo_articulo_no_escribe_ningun_articulo(db_session: Session):
    req = _req_tres_articulos(db_session)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    final = _item_por_descripcion(req, "Articulo Final Prueba")

    data = _payload_liquidacion(
        req,
        {
            "CONCENTRADO SHF": {"returned": "1", "used": "3", "not_used": "1", "mode": "CONSUMIBLE"},
            "SHF - CUERPO - 2026": {"returned": "4", "used": "0", "not_used": "4", "mode": "RETORNABLE"},
            "Articulo Final Prueba": {"returned": "4", "used": "2", "not_used": "1", "mode": ""},
        },
    )
    response = await liquidar_guardar(req.id, DummyRequest(data), current_user=bodega, db=db_session)

    assert response.status_code == 200
    assert response.context["item_incompletos"] == [final.id]
    db_session.refresh(req)
    assert req.estado == "entregada"
    assert req.liquidated_at is None
    assert all(item.liquidation_mode is None and item.qty_used is None for item in req.items)


@pytest.mark.anyio
async def test_tipo_pendiente_y_cobertura_incorrecta_se_muestran_juntos(db_session: Session):
    req = _req_tres_articulos(db_session)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    cuerpo = _item_por_descripcion(req, "SHF - CUERPO - 2026")

    data = _payload_liquidacion(
        req,
        {
            "CONCENTRADO SHF": {"returned": "1", "used": "3", "not_used": "1", "mode": "CONSUMIBLE"},
            "SHF - CUERPO - 2026": {"returned": "2", "used": "2", "not_used": "1", "mode": ""},
            "Articulo Final Prueba": {"returned": "4", "used": "1", "not_used": "3", "mode": "RETORNABLE"},
        },
    )
    response = await liquidar_guardar(req.id, DummyRequest(data), current_user=bodega, db=db_session)

    assert response.status_code == 200
    mensaje = response.context["item_validation_errors"][cuerpo.id]
    assert "requiere que selecciones su tipo" in mensaje
    assert "Debes distribuir" in mensaje


@pytest.mark.anyio
async def test_contrasena_incorrecta_conserva_valores_y_no_escribe(db_session: Session):
    req = _req_tres_articulos(db_session)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()

    datos = {
        "CONCENTRADO SHF": {"returned": "1", "used": "3", "not_used": "1", "mode": "CONSUMIBLE", "note": "nota shf"},
        "SHF - CUERPO - 2026": {"returned": "4", "used": "2", "not_used": "2", "mode": "RETORNABLE", "note": "nota cuerpo"},
        "Articulo Final Prueba": {"returned": "4", "used": "1", "not_used": "3", "mode": "RETORNABLE", "note": "nota final"},
    }
    data = _payload_liquidacion(req, datos, password="ContrasenaIncorrectaXyz")
    response = await liquidar_guardar(req.id, DummyRequest(data), current_user=bodega, db=db_session)

    assert response.status_code == 200
    assert response.context["error_message"] == "La contrasena no es correcta"
    valores = response.context["liquidacion_values"]
    assert [valores[item.id]["note"] for item in req.items] == ["nota shf", "nota cuerpo", "nota final"]
    assert "ContrasenaIncorrectaXyz" not in response.body.decode("utf-8")
    db_session.refresh(req)
    assert req.estado == "entregada"
    assert req.liquidated_at is None
    assert all(item.liquidation_mode is None and item.qty_used is None for item in req.items)


@pytest.mark.anyio
async def test_nombre_de_articulo_se_escapa_en_mensaje_de_error(db_session: Session):
    req = create_req_entregada(db_session, cantidad=2, descripcion="<img src=x onerror=alert(1)>")
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    item = req.items[0]

    data = {
        "prokey_ref": "",
        "liquidation_comment": "",
        "bodega_password": "pass123",
        "confirmar_diferencias": "0",
        f"qty_returned_{item.id}": "2",
        f"qty_used_{item.id}": "1",
        f"qty_not_used_{item.id}": "1",
        f"mode_{item.id}": "",
        f"note_{item.id}": "",
    }
    response = await liquidar_guardar(req.id, DummyRequest(data), current_user=bodega, db=db_session)
    html = response.body.decode("utf-8")

    assert response.status_code == 200
    assert "<img src=x onerror=alert(1)>" not in html
    assert "&lt;img src=x onerror=alert(1)&gt;" in html


@pytest.mark.anyio
async def test_solo_los_errores_de_validacion_llevan_marca_para_ocultarse_en_cliente(db_session: Session):
    req = _req_tres_articulos(db_session)
    bodega = db_session.query(Usuario).filter(Usuario.username == "bodega.1").first()
    validos = {
        "CONCENTRADO SHF": {"returned": "1", "used": "3", "not_used": "1", "mode": "CONSUMIBLE"},
        "SHF - CUERPO - 2026": {"returned": "4", "used": "2", "not_used": "2", "mode": "RETORNABLE"},
        "Articulo Final Prueba": {"returned": "4", "used": "1", "not_used": "3", "mode": "RETORNABLE"},
    }

    # Error de validacion por articulo: el cliente puede comprobarlo, asi que lleva marca.
    sin_tipo = {**validos, "SHF - CUERPO - 2026": {**validos["SHF - CUERPO - 2026"], "mode": ""}}
    validacion = await liquidar_guardar(
        req.id, DummyRequest(_payload_liquidacion(req, sin_tipo)), current_user=bodega, db=db_session
    )
    html_validacion = validacion.body.decode("utf-8")
    assert 'role="alert" data-server-validation-summary>' in html_validacion
    assert 'role="alert" data-server-item-errors>' in html_validacion

    # Contrasena incorrecta: el cliente no puede comprobarla, no debe poder ocultarse.
    contrasena = await liquidar_guardar(
        req.id, DummyRequest(_payload_liquidacion(req, validos, password="incorrecta")), current_user=bodega, db=db_session
    )
    html_contrasena = contrasena.body.decode("utf-8")
    assert "La contrasena no es correcta" in html_contrasena
    assert 'role="alert" data-server-validation-summary>' not in html_contrasena
    assert 'role="alert" data-server-item-errors>' not in html_contrasena
