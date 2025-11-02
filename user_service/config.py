import os

import os

class Config:
    DEBUG = True
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_DATABASE_URI = "mssql+pyodbc://sa:Strong%4012345@localhost:1444/UserDB?driver=ODBC+Driver+17+for+SQL+Server"


    USER_SERVICE_URL = os.environ.get("USER_SERVICE_URL") or "http://127.0.0.1:5000"
    PRODUCT_SERVICE_URL = os.environ.get("PRODUCT_SERVICE_URL") or "http://127.0.0.1:5001"
    ORDER_SERVICE_URL = os.environ.get("ORDER_SERVICE_URL") or "http://127.0.0.1:5002"
