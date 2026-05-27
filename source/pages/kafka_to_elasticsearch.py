import streamlit as st
from config import config
from services.mongo_service import MongoService
from services.report_webhooks import ReportWebhooks

mongo_service = MongoService()
report_webhooks = ReportWebhooks()

def app():
    st.title("Form Configuration")
    st.write("Kafka to Elasticsearch")

    with st.form(key="kafka_elasticsearch"):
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

        st.subheader("Form Elasticsearch")
        host = st.text_input("Host", "")
        port = st.text_input("Port", "5200")
        index = st.text_input("Index", "")
        username = st.text_input("Username", value=None)
        password = st.text_input("Password", value=None, type="password")
        location_enrich = st.radio(
            "USE LOCATION ENRICH", options=["True", "False"]
        )
        boolean_value = location_enrich == 'True'
        location_enrich_field = st.text_input("LOCATION ENRICH FIELD", value=None)
        target_type = st.text_input("TARGET TYPE", value=None)
        
        submitted = st.form_submit_button("Submit")
        

        if submitted:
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
            elif not host:
                st.error("Please fill field host")
            elif not index:
                st.error("Please fill field index")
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
                        "ELASTICSEARCH_HOST": host,
                        "ELASTICSEARCH_PORT": port,
                        "ELASTICSEARCH_INDEX": index,
                        "ELASTICSEARCH_USERNAME": username,
                        "ELASTICSEARCH_PASSWORD": password,
                        "USE_LOCATION_ENRICH": boolean_value,
                        "LOCATION_ENRICH_FIELD": location_enrich_field,
                        "TARGET_TYPE": target_type
                    }
                    
                    report_ingest, ingest_service = mongo_service.ingest_data(data_config=result, user_id=result["USER_ID"], type_request="kafka-elastic")
                    if report_ingest:
                        data_report = {
                            "USER_NAME": data_user["requestorName"],
                            "TABLE_NAME": index,
                            "FOLDER_NAME": project_name,
                            "S3_PATH": None,
                            "MSG_BROKER": bootstrap_servers,
                            "DETAILS": "Kafka to Elasticsearch",
                            "COLOR": 15844367
                        }
                        report_webhooks.send_report(data_report)
                        st.success("Success Input Data")
                    else:
                        st.error("Failed Input Data")


if __name__ == "__main__":
    app()
