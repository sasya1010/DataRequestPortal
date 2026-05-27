from config import config
import requests
from datetime import datetime, timedelta
import json


class ReportWebhooks:
    def __init__(self):
        self.__url = config.URL_WEBHOOK
        self.__channel_id = config.CHANNEL_ID
        self.__avatar_url = config.AVATAR_URL
        self.__report_url = config.URL_REPORT_INGEST

    @staticmethod
    def get_current_time() -> str:
        utc_now = datetime.now()
        jakarta_offset = timedelta(hours=7)
        jakarta_time = utc_now - jakarta_offset
        formatted_time = jakarta_time.strftime("%Y-%m-%d %H:%M:%S")
        return formatted_time

    def parser_data(self, data_config: dict):
        if data_config.get('DETAILS') == 'S3 into PostgreSQL' or data_config.get('DETAILS') == 'S3 into PostgreSQL BATCH':
            return {
                "username": "Request Tasks Bot",
                "avatar_url": self.__avatar_url,
                "embeds": [
                    {
                        "title": f"Request Ingest {data_config.get('DETAILS')}",
                        "description": f"[Click To Approve]({self.__report_url})",
                        "color": data_config.get("COLOR"),
                        "timestamp": self.get_current_time(),
                        "fields": [
                            {
                                "name": "Requestor Name",
                                "value": data_config.get("USER_NAME"),
                                "inline": True,
                            },
                            {
                                "name": "Table/Index Name",
                                "value": data_config.get("TABLE_NAME"),
                                "inline": True,
                            },
                            {
                                "name": "Project Name",
                                "value": data_config.get("FOLDER_NAME"),
                                "inline": True,
                            },
                            {
                                "name": "S3 Path",
                                "value": str(data_config.get("S3_PATH")),
                                "inline": False,
                            },
                            {
                                "name": "Schema Table",
                                "value": str(data_config.get("SCHEMA_TABLE")),
                                "inline": False,
                            }
                        ],
                    }
                ],
            }
        elif data_config.get('DETAILS') == 'Migration Table':
            return {
                "username": "Request Tasks Bot",
                "avatar_url": self.__avatar_url,
                "embeds": [
                    {
                        "title": f"Request Ingest {data_config.get('DETAILS')}",
                        "description": f"[Click To Approve]({self.__report_url})",
                        "color": data_config.get("COLOR"),
                        "timestamp": self.get_current_time(),
                        "fields": [
                            {
                                "name": "Requestor Name",
                                "value": data_config.get("USER_NAME"),
                                "inline": True,
                            },
                            {
                                "name": "Table/Index Name Source",
                                "value": data_config.get("TABLE_NAME_SOURCE"),
                                "inline": True,
                            },
                            {
                                "name": "Database Name Source",
                                "value": data_config.get("DATABASE_NAME_SOURCE"),
                                "inline": True,
                            },
                            {
                                "name": "Table/Index Name Destination",
                                "value": data_config.get("TABLE_NAME_DESTINATION"),
                                "inline": True,
                            },
                            {
                                "name": "Database Name Destination",
                                "value": data_config.get("DATABASE_NAME_DESTINATION"),
                                "inline": True,
                            },
                        ],
                    }
                ],
            }

    def send_report(self, data_report: dict):
        try:
            headers = {
                'Content-Type': 'application/json'
            }
            response = requests.post(
                self.__url,
                data=json.dumps(self.parser_data(data_report)),
                params={"channel_id": self.__channel_id},
                headers=headers
            )
            response.raise_for_status()
            print(
                f"Success send report to discord. Status code: {response.status_code}"
            )
            return True
        except requests.exceptions.RequestException as e:
            print(f"Failed send report to discord. Status code: {e}")
            return False
        
