from fastapi import FastAPI , HTTPException
from pydantic import BaseModel
from typing import List,Optional

app = FastAPI(title="Bug Tracker API")

#Ticket model - object ticket
class Ticket(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    satus: str = "Open" #Open // In progress // Done
#Creating a ticket object
class TicketCreate(BaseModel):
    title: str
    description: Optional[str] = None
#Updating ticket status
class TicketUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None #Open --> In progress --> Done


#Managing list to manage the tickets
tickets_db: List[Ticket] = []
ticket_id = 1

#All tickets functions :
@app.get("/")
def read_root():
    return{"status":"ok","message": " API is running"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/tickets", response_model=List[Ticket])
def list_tickets():
    return tickets_db

def find_ticket_index(ticket_id: int) -> int | None:
    for index, ticket in enumerate(tickets_db):
        if ticket.id == ticket_id:
            return index
    return None

@app.post("/tickets", response_model=Ticket)
def create_ticket(ticket: TicketCreate):
    global ticket_id
    new_ticket = Ticket(
        id = ticket_id,
        title = ticket.title,
        description = ticket.description,
        satus = "OPEN"
    )
    tickets_db.append(new_ticket)
    ticket_id +=1
    return new_ticket

@app.get("/tickets/{ticket_id}")
def get_ticket(ticket_id: int):
    index = find_ticket_index(ticket_id)
    if index == None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return tickets_db[index]

@app.put("/tickets/{ticket_id}", response_model=Ticket)
def update_ticket(ticket_id: int, updates : TicketUpdate):
    index = find_ticket_index(ticket_id)
    if index == None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    ticket = tickets_db[index]
    updated_ticket = ticket.copy(update=updates.model_dump(exclude_unset=True))
    tickets_db[index] = updated_ticket
    return updated_ticket

@app.delete("/tickets/{ticket_id}")
def delete_ticket(ticket_id: int):
    index = find_ticket_index(ticket_id)
    if index == None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    deleted_ticket = tickets_db.pop(index)
    return {"detail" : f"Ticket {deleted_ticket.id} deleted"}

