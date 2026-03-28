from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List, Optional

from twisted.web.html import output

from .Database import Base, engine, SessionLocal
from . import models
from sqlalchemy.orm import Session

Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


app = FastAPI(title="Bug Tracker API")


# Ticket model - object ticket
class Ticket(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    status: str = "Open"


# Creating a ticket object
class TicketCreate(BaseModel):
    title: str
    description: Optional[str] = None


# Updating ticket status
class TicketUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None  # Open --> In progress --> Done


# All tickets functions :
@app.get("/")
def read_root():
    return {"status": "ok", "message": " API is running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/tickets", response_model=List[Ticket])
def list_tickets(db: Session = Depends(get_db)):
    tickets_db_rows = db.query(models.TicketDB).all()
    return [
        Ticket(
            id=ticket.id,
            title=ticket.title,
            description=ticket.description,
            status=ticket.status
        )
        for ticket in tickets_db_rows
    ]


@app.post("/tickets", response_model=Ticket)
def create_ticket(ticket: TicketCreate, db: Session = Depends(get_db)):
    new_ticket_db = models.TicketDB(
        title=ticket.title,
        description=ticket.description,
        status="OPEN"
    )
    db.add(new_ticket_db)
    db.commit()
    db.refresh(new_ticket_db)

    return Ticket(
        id=new_ticket_db.id,
        title=new_ticket_db.title,
        description=new_ticket_db.description,
        status=new_ticket_db.status,
    )

@app.get("/tickets/printing")
def print_tickets(db: Session = Depends(get_db)):
    tickets = db.query(models.TicketDB).all()
    if not tickets:
        return HTMLResponse("<pre>No tickets found</pre>")
    output = ""
    for ticket in tickets:
        output += (
            f"{ticket.id}.{ticket.title}\n"
            f"Status: {ticket.status}\n"
            f"Description: {ticket.description}\n\n"
        )
    return HTMLResponse(f"<pre>{output}</pre>")


@app.get("/tickets/{ticket_id}")
def get_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket_db = (
        db.query(models.TicketDB)
        .filter(models.TicketDB.id == ticket_id)
        .first()
    )
    if ticket_db == None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    return Ticket(
        id=ticket_db.id,
        title=ticket_db.title,
        description=ticket_db.description,
        status=ticket_db.status
    )


@app.put("/tickets/{ticket_id}", response_model=Ticket)
def update_ticket(ticket_id: int,
                  update_data: TicketUpdate,
                  db: Session = Depends(get_db)
                  ):
    ticket_db = (
        db.query(models.TicketDB)
        .filter(models.TicketDB.id == ticket_id)
        .first()
    )

    if ticket_db is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    data = update_data.model_dump(exclude_unset=True)
    for field, value in data.items():
        setattr(ticket_db, field, value)

    db.commit()
    db.refresh(ticket_db)

    return Ticket(
        id=ticket_db.id,
        title=ticket_db.title,
        description=ticket_db.description,
        status=ticket_db.status,
    )


@app.delete("/tickets/{ticket_id}")
def delete_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket_db = (
        db.query(models.TicketDB)
        .filter(models.TicketDB.id == ticket_id)
        .first()
    )
    if ticket_db is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    db.delete(ticket_db)
    db.commit()

    return {"detail": f"Ticket {ticket_id} deleted"}




