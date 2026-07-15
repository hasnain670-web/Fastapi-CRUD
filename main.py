from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from models import Product
from database import session,engine
import database_models
from sqlalchemy.orm import Session

app=FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"]
)

database_models.Base.metadata.create_all(bind=engine)
@app.get('/')
def greet():
    return "Welcom to Fastapi course"

products = [
    Product(id=1,name="mobile",description="budget phone",price= 99,quantity=9),
    Product(id=2,name="laptop",description="budget laptop",price= 999,quantity=4),
    Product(id=5,name="pen",description="smart pen",price= 998,quantity=5),
    Product(id=6,name="shirts",description="smarts and fanticy",price= 499,quantity=8),
] 

def get_db():
    db=session()
    try:
        yield db
    finally:
        db.close()

def init_db():
    db=session()
    count=db.query(database_models.Product).count
    if count==0:
     for product in products:
        db.add(database_models.Product(**product.model_dump()))

     db.commit()

init_db()


@app.get("/products")
def get_all_products(db:Session= Depends(get_db)):
    db_products=db.query(database_models.Product).all()
    return db_products


@app.get("/product/{id}")
def get_products_by_id(id:int,db:Session= Depends(get_db)):
    db_product=db.query(database_models.Product).filter(database_models.Product.id==id).first()
    if db_product:
            return db_product
    return "product not found"

@app.post("/product")
def add_product(product:Product,db:Session= Depends(get_db)):
    db.add(database_models.Product(**product.model_dump()))
    db.commit()
    return product

@app.put("/product/{id}")
def update_products(id:int,product:Product,db:Session= Depends(get_db)):
    db_product=db.query(database_models.Product).filter(database_models.Product.id==id).first()
    if db_product:
        db_product.name=product.name
        db_product.description=product.description
        db_product.price=product.price
        db_product.quantity=product.quantity
        db.commit()
        return "products updated"
    else:
      return "No products found"


@app.delete("/product")
def delete_products(id:int,db:Session= Depends(get_db)):
    db_product=db.query(database_models.Product).filter(database_models.Product.id==id).first()
    if db_product:
        db.delete(db_product)
        db.commit()
    else:
        return "Products not found"
