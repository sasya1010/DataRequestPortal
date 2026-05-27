from config import config
from sqlalchemy import create_engine, URL, inspect
import geopandas as gpd
from geopandas import GeoDataFrame
import pandas as pd


class PostgreService:
    def __init__(self, username=config.POSTGRE_USERNAME, password=config.POSTGRE_PASSWORD, host=config.POSTGRE_HOST, port=config.POSTGRE_PORT, database=config.POSTGRE_DATABASE):
        self.url = URL.create(
            drivername=config.POSTGRE_NAME,
            username=username,
            password=password,
            host=host,
            port=port,
            database=database,
        )
        self.engine = create_engine(self.url)
        
    def inspect(self):
        return inspect(self.engine)
    
    def get_schemas(self):
        df = pd.read_sql(
            "SELECT schema_name FROM information_schema.schemata", self.engine
        )
        return df["schema_name"].to_list()
    
    def read_geo(self, table):
        df: GeoDataFrame = gpd.read_postgis(
            f"SELECT * FROM {table}", self.engine, geom_col="geometry"
        )
        return df