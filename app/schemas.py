from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel
from datetime import date

from . import models
from .database import engine, get_db
from sqlalchemy.orm import Session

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