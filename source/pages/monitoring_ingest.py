import streamlit as st
from services.mongo_service import MongoService
import json
import pandas as pd

mongo_service = MongoService()

def app():
    st.title("Monitoring Ingest")
    
    with st.form(key="monitoring_ingest"):
        st.subheader("Input Form")
        user_id = st.text_input("User ID", "")
        submit = st.form_submit_button("Submit")
        
        if submit:
            if not user_id:
                st.error("Please fill field user id")
            else:
                data_request = mongo_service.get_request(user_id)
                if data_request is None:
                    st.error("User not found")
                else:
                    df = pd.DataFrame([data for data in data_request])
                    config_strings = df['config'].tolist()

                    s3_path, table_name = [], []
                    for config_str in config_strings:
                        if isinstance(config_str, str):
                            parsed_config = json.loads(config_str)
                            s3_path.append(parsed_config.get('s3Path'))
                            table_name.append(parsed_config.get('table_name'))
                        else:
                            s3_path.append(config_str.get('s3Path'))
                            table_name.append(config_str.get('table_name'))

                    df = df.reindex(['requestorName', 'typeRequest', 'status', 'statusMessage'], axis=1)
                    df = df.assign(table_name=table_name, s3_Path=s3_path)
                    df.rename(columns={'requestorName': 'Requestor Name', 'typeRequest': 'Type Request', 'status': 'Status', 'statusMessage': 'Status Message', 'table_name': 'Table Name', 's3_Path': 'S3 Path'}, inplace=True)
                    st.dataframe(df)
            
        
if __name__ == "__main__":
    app()