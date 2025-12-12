from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# URL de conexión a la base de datos. Por defecto, SQLite.
# Para cambiar a MySQL/MariaDB: "mysql+pymysql://user:password@host:port/dbname"
# Para PostgreSQL: "postgresql://user:password@host:port/dbname"
SQLALCHEMY_DATABASE_URL = "sqlite:///./levelup.db"

# El argumento connect_args es necesario solo para SQLite
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False} if "sqlite" in SQLALCHEMY_DATABASE_URL else {}
)

# SessionLocal es la clase que usaremos para crear sesiones de base de datos.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Dependencia para obtener la sesión de base de datos."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
