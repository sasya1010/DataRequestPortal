import streamlit as st
from config import config
from services.mongo_service import MongoService
from services.report_webhooks import ReportWebhooks

mongo_service = MongoService()
report_webhooks = ReportWebhooks()



def app():
    st.title("Form Configuration")
    st.write("Kafka to PostgreSQL")

    with st.form(key="kafka_postgre"):
        st.subheader("Form Kafka")
        user_id = st.text_input("User ID", "")
        project_name = st.text_input("Project Name", "")
        bootstrap_servers = st.text_input("Bootstrap Servers", "")
        max_pool_record = st.number_input(
            "Max Pool Records", min_value=1, max_value=1000
        )
        auto_offset_reset = st.radio(
            "Auto Offset Reset", options=["earliest", "latest"]
        )
        group_id = st.text_input("Group Id", "")
        topic = st.text_input("Topic", "")

        st.subheader("Form PostgreSQL")
        get_connections = mongo_service.get_connection("postgresql")
        if get_connections is None:
            st.error("Database not found")
        else:
            options_db = [db["name"] for db in get_connections]
            print(options_db)
            db_name = st.selectbox("Database Name", options=options_db, key="db_name")
            if db_name:
                table_name = st.text_input("Table Name", "", key="table_name")

                st.subheader("Enrichment Code Location")
                st.text(
                    "(Province_code, City_code, District_code, Subdistrict_code, Polda_code, Polres_code)"
                )
                with st.expander("Form Location Code"):
                    field_percolator_continent = st.text_input("Name Column Continent", "")
                    field_percolator_country = st.text_input("Name Column Country", "")
                    field_percolator_province = st.text_input("Name Column Province", "")
                    field_percolator_city = st.text_input("Name Column City", "")
                    field_percolator_district = st.text_input("Name Column District", "")
                    field_percolator_subdistrict = st.text_input("Name Column Subdistrict", "")
                    field_percolator_polda = st.text_input("Name Column Polda", "")
                    field_percolator_polres = st.text_input("Name Column Polres", "")

        submit_button = st.form_submit_button("Submit")

        if submit_button:
            if not user_id:
                st.error("Please fill field user id")
            elif not project_name:
                st.error("Please fill field project name")
            elif not bootstrap_servers:
                st.error("Please fill field bootstrap servers")
            elif not group_id:
                st.error("Please fill field group id")
            elif not topic:
                st.error("Please fill field topic")
            elif not db_name:
                st.error("Please select database")
            else:
                data_user = mongo_service.get_user(user_id)
                if data_user is None:
                    st.error("User not found")
                else:
                    result = {
                        "USER_ID": user_id,
                        "BOOTSTRAP_SERVERS": bootstrap_servers,
                        "MAX_POLL_RECORDS": str(max_pool_record),
                        "AUTO_OFFSET_RESET": auto_offset_reset,
                        "GROUP_ID": group_id,
                        "TOPICS": topic,
                        "TABLE_NAME": table_name,
                        "FIELD_PERCOLATOR_CONTINENT": field_percolator_continent,
                        "FIELD_PERCOLATOR_COUNTRY": field_percolator_country,
                        "FIELD_PERCOLATOR_PROVINCE": field_percolator_province,
                        "FIELD_PERCOLATOR_CITY": field_percolator_city,
                        "FIELD_PERCOLATOR_DISTRICT": field_percolator_district,
                        "FIELD_PERCOLATOR_SUBDISTRICT": field_percolator_subdistrict,
                        "FIELD_PERCOLATOR_POLDA": field_percolator_polda,
                        "FIELD_PERCOLATOR_POLRES": field_percolator_polres,
                        "DATABASE_NAME": db_name,
                    }
                    report_ingest, ingest_service = mongo_service.ingest_data(data_config=result, user_id=result["USER_ID"], type_request="kafka-postgre")
                    if report_ingest:
                        data_report = {
                            "USER_NAME": data_user["requestorName"],
                            "TABLE_NAME": table_name,
                            "FOLDER_NAME": project_name,
                            "S3_PATH": None,
                            "MSG_BROKER": bootstrap_servers,
                            "DETAILS": "Kafka to PostgreSQL",
                            "COLOR": 8359053
                        }
                        report_webhooks.send_report(data_report)
                        st.success("Success Input Data")
                    else:
                        st.error("Failed Input Data")


if __name__ == "__main__":
    app()
