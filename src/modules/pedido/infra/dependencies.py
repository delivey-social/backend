from collections.abc import AsyncIterator
from typing import Annotated
from uuid import UUID

from fastapi import Depends

from src.modules.pedido.infra.sqlalchemy_repo import SQLAlchemyPedidoRepository
from src.modules.restaurante.infra.dependencies import (
    SessionDependency,
    get_menu_service,
    get_restaurante_service,
)
from src.modules.restaurante.menu_service import MenuService
from src.modules.restaurante.service import RestauranteService

from ..domain.repository import PedidoRepository
from ..service import PedidoService
from ..types import UserGateway
from .gateway_impl import RestauranteGatewayImplementation


async def get_pedido_repo(
    session: SessionDependency,
) -> AsyncIterator[PedidoRepository]:
    try:
        yield SQLAlchemyPedidoRepository(session)
        await session.commit()
    except Exception:
        await session.rollback()
        raise


class DummyUserGateway(UserGateway):
    async def exists(self, user_id: UUID) -> bool:
        return True


async def get_pedido_service(
    restaurante_service: Annotated[
        RestauranteService, Depends(get_restaurante_service)
    ],
    menu_service: Annotated[MenuService, Depends(get_menu_service)],
    pedido_repository: Annotated[PedidoRepository, Depends(get_pedido_repo)],
) -> PedidoService:
    return PedidoService(
        pedido_repository,
        DummyUserGateway(),
        RestauranteGatewayImplementation(restaurante_service, menu_service),
    )
