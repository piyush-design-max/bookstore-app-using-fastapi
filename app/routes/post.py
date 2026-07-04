from fastapi import Depends, HTTPException, status, APIRouter
from .. import models, schemas
from ..database import get_db
from sqlalchemy.orm import Session

router = APIRouter()


@router.post("/addbook", status_code=status.HTTP_201_CREATED)
def addbook(newbookdata: schemas.addbooktolib, db: Session = Depends(get_db)):
    data = models.books(**newbookdata.dict())
    db.add(data)
    db.commit()
    db.refresh(data)
    return {"book added successfully": data}


@router.get("/allbooks")
def allbooks(db: Session = Depends(get_db)):
    data = db.query(models.books).all()
    return {"list": data}


@router.get("/allbooks/available")
def books_available(db: Session = Depends(get_db)):
    data = db.query(models.books).filter_by(available=True).all()
    if not data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"none of the books are now available")

    return {"list": data}


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(regmember: schemas.registermemeber, db: Session = Depends(get_db)):
    data = models.members(**regmember.dict())
    db.add(data)
    db.commit()
    return {"user registered": f"details {data}"}


@router.post("/borrow")
def borrow(borrow: schemas.borrow, db: Session = Depends(get_db)):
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


@router.delete("/return", status_code=status.HTTP_204_NO_CONTENT)
def returnn(_return: schemas._return, db: Session = Depends(get_db)):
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


@router.get("/members/history")
def history(his: schemas.history, db: Session = Depends(get_db)):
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
