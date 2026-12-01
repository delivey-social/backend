from uuid import uuid4

import pytest
from httpx import AsyncClient, Response

from src.modules.pedido.domain.pedido import MetodoPagamento, PedidoStatus
from src.modules.pedido.types import CreatePedidoRequestItem, UpdatePedidoRequest

payload = UpdatePedidoRequest(
    status=PedidoStatus.PENDING,
    user_id=uuid4(),
    restaurant_id=uuid4(),
    items=[
        CreatePedidoRequestItem(
            product_id=uuid4(),
            quantity=2,
        )
    ],
    metodo_pagamento=MetodoPagamento.PIX,
)


@pytest.mark.anyio
async def test_update(
    admin_client: AsyncClient,
    create_pedido: Response,
):
    pedido = create_pedido.json()
    pedido_id = pedido["id"]

    response = await admin_client.put(
        f"/pedido/{pedido_id}",
        json=payload.model_dump(mode="json"),
    )

    assert response.status_code == 200


@pytest.mark.anyio
async def test_update_not_found(admin_client: AsyncClient):
    response = await admin_client.put(
        f"/pedido/{uuid4()}",
        json=payload.model_dump(mode="json"),
    )

    assert response.status_code == 404


@pytest.mark.anyio
async def test_update_result(
    admin_client: AsyncClient,
    create_pedido: Response,
):
    pedido = create_pedido.json()
    pedido_id = pedido["id"]

    response = await admin_client.put(
        f"/pedido/{pedido_id}",
        json=payload.model_dump(mode="json"),
    )

    assert response.status_code == 200
    assert response.json() == {"message": "Pedido atualizado com sucesso"}

    response = await admin_client.get(f"/pedido/{pedido_id}")

    assert response.status_code == 200

    assert response.json()["user_id"] == str(payload.user_id)
    assert response.json()["restaurant_id"] == str(payload.restaurant_id)
    assert response.json()["items"][0]["product_id"] == str(payload.items[0].product_id)
