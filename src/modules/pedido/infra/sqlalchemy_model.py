from uuid import UUID, uuid4

from sqlalchemy import Float, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.infra.sqlalchemy_base import Base
from src.modules.pedido.domain.pedido import MetodoPagamento, PedidoStatus


class OrderModel(Base):
    __tablename__ = "pedido"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(nullable=False)
    restaurant_id: Mapped[UUID] = mapped_column(nullable=False)
    items: Mapped[list["OrderItemModel"]] = relationship(
        back_populates="pedido",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    status: Mapped[PedidoStatus] = mapped_column(
        nullable=False,
        default="pending",
    )
    metodo_pagamento: Mapped[MetodoPagamento] = mapped_column(nullable=False)


class OrderItemModel(Base):
    __tablename__ = "pedido_item"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    pedido_id: Mapped[UUID] = mapped_column(ForeignKey("pedido.id"), nullable=False)
    product_id: Mapped[UUID] = mapped_column(nullable=False)
    quantity: Mapped[int] = mapped_column(nullable=False)
    price_snapshot: Mapped[float] = mapped_column(Float, nullable=False)

    pedido: Mapped["OrderModel"] = relationship(back_populates="items")
