"""Точка входа сервиса заказов."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from importlib.metadata import version

from fastapi import Depends, FastAPI, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Mapped, Session, mapped_column

from orders import __version__
from orders.accounts_client import ensure_account_exists
from orders.config import settings
from orders.db import Base, engine, get_session


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Сервис заказов",
    description="Заготовка.",
    version=__version__,
    lifespan=lifespan,
)


class OrderModel(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    account_id: Mapped[int]
    item: Mapped[str]
    quantity: Mapped[int]


class Order(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int | None = None
    account_id: int = Field(gt=0)
    item: str = Field(min_length=1)
    quantity: int = Field(ge=1)


@app.get("/health", tags=["Служебное"], summary="Жив ли сервис")
def health() -> dict[str, str]:
    return {
        "status": "ok",
        "service": settings.service_name,
        "version": version("orders"),
    }


@app.post("/orders", response_model=Order, status_code=status.HTTP_201_CREATED)
def create_order(payload: Order, session: Session = Depends(get_session)) -> OrderModel:
    ensure_account_exists(payload.account_id)
    order = OrderModel(**payload.model_dump())
    session.add(order)
    session.commit()
    session.refresh(order)
    return order


@app.get("/orders", response_model=list[Order], summary="Список заказов клиента")
def list_orders(
    account_id: int = Query(gt=0),
    limit: int | None = Query(default=None, ge=1),
    session: Session = Depends(get_session),
) -> list[OrderModel]:
    statement = (
        select(OrderModel)
        .where(OrderModel.account_id == account_id)
        .order_by(OrderModel.id)
        .limit(limit)
    )
    return list(session.scalars(statement))


@app.get("/orders/{order_id}", response_model=Order)
def get_order(order_id: int, session: Session = Depends(get_session)) -> OrderModel:
    order = session.get(OrderModel, order_id)
    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Заказ {order_id} не найден",
        )
    return order
