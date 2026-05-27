import streamlit as st
from services.ingest_s3 import IngestS3
from services.mongo_service import MongoService
from config import config as base_config
from helpers import check_file
from services.report_webhooks import ReportWebhooks
import pandas as pd
import json
from streamlit_modal import Modal
from io import BytesIO


mongo_service = MongoService()

def app():
    st.set_page_config(
        layout="wide",
        page_title="Insert Postgresql Batch",
        page_icon="📩",
    )
    st.title("Insert File S3 to Postgresql Batch")
    modal = Modal("Input Form Confirmation", key="confirmation_modal")
    list_schemas = ['bronze', 'public', 'silver', 'gold', 'dimension', 'dimensions']
    
    with st.form(key='form_configuration'):
        st.subheader("Form S3")
        user_id = st.text_input("**User ID**", placeholder="Enter your User ID here")
        folder_name = st.text_input("Project Name", placeholder="Enter your Project Name here")
        s3_url = st.text_input("**S3 URL**", placeholder="https://host:port")
        s3_path = st.text_input("**S3 Path**", placeholder="s3://bucket-name/path")
        uploaded_file_json = st.file_uploader(
            "**Upload your Json File** *empty form S3 URL and S3 Path above if you want to upload json file", type=["json"]
        )
        type_ingest = st.selectbox("Type Ingest", options=["file", "folder"], key="type_ingest")
        file_extension = st.selectbox(
            "Extension file type ingestion", 
            options=["json", "xlsx", "csv"],
            key="file_extension"
        )
        uploaded_file = st.file_uploader(
            "**Upload your mapper file**", type=["xlsx"]
        )
        get_connections = mongo_service.get_connection("postgresql")
        if get_connections is None:
            st.error("Database not found")
            
        options_db = [db["name"] for db in get_connections]
        st.subheader("PostgreSQL Configuration")
        with st.expander("Form PostgreSQL"):
            db_name = st.selectbox("Database Name", options=options_db, key="db_name")
            if db_name:
                selected_data = next((db for db in get_connections if db["name"] == db_name), None)
                table_name = st.text_input("Table Name", placeholder="Enter your Table Name here", key="table_name")
                schema_table = st.selectbox(
                    "Schema Table", 
                    options=list_schemas, 
                    key="schema_table"
                )
                
        st.subheader("Enrichment Code Location")
        st.text(
            "(Province_code, City_code, District_code, Subdistrict_code, Polda_code, Polres_code)"
        )
        with st.expander("Form Location Code"):
            field_percolator_continent = st.text_input("Name Column Continent", placeholder="Enter your column continent here")
            field_percolator_country = st.text_input("Name Column Country", placeholder="Enter your column country here")
            field_percolator_province = st.text_input("Name Column Province", placeholder="Enter your column province here")
            field_percolator_city = st.text_input("Name Column City", placeholder="Enter your column city here")
            field_percolator_district = st.text_input("Name Column District", placeholder="Enter your column district here")
            field_percolator_subdistrict = st.text_input("Name Column Subdistrict", placeholder="Enter your column subdistrict here")
            field_percolator_polda = st.text_input("Name Column Polda", placeholder="Enter your column polda here")
            field_percolator_polres = st.text_input("Name Column Polres", placeholder="Enter your column polres here")
            field_percolator_polsek = st.text_input("Name Column Polsek", placeholder="Enter your column polsek here")
            
        submit_s3 = st.form_submit_button("📥 Submit S3")

    if submit_s3:
        if not user_id and not s3_path and not db_name and not table_name and not schema_table:
            st.error("Please fill in all the required fields.")
        
        else:
            data_user = mongo_service.get_user(user_id)
            if data_user is None:
                    st.error("User not found")
            else:
                st.session_state.data_user = data_user
                modal.open()
    
    if modal.is_open():
        with modal.container():
            data_user = st.session_state.data_user
            user_name = data_user.get("requestorName", "Unknown User")
            ingest_s3 = IngestS3(
                request_name=user_name,
                folder_name=folder_name,
                endpoint_url=s3_url
            )
            st.header(f"Hi {user_name},")
            st.subheader("Please confirm the following details :")
            st.write("**S3 Path** :", s3_path)
            st.write("**Database Name** :", db_name)
            st.write("**Table Name** :", table_name)
            st.write("**Scehma Table** :", schema_table)
            if uploaded_file_json is not None and type_ingest == "file":
                read_file, _, _, size_bytes = check_file.check_files([uploaded_file_json], delimiter=None)
                
                st.write("**Total Size File** :", f"{size_bytes}", "Bytes")
            elif type_ingest == "file":
                file_size = ingest_s3.get_data_file(s3_path)
                st.write("**Total Size File** :", str(file_size / (1024 ** 3)), "GB")
            st.divider()
            
            st.write("**Mapper** :")
            if uploaded_file is None:
                st.write("No mapping")
            else:
                df_mapper = pd.read_excel(uploaded_file)
                st.dataframe(df_mapper, hide_index=True, use_container_width=True)
            st.divider()
            
            
            if type_ingest == "folder":
                list_path = ingest_s3.get_data_batch(s3_path, file_extension)
                st.write("**Total File** :", str(len(list_path)))
                st.write("**List Path** :")
                df_path = pd.DataFrame(list_path, columns=["Path"])
                st.dataframe(df_path, hide_index=True, use_container_width=True)
            
            col1, col2 = st.columns(2)
            with col1:
                confirm = st.button("✅ Submit")
            with col2:
                cancel = st.button("❌ Cancel")
                
                
            if confirm:
                if uploaded_file is not None:
                    ingest_s3 = IngestS3(
                        request_name=user_name,
                        file_name=uploaded_file.name,
                        folder_name=folder_name,
                    )
                    buffer = BytesIO()
                    df_mapper.to_excel(buffer, index=False)
                    buffer.seek(0)
                    report_ingest_s3, name_file = ingest_s3.ingest_data(buffer)
                    if report_ingest_s3:
                        st.success(f"Success Upload Mapper S3 : {name_file}")
                    else:
                        st.error(f"Failed Upload Mapper S3 : {name_file}")

                if uploaded_file_json is not None: 
                    s3_path = None
                    s3_url = base_config.S3_ENDPOINT_URL.replace(":8000", "")

                    ingest_s3 = IngestS3(
                        request_name=user_name,
                        file_name=uploaded_file_json.name,
                        folder_name=folder_name,
                    )
                    buffer = BytesIO()
                    buffer.write(json.dumps(read_file, indent=4).encode('utf-8'))
                    buffer.seek(0)
                    report_ingest_s3, path_json_file_s3 = ingest_s3.ingest_data(buffer)
                    if report_ingest_s3:
                        st.success(f"Success Upload JSON S3 : {path_json_file_s3}")
                    else:
                        st.error(f"Failed Upload JSON S3 : {path_json_file_s3}")
                    
                config = {
                    'database_name': db_name,
                    'pg_host': selected_data["host"],
                    'pg_port': selected_data["port"],
                    'pg_username': selected_data["username"],
                    'pg_password': selected_data["password"],
                    'table_name': table_name,
                    'schema_table': schema_table,
                    's3_url': s3_url,
                    's3_path': s3_path if s3_path is not None else path_json_file_s3,
                    's3_path_mapper': name_file,
                    'type_ingest': type_ingest,
                    'file_extension': file_extension,
                    'created_by': user_name,
                    'config': {
                        'percolator': {
                            'FIELD_PERCOLATOR_CONTINENT': field_percolator_continent,
                            'FIELD_PERCOLATOR_COUNTRY': field_percolator_country,
                            'FIELD_PERCOLATOR_PROVINCE': field_percolator_province,
                            'FIELD_PERCOLATOR_CITY': field_percolator_city,
                            'FIELD_PERCOLATOR_DISTRICT': field_percolator_district,
                            'FIELD_PERCOLATOR_SUBDISTRICT': field_percolator_subdistrict,
                            'FIELD_PERCOLATOR_POLDA': field_percolator_polda,
                            'FIELD_PERCOLATOR_POLRES': field_percolator_polres,
                            'FIELD_PERCOLATOR_POLSEK': field_percolator_polsek
                        }
                    }
                }
                    
                report_ingest, ingest_service = mongo_service.ingest_data(data_config=config, user_id=user_id, type_request="upload-data-batch")
                if not report_ingest:
                    st.error("Data sudah pernah dimasukkan!")
                else:
                    data_report = {
                        "USER_NAME": user_name,
                        "TABLE_NAME": table_name,
                        "FOLDER_NAME": folder_name,
                        "S3_PATH": s3_path if s3_path is not None else path_json_file_s3,
                        "SCHEMA_TABLE": schema_table,
                        "DETAILS": "S3 into PostgreSQL BATCH",
                        "COLOR": 2123412
                    }
                    report_webhooks = ReportWebhooks()
                    report_webhooks.send_report(data_report)
                    st.success("Data berhasil dimasukkan!")
                    
                    
            elif cancel:
                modal.close()
            
            

if __name__ == "__main__":
    app()