import streamlit as st
from services.mongo_service import MongoService
from services.postgre_service import PostgreService
from services.report_webhooks import ReportWebhooks
from streamlit_modal import Modal

mongo_service = MongoService()
report_webhooks = ReportWebhooks()


def app():
    st.set_page_config(
        layout="wide",
        page_title="Migration Table",
        page_icon="🔀",
    )
    st.title("Migration Table")
    modal = Modal("Input Form Confirmation", key="confirmation_modal")

    with st.form(key="migration_table"):
        user_id = st.text_input("**User ID**", "")
        get_connections = mongo_service.get_connection("postgresql")
        if get_connections is None:
            st.error("Database not found")
        else:
            options_db = [db["name"] for db in get_connections]
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("Database Source")
                db_name_source = st.selectbox("Database Name Source", options=options_db, key="db_name_source")
                if db_name_source:
                    selected_data_source = next((db for db in get_connections if db["name"] == db_name_source), None)
                    table_name_source = st.text_input(
                        "Table Name Source",
                        "",
                        key="table_name_source",
                        placeholder="Enter your Table Name Source here",
                    )

            with col2:
                st.subheader("Database Destination")
                db_name_destination = st.selectbox(
                    "Database Name Destination", options=options_db, key="db_name_destination"
                )
                if db_name_destination:
                    selected_data_destination = next(
                        (db for db in get_connections if db["name"] == db_name_destination), None
                    )
                    table_name_destination = st.text_input(
                        "Table Name Destination",
                        "",
                        key="table_name_destination",
                        placeholder="Enter your Table Name Destination here",
                    )

        geography = st.text_input(
            "Geography Fields",
            "",
            placeholder="Enter your Geography Fields name here. leave it blank if there is no geography fields ",
        )
        query = st.text_input(
            "Custom Query", "", placeholder="Enter your Custom Query here, leave it blank if there is no custom query"
        )
        method = st.selectbox("Migration Method", options=["insert", "copy"], key="method")
        if not method:
            method = "insert"

        print(method)
        submit_migration = st.form_submit_button("Submit Migration Table")

    if submit_migration:
        if not db_name_source and not db_name_destination and not table_name_source and not table_name_destination:
            st.error("Please fill field database source and destination and table name source and destination")
        else:
            data_user = mongo_service.get_user(user_id)
            if data_user is None:
                st.error("User not found")
            else:
                st.session_state.data_user = data_user
                if db_name_source == db_name_destination and table_name_source == table_name_destination:
                    st.error("Database and table must be different")
                modal.open()

    if modal.is_open():
        with modal.container():
            data_user = st.session_state.data_user
            user_name = data_user.get("requestorName", "Unknown User")
            st.header(f"Hi {user_name}, are you sure want to migrate?")
            try:
                with st.expander("Click to view confirmation details"):
                    st.subheader("🗄️ Source Information")
                    st.write(f"**Database Source** : {selected_data_source['database']}")
                    st.write(f"**Database Source Host** : {selected_data_source['host']}")
                    st.write(f"**Database Source Port** : {selected_data_source['port']}")
                    st.write(f"**Table Name Source** : {table_name_source}")
                    postgre_service = PostgreService(
                        selected_data_source["username"],
                        selected_data_source["password"],
                        selected_data_source["host"],
                        selected_data_source["port"],
                        selected_data_source["database"],
                    )
                    schema_database_source = st.selectbox(
                        "Schema Database Source", postgre_service.get_schemas(), key="schema_database_source"
                    )
                    if query != "":
                        st.write(f"**Custom Query** : {query}")
                    if geography != "":
                        st.write(f"**Geography Fields** : {geography}")
                    st.divider()
                    st.subheader("📥 Destination Information")
                    st.write(f"**Database Destination** : {selected_data_destination['database']}")
                    st.write(f"**Database Destination Host** : {selected_data_destination['host']}")
                    st.write(f"**Database Destination Port** : {selected_data_destination['port']}")
                    st.write(f"**Table Name Destination** : {table_name_destination}")
                    postgre_service = PostgreService(
                        selected_data_destination["username"],
                        selected_data_destination["password"],
                        selected_data_destination["host"],
                        selected_data_destination["port"],
                        selected_data_destination["database"],
                    )
                    schema_database_destination = st.selectbox(
                        "Schema Database Destination", postgre_service.get_schemas(), key="schema_database_destination"
                    )

            except Exception as e:
                st.error(f"Error: {str(e)}")

            col1, col2 = st.columns(2)
            with col1:
                confirm = st.button("✅ Submit")
            with col2:
                cancel = st.button("❌ Cancel")

            if confirm:
                config = {
                    "migration_table": {
                        "method": method,
                        "source": {
                            "connection": {
                                "database_name": selected_data_source["database"],
                                "pg_host": selected_data_source["host"],
                                "pg_port": selected_data_source["port"],
                                "pg_username": selected_data_source["username"],
                                "pg_password": selected_data_source["password"],
                            },
                            "schema": schema_database_source,
                            "table_name": table_name_source,
                            "custom_query": query,
                            "geography_fields": geography,
                        },
                        "dest": {
                            "connection": {
                                "database_name": selected_data_destination["database"],
                                "pg_host": selected_data_destination["host"],
                                "pg_port": selected_data_destination["port"],
                                "pg_username": selected_data_destination["username"],
                                "pg_password": selected_data_destination["password"],
                            },
                            "schema": schema_database_destination,
                            "table_name": table_name_destination,
                        },
                    }
                }
                report_ingest, ingest_service = mongo_service.ingest_data(
                    data_config=config, user_id=user_id, type_request="migration-table"
                )
                if report_ingest:
                    data_report = {
                        "USER_NAME": user_name,
                        "TABLE_NAME_SOURCE": table_name_source,
                        "TABLE_NAME_DESTINATION": table_name_destination,
                        "DATABASE_NAME_SOURCE": db_name_source,
                        "DATABASE_NAME_DESTINATION": db_name_destination,
                        "DETAILS": "Migration Table",
                        "COLOR": 2123412,
                    }
                    report_webhooks.send_report(data_report)
                    st.success("Migration Table Success!")

                else:
                    st.error("Migration Table Failed!")

            elif cancel:
                modal.close()


if __name__ == "__main__":
    app()
