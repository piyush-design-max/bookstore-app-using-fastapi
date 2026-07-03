from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel
from datetime import date

from . import models
from .database import engine, get_db
from sqlalchemy.orm import Session

models.Base.metadata.create_all(bind=engine)

app = FastAPI()


class addbooktolib(BaseModel):
    book_name: str
    author: str


class registermemeber(BaseModel):
    member_name: str
    member_email: str


class borrow(BaseModel):
    member_name: str
    member_email: str
    book_name: str
    borrow_date: date
    return_date: date


class _return(BaseModel):
    member_name: str
    member_email: str
    book_name: str


class history(BaseModel):
    member_name: str
    member_email: str


# POST /books — add a book
# GET /books — list all books
# GET /books/available — only books where available=True (new SQL practice)
# POST /members — register a member
# POST /borrow — member borrows a book (creates a borrow_record, sets book's available=False)
# POST /return/{borrow_id} — returns a book (sets available=True, sets return_date)
# GET /members/{id}/history — all books a member has ever borrowed (this needs a JOIN — first time you'll write one)


@app.post("/addbook", status_code=status.HTTP_201_CREATED)
def addbook(newbookdata: addbooktolib, db: Session = Depends(get_db)):
    data = models.books(**newbookdata.dict())
    db.add(data)
    db.commit()
    db.refresh(data)
    return {"book added successfully": data}


@app.get("/allbooks")
def allbooks(db: Session = Depends(get_db)):
    data = db.query(models.books).all()
    return {"list": data}


@app.get("/allbooks/available")
def books_available(db: Session = Depends(get_db)):
    data = db.query(models.books).filter_by(available=True).all()
    if not data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"none of the books are now available")

    return {"list": data}


@app.post("/register", status_code=status.HTTP_201_CREATED)
def register(regmember: registermemeber, db: Session = Depends(get_db)):
    data = models.members(**regmember.dict())
    db.add(data)
    db.commit()
    return {"user registered": f"details {data}"}


@app.post("/borrow")
def borrow(borrow: borrow, db: Session = Depends(get_db)):
    user = db.query(models.members).filter_by(member_name=borrow.member_name, member_email=borrow.member_email).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"user does not exist")
    id = user.id
    book = db.query(models.books).filter_by(book_name=borrow.book_name).first()

    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"book does not exists")
    if book.available == False:
        return {"book not available"}
    book_id = book.id

    new_record = models.borrow_records(book_id=book_id, user_id=id, borrow_date=borrow.borrow_date,
                                       return_date=borrow.return_date)
    book.available = False
    db.add(new_record)
    db.commit()
    return {"book successfully borrowed": f"details: {new_record}"}


@app.delete("/return", status_code=status.HTTP_204_NO_CONTENT)
def returnn(_return: _return, db: Session = Depends(get_db)):
    user = db.query(models.members).filter_by(member_name=_return.member_name,
                                              member_email=_return.member_email).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"user does not exist")
    book = db.query(models.books).filter_by(book_name=_return.book_name).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"book does not exists")
    id = user.id
    book_id = book.id
    db.query(models.borrow_records).filter_by(user_id=id, book_id=book_id).delete(synchronize_session=False)
    book.available = True
    db.commit()
    return {"books returned successfully"}


@app.get("/members/history")
def history(his: history, db: Session = Depends(get_db)):
    user = db.query(models.members).filter_by(member_name=his.member_name, member_email=his.member_email).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"user does not exist")
    user_id = user.id
    borrowlist = db.query(models.borrow_records).filter_by(user_id=user_id).all()
    if not borrowlist:
        return {"no book borrowed"}
    booklist = []
    for eachbook in borrowlist:
        booklist.append(db.query(models.books).filter_by(id=eachbook.book_id).first().book_name)
    return {"books borrowed ": booklist}
