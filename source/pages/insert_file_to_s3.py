import streamlit as st
from services.ingest_s3 import IngestS3
from services.mongo_service import MongoService
from services.report_webhooks import ReportWebhooks
import pandas as pd
from streamlit_modal import Modal
from helpers import check_file
from io import BytesIO
import json

mongo_service = MongoService()
report_webhooks = ReportWebhooks()

def parser_data(code_result: dict, name_file: str):
    return {
        "database_name": code_result.get("DATABASE_NAME"),
        "pg_host": code_result.get("POSTGRES_HOST"),
        "pg_port": code_result.get("POSTGRES_PORT"),
        "pg_username": code_result.get("POSTGRES_USERNAME"),
        "pg_password": code_result.get("POSTGRES_PASSWORD"),
        "pg_database_name": code_result.get("POSTGRES_DATABASE_NAME"),
        "table_name": code_result.get("TABLE_NAME"),
        "type_insert": code_result.get("TYPE_INSERT"),
        "s3Path": name_file,
        "createdBy": code_result.get("USER_NAME"),
        "config": {
            "percolator": {
                "FIELD_PERCOLATOR_CONTINENT": code_result[
                    "FIELD_PERCOLATOR_CONTINENT"
                ],
                "FIELD_PERCOLATOR_COUNTRY": code_result["FIELD_PERCOLATOR_COUNTRY"],
                "FIELD_PERCOLATOR_PROVINCE": code_result[
                    "FIELD_PERCOLATOR_PROVINCE"
                ],
                "FIELD_PERCOLATOR_CITY": code_result["FIELD_PERCOLATOR_CITY"],
                "FIELD_PERCOLATOR_DISTRICT": code_result[
                    "FIELD_PERCOLATOR_DISTRICT"
                ],
                "FIELD_PERCOLATOR_SUBDISTRICT": code_result[
                    "FIELD_PERCOLATOR_SUBDISTRICT"
                ],
                "FIELD_PERCOLATOR_POLDA": code_result["FIELD_PERCOLATOR_POLDA"],
                "FIELD_PERCOLATOR_POLRES": code_result["FIELD_PERCOLATOR_POLRES"],
                "FIELD_PERCOLATOR_POLSEK": code_result["FIELD_PERCOLATOR_POLSEK"],
            },
            "geo": {
                "FIELD_LATITUDE": code_result["FIELD_LATITUDE"],
                "FIELD_LONGITUDE": code_result["FIELD_LONGITUDE"],
                "FIELD_GEOSHAPE": code_result["FIELD_GEOSHAPE"],
            },
            "data_type": {
                "LIST": code_result["LIST_COLUMN"],
                "STRING": code_result["STRING_COLUMN"]
            },
            "delimiter": code_result["DELIMITER"],
        }
    }
    

def process_ingest(code_result: dict):
    data_success, data_error = [], []
    if isinstance(code_result["UPLOADED_FILES"], list):
        for uploaded_file in code_result["UPLOADED_FILES"]:
            file_details = {
                "FileName": uploaded_file.name,
                "FileType": uploaded_file.type,
                "FileSize": uploaded_file.size,
            }
            ingest_s3 = IngestS3(
                request_name=code_result["USER_NAME"],
                file_name=file_details["FileName"],
                folder_name=code_result["FOLDER_NAME"],
            )
            report_ingest_s3, name_file = ingest_s3.ingest_data(uploaded_file)
            if report_ingest_s3:
                data_success.append(name_file)
                if not code_result["POSTGRES_HOST"] and not code_result["POSTGRES_PORT"]:
                    continue
                data_result = parser_data(code_result=code_result, name_file=name_file)
                report_ingest, ingest_service = mongo_service.ingest_data(data_config=data_result, user_id=code_result["USER_ID"], type_request="upload-data")
                if not report_ingest:
                    st.error("Data sudah pernah dimasukkan!")
            else:
                data_error.append(name_file)
        return data_success, data_error
    else:
        ingest_s3 = IngestS3(
            request_name=code_result["USER_NAME"],
            file_name=code_result["FILENAME"],
            folder_name=code_result["FOLDER_NAME"],
        )
        report_ingest_s3, name_file = ingest_s3.ingest_data(code_result["UPLOADED_FILES"])
        if report_ingest_s3:
            data_success.append(name_file)
            if code_result["POSTGRES_HOST"] and code_result["POSTGRES_PORT"]:
                data_result = parser_data(code_result=code_result, name_file=name_file)
                report_ingest, ingest_service = mongo_service.ingest_data(data_config=data_result, user_id=code_result["USER_ID"], type_request="upload-data")
                if not report_ingest:
                    st.error("Data sudah pernah dimasukkan!")
        else:
            data_error.append(name_file)
        return data_success, data_error
    

def app():
    st.set_page_config(
        layout="wide",
        page_title="Auto Ingest File",
        page_icon="🤖",
    )
    st.title("Upload File")
    st.subheader("Into S3")
    modal = Modal("Input Form Confirmation", key="confirmation_modal")

    with st.form(key="file_s3"):
        st.subheader("Form S3")
        user_id = st.text_input("User ID", placeholder="Enter your User ID here")
        folder_name = st.text_input("Project Name", placeholder="Enter your Project Name here")
        delimiter = st.selectbox("Delimiter", options=[",", "", ";", "."], key="delimiter")
        uploaded_files = st.file_uploader(
            "Upload your file", type=["csv", "xlsx", "json"], accept_multiple_files=True
        )

        st.subheader("PostgreSQL Configuration")
        with st.expander("Form PostgreSQL"):
            get_connections = mongo_service.get_connection("postgresql")
            if get_connections is None:
                st.error("Database not found")
            else:
                options_db = [db["name"] for db in get_connections]
                db_name = st.selectbox("Database Name", options=options_db, key="db_name")
                if db_name:
                    selected_data = next((db for db in get_connections if db["name"] == db_name), None)
                    table_name = st.text_input("Table Name", placeholder="Enter your Table Name here", key="table_name")
                    type_insert = st.selectbox(
                        "Type Insert",
                        options=["append", "replace-data", "replace-table"],
                        index=0,
                        key="type_insert",
                    )

        st.subheader("Enrichment Code Location")
        st.text(
            "(Province_code, City_code, District_code, Subdistrict_code, Polda_code, Polres_code)"
        )
        with st.expander("Form Location Code"):
            field_percolator_continent = st.text_input("Column Name Continent", placeholder="Enter your column continent here")
            field_percolator_country = st.text_input("Column Name Country", placeholder="Enter your column country here")
            field_percolator_province = st.text_input("Column Name Province", placeholder="Enter your column province here")
            field_percolator_city = st.text_input("Column Name City", placeholder="Enter your column city here")
            field_percolator_district = st.text_input("Column Name District", placeholder="Enter your column district here")
            field_percolator_subdistrict = st.text_input("Column Name Subdistrict", placeholder="Enter your column subdistrict here")
            field_percolator_polda = st.text_input("Column Name Polda", placeholder="Enter your column polda here")
            field_percolator_polres = st.text_input("Column Name Polres", placeholder="Enter your column polres here")
            field_percolator_polsek = st.text_input("Column Name Polsek", placeholder="Enter your column polsek here")
            
        st.subheader("Enrichment Geometry")
        with st.expander("Form Add Field Geometry"):
            field_latitude = st.text_input("Column Name Latitude", placeholder="Enter your column latitude here")
            field_longitude = st.text_input("Column Name Longitude", placeholder="Enter your column longitude here")
            field_geoshape = st.text_input("Column Name Geoshape", placeholder="Enter your column geoshape here")
            
        st.subheader("Data Type Configuration")
        with st.expander("Form Data Type Configuration"):
            list_column = st.text_input('Column Name List', placeholder="Enter your column name where data type is list here")
            string_column = st.text_input('Column Name String', placeholder="Enter your column name where data type want to convert to string here")

        submit_s3 = st.form_submit_button("📥 Submit S3")

    if submit_s3:
        if not folder_name:
            st.error("Please insert field project name")
        if not user_id:
            st.error("Please insert field user id")
        if not uploaded_files:
            st.error("Please insert field uploaded file")
        else:
            data_user = mongo_service.get_user(user_id)
            if data_user is None:
                st.error("User not found")
            else:
                st.session_state.data_user = data_user
                print(data_user)
                modal.open()
            
    if modal.is_open():
        with modal.container():
            print(st.session_state.data_user)
            data_user = st.session_state.data_user
            st.subheader(f"Hi {data_user['requestorName']}, are you sure want to submit?")
            st.write("**User ID** :", user_id)
            st.write("**Project Name** :", folder_name)
            st.write("**Database Name** :", db_name)
            st.write("**Table Name** :", table_name)
            st.write("**Type Insert** :", type_insert)
            
            read_file, file_type, file_name, file_size = check_file.check_files(uploaded_files, string_column, delimiter=delimiter)
            
            if not file_type:
                st.error("Format file tidak didukung")
            else:
                if file_size < 20000000:
                    with st.expander("Edit File"):
                        if file_type == "application/json":
                            edit_file = st.text_area("Edit JSON", value=read_file, height=300)
                        else:
                            edit_file = st.data_editor(read_file)
                elif file_size < 100000000:
                    st.write("File is bigger than 20 MB")
                    if file_type == "application/json":
                        st.write(read_file)
                        edit_file = read_file
                    else:
                        st.dataframe(read_file)
                        edit_file = read_file
                        
                else:
                    st.write("File is bigger than 100 MB")
                    edit_file = read_file
                    
                    
                col1, col2 = st.columns(2)
                with col1:
                    confirm = st.button("✅ Submit")
                with col2:
                    cancel = st.button("❌ Cancel")
                    
                if confirm:
                    buffer = BytesIO()
                    user_name = data_user["requestorName"]
                    if file_type == "text/csv":
                        edit_file.to_csv(buffer, index=False, sep=delimiter)
                        buffer.seek(0)
                    elif file_type == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet":
                        edit_file.to_excel(buffer, index=False)
                        buffer.seek(0)
                    elif file_type == "application/json":
                        # edited_data = json.loads(edit_file)
                        buffer = BytesIO()
                        buffer.write(json.dumps(edit_file, indent=4).encode('utf-8'))
                        buffer.seek(0)
                    code_result = {
                        "USER_ID": user_id,
                        "USER_NAME": user_name,
                        "FOLDER_NAME": folder_name,
                        "UPLOADED_FILES": buffer,
                        "FILENAME": file_name,
                        'DELIMITER': delimiter,
                        "POSTGRES_HOST": selected_data["host"],
                        "POSTGRES_PORT": str(selected_data["port"]),
                        "POSTGRES_USERNAME": selected_data["username"],
                        "POSTGRES_PASSWORD": selected_data["password"],
                        "POSTGRES_DATABASE_NAME": selected_data["name"],
                        "DATABASE_NAME": selected_data["database"],
                        "TABLE_NAME": table_name,
                        "TYPE_INSERT": type_insert,
                        "FIELD_PERCOLATOR_CONTINENT": field_percolator_continent,
                        "FIELD_PERCOLATOR_COUNTRY": field_percolator_country,
                        "FIELD_PERCOLATOR_PROVINCE": field_percolator_province,
                        "FIELD_PERCOLATOR_CITY": field_percolator_city,
                        "FIELD_PERCOLATOR_DISTRICT": field_percolator_district,
                        "FIELD_PERCOLATOR_SUBDISTRICT": field_percolator_subdistrict,
                        "FIELD_PERCOLATOR_POLDA": field_percolator_polda,
                        "FIELD_PERCOLATOR_POLRES": field_percolator_polres,
                        "FIELD_PERCOLATOR_POLSEK": field_percolator_polsek,
                        "FIELD_LATITUDE": field_latitude,
                        "FIELD_LONGITUDE": field_longitude,
                        "FIELD_GEOSHAPE": field_geoshape,
                        "LIST_COLUMN": list_column,
                        "STRING_COLUMN": string_column
                    }
                    data_success, data_error = process_ingest(code_result)
                    if len(data_success) > 0:
                        st.success(f"Success: {data_success}")
                        if len(data_success) == 1:
                            s3_path = data_success[0]
                        if len(data_success) > 1:
                            s3_path = ", ".join(data_success)
                        data_report = {
                            "USER_NAME": user_name,
                            "TABLE_NAME": table_name,
                            "FOLDER_NAME": folder_name,
                            "S3_PATH": s3_path,
                            "MSG_BROKER": None,
                            "DETAILS": "S3 into PostgreSQL",
                            "COLOR": 2123412
                        }
                        report_webhooks.send_report(data_report)
                    if len(data_error) > 0:
                        st.error(f"Failed: {data_error}")

                            
                elif cancel:
                    st.info("Pengiriman form dibatalkan!")
                    modal.close()


if __name__ == "__main__":
    app()
