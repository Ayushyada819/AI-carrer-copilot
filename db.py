import ssl
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

host = "gateway01.ap-southeast-1.prod.aws.tidbcloud.com"
DATABASE_URL = f"mysql+pymysql://3Q5gAbvWuoLGduE.root:yplcRVpLsb9Whkj4@{host}:4000/test"



ssl_context = ssl.create_default_context()

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    connect_args={"ssl": ssl_context}
)

SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()
