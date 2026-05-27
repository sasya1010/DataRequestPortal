import streamlit as st
from services.mongo_service import MongoService
import pandas as pd

mongo_service = MongoService()


def app():
    st.title("List Connections")
    
    connections = mongo_service.get_connections_all()
    
    if connections is None:
        st.error("Database not found")
        return
    
    connections_df = pd.DataFrame(connections)
    print(connections_df)
    connections_df = connections_df.rename(columns={'connectionType': 'Type', 'database': 'Database'})
    connections_df = connections_df[['Type', 'Database', 'host', 'port']]
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("List PostgreSQL")
        postgres_connections = connections_df[connections_df['Type'] == "postgresql"]
        postgres_connections['port'] = postgres_connections['port'].astype(str)
        st.dataframe(postgres_connections, hide_index=True, use_container_width=True)
    
    with col2:
        st.subheader("List Elasticsearch")
        elastic_connections = connections_df[connections_df['Type'] == "elasticsearch"]
        elastic_connections['port'] = elastic_connections['port'].astype(str)
        elastic_connections = elastic_connections.drop('Database', axis=1)
        st.dataframe(elastic_connections, hide_index=True, use_container_width=True)

        
if __name__ == "__main__":
    app()