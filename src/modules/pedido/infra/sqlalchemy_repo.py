from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..domain.pedido import Pedido, PedidoItem
from ..domain.repository import PedidoRepository
from .sqlalchemy_model import OrderModel as PedidoModel


class SQLAlchemyPedidoRepository(PedidoRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_pedidos(self) -> list[Pedido]:
        result = await self.session.execute(select(PedidoModel))

        return [
            Pedido(
                id=model.id,
                user_id=model.user_id,
                restaurant_id=model.restaurant_id,
                items=[
                    PedidoItem(
                        product_id=item.product_id,
                        quantity=item.quantity,
                        price_snapshot=item.price_snapshot,
                    )
                    for item in model.items
                ],
                status=model.status,
                metodo_pagamento=model.metodo_pagamento,
            )
            for model in result.scalars().all()
        ]

    async def save(self, pedido: Pedido):
        pedido_model = PedidoModel(
            id=pedido.id,
            user_id=pedido.user_id,
            restaurant_id=pedido.restaurant_id,
            items=[
                PedidoModel.items.property.mapper.class_(
                    product_id=item.product_id,
                    quantity=item.quantity,
                    price_snapshot=item.price_snapshot,
                )
                for item in pedido.items
            ],
            status=pedido.status,
            metodo_pagamento=pedido.metodo_pagamento,
        )

        self.session.add(pedido_model)

    async def get_pedido(self, pedido_id: UUID) -> Pedido | None:
        model = await self.session.get(PedidoModel, pedido_id)

        if model is None:
            return None

        return Pedido(
            id=model.id,
            user_id=model.user_id,
            restaurant_id=model.restaurant_id,
            items=[
                PedidoItem(
                    product_id=item.product_id,
                    quantity=item.quantity,
                    price_snapshot=item.price_snapshot,
                )
                for item in model.items
            ],
            status=model.status,
            metodo_pagamento=model.metodo_pagamento,
        )

    async def delete_pedido(self, pedido_id: UUID):
        model = await self.session.get(PedidoModel, pedido_id)

        if model is not None:
            await self.session.delete(model)

    async def update_pedido(self, pedido: Pedido):
        model = await self.session.get(PedidoModel, pedido.id)

        if model is not None:
            model.user_id = pedido.user_id
            model.restaurant_id = pedido.restaurant_id
            model.metodo_pagamento = pedido.metodo_pagamento
            model.status = pedido.status

            # Clear existing items
            model.items.clear()

            # Add updated items
            for item in pedido.items:
                item_model = PedidoModel.items.property.mapper.class_(
                    product_id=item.product_id,
                    quantity=item.quantity,
                    price_snapshot=item.price_snapshot,
                )
                model.items.append(item_model)
