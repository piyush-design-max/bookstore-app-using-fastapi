
from .database import Base
from sqlalchemy import Column, Integer, String, Boolean, TIMESTAMP, text, ForeignKey, Date


class books(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, nullable=False)
    book_name = Column(String, nullable=False)
    author = Column(String, nullable=False)
    available = Column(Boolean, server_default='True', nullable=False)


class members(Base):
    __tablename__ = "member_data"
    id = Column(Integer, primary_key=True, nullable=False)
    member_name = Column(String, nullable=False)
    member_email = Column(String, nullable=False, unique=True)


class borrow_records(Base):
    __tablename__ = "borrow_records"
    id = Column(Integer, primary_key=True, nullable=False)
    book_id = Column(Integer, ForeignKey("books.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("member_data.id"), nullable=False)
    borrow_date = Column(Date, nullable=False)
    return_date = Column(Date, nullable=False)
