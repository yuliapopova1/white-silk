from datetime import date
from typing import Literal

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field, model_validator

app = FastAPI(
    title="Белый шёлк",
    description="Заявки на прокат свадебных платьев. Лабораторная работа № 2.",
)


class RentalCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    clientId: int = Field(gt=0, strict=True, examples=[42])
    clientName: str = Field(min_length=2, max_length=60, examples=["Алина"])
    dressId: int = Field(gt=0, strict=True, examples=[253027])
    dressName: str = Field(min_length=2, max_length=100, examples=["Атласное платье"])
    size: int = Field(ge=38, le=60, strict=True, examples=[44])
    startDate: date = Field(examples=["2027-08-20"])
    endDate: date = Field(examples=["2027-08-22"])

    @model_validator(mode="after")
    def check_dates(self):
        if self.endDate < self.startDate:
            raise ValueError("Дата возврата не может быть раньше даты получения")
        return self


class Rental(RentalCreate):
    id: int
    status: Literal["pending", "confirmed", "cancelled"] = "pending"


rentals = [
    Rental(id=101, clientId=35, clientName="Анна", dressId=253030,
           dressName="Платье с рукавом", size=42, startDate="2027-06-04",
           endDate="2027-06-06", status="confirmed"),
    Rental(id=102, clientId=36, clientName="Мария", dressId=253953,
           dressName="Платье со шлейфом", size=46, startDate="2027-06-11",
           endDate="2027-06-13", status="pending"),
    Rental(id=103, clientId=37, clientName="Елена", dressId=253030,
           dressName="Платье с рукавом", size=44, startDate="2027-07-02",
           endDate="2027-07-04", status="cancelled"),
    Rental(id=104, clientId=38, clientName="София", dressId=253027,
           dressName="Атласное платье", size=44, startDate="2027-07-16",
           endDate="2027-07-18", status="pending"),
    Rental(id=105, clientId=39, clientName="Дарья", dressId=253953,
           dressName="Платье со шлейфом", size=48, startDate="2027-07-23",
           endDate="2027-07-25", status="confirmed"),
]


@app.get("/rentals", summary="Список заявок")
async def list_rentals(
    status: str | None = Query(None, description="pending, confirmed или cancelled"),
    limit: int | None = Query(None, ge=1, description="Максимальное число заявок"),
) -> list[Rental]:
    result = rentals
    if status is not None:
        result = [r for r in rentals if r.status == status]
    return result[:limit]


@app.get("/rentals/{rental_id}", summary="Получить заявку по номеру",
         responses={404: {"description": "Заявка не найдена"}})
async def get_rental(rental_id: int) -> Rental:
    for rental in rentals:
        if rental.id == rental_id:
            return rental
    raise HTTPException(status_code=404, detail="Заявка не найдена")


@app.post("/rentals", status_code=201, summary="Создать заявку на аренду")
async def create_rental(data: RentalCreate) -> Rental:
    new_id = max((r.id for r in rentals), default=0) + 1
    rental = Rental(id=new_id, **data.model_dump())
    rentals.append(rental)
    return rental
