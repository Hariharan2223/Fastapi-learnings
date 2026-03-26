from fastapi import FastAPI,  Depends, HTTPException
from schemas import Todo as TodoSchema, TodoCreate
from sqlalchemy.orm import session
from database import *
from models import *

base.metadata.create_all(bind= engine)
app = FastAPI()

# Dependency for DB session 

def get_db():
    db= sessionLocal()
    try :
        yield db
    finally:
        db.close()
# POST - create TODO

@app.post("/todos", response_model=TodoSchema)
def create(todo:TodoCreate, db : session = Depends(get_db)):
    db_todo = Todo(**todo.dict())
    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    return db_todo

@app.get("/todos", response_model= list[TodoSchema])
def getTodos(db : session= Depends(get_db)):
    return db.query(Todo).all()

@app.get("/todo/{todo_id}", response_model= TodoSchema)
def getTodo(todo_id : int, db : session= Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo

@app.put("/todo/{todo_id}", response_model= TodoSchema)
def updateTodo(todo_id : int, udpated: TodoCreate, db : session= Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    for key, value in udpated.dict().items():
        setattr(todo, key, value)
    db.commit()
    db.refresh(todo)
    return todo


@app.delete("/todo/{todo_id}")
def deleteTodo(todo_id : int, db : session= Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    db.delete(todo)
    db.commit()
    return {"detail": "Todo deleted successfully"}