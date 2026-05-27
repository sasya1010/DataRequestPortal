from config import config
import pymongo
import hashlib
import json
import datetime


class MongoService:
    def __init__(self):
        self.__client = pymongo.MongoClient(config.MONGODB_CLIENT)
        self.__database = self.__client[config.MONGODB_DATABASE]

    def get_user(self, user_id: str):
        collection = self.__database[config.MONGODB_USER_COLLECTION]
        query = {"_id": user_id}
        result_data = collection.find_one(query)
        if result_data is None:
            return None
        return result_data

    def get_connections_all(self):
        data_result = []
        collection = self.__database[config.MONGODB_CONNECTIONS_COLLECTION]
        result_data = collection.find({}, {"_id": 0, "uri": 0, "username": 0, "password": 0})
        for document in result_data:
            data_result.append(document)
        if not data_result:
            return None
        return data_result

    def get_connection(self, connection: str):
        data_result = []
        collection = self.__database[config.MONGODB_CONNECTIONS_COLLECTION]
        query = {"connectionType": connection}
        result_data = collection.find(query, {"_id": 0, "uri": 0, "connectionType": 0})
        for document in result_data:
            data_result.append(document)
        if not data_result:
            return None
        return data_result

    def get_request(self, user_id: str):
        data_result = []
        collection = self.__database[config.MONGODB_REPORT_VIEW]
        query = {"requestorId": user_id}
        result_data = collection.find(query)
        for document in result_data:
            data_result.append(document)
        if not data_result:
            return None
        return data_result

    def get_time_epoch(self):
        return int(datetime.datetime.now().timestamp() * 1000)

    def parser_data(self, data_config: dict, user_id: str, type_request: str):
        data_result = {
            "_id": hashlib.md5(json.dumps(data_config, sort_keys=True).encode()).hexdigest(),
            "requestorId": user_id,
            "typeRequest": type_request,
            "config": data_config,
            "status": "Waiting Accepted",
            "statusMessage": "",
            "isAccepted": False,
            "createdAt": self.get_time_epoch(),
            "updateAt": "",
        }
        return data_result

    def ingest_data(self, data_config: dict, user_id: str, type_request: str):
        try:
            print(config.MONGODB_CLIENT)
            collection = self.__database[config.MONGODB_REPORT_COLLECTION]
            data_result = self.parser_data(data_config, user_id, type_request)
            ingest = collection.insert_one(data_result)
            return True, ingest.acknowledged
        except Exception as e:
            return False, str(e)
