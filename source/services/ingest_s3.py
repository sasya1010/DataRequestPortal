from config import config
import s3fs


class IngestS3:
    def __init__(
        self,
        request_name: str = None,
        file_name: str = None,
        folder_name: str = None,
        endpoint_url: str = None,
        key=config.S3_ACCESS_KEY,
        secret=config.S3_SECRET_KEY,
        s3_endpoint_url=config.S3_ENDPOINT_URL,
    ):
        if key == config.S3_ACCESS_KEY:
            self.__s3 = s3fs.S3FileSystem(
                key=config.S3_ACCESS_KEY,
                secret=config.S3_SECRET_KEY,
                endpoint_url=config.S3_ENDPOINT_URL,
            )
            self.__s3_get = s3fs.S3FileSystem(
                key=config.S3_ACCESS_KEY_PUBLIC,
                secret=config.S3_SECRET_KEY_PUBLIC,
                endpoint_url=endpoint_url,
            )
        else:
            self.__s3 = s3fs.S3FileSystem(
                key=config.S3_ACCESS_KEY_DATALAKE,
                secret=config.S3_SECRET_KEY_DATALAKE,
                endpoint_url=config.S3_ENDPOINT_URL_DATALAKE,
            )
            print(config.S3_ACCESS_KEY_DATALAKE)
            self.__s3_get = s3fs.S3FileSystem(
                key=config.S3_ACCESS_KEY_DATALAKE,
                secret=config.S3_SECRET_KEY_DATALAKE,
                endpoint_url=config.S3_ENDPOINT_URL_DATALAKE,
            )
        self.__bucket_name = config.S3_BUCKET_NAME
        self.__file_name = f"de-request/{folder_name}/{request_name}/{file_name}"

    def ingest_data(self, file):
        try:
            with self.__s3.open(f"{self.__bucket_name}/{self.__file_name}", "wb") as f:
                f.write(file.read())
            path_s3 = f"s3://{self.__bucket_name}/{self.__file_name}"
            return True, path_s3
        except Exception as e:
            return False, str(e)

    def get_data_batch(self, s3_path: str, type_file: str):
        files = self.__s3_get.glob(f"{s3_path}**")
        list_path = [file for file in files if file.endswith(f".{type_file}")]
        return list_path

    def get_data_file(self, s3_path: str):
        print(s3_path)
        info = self.__s3_get.stat(s3_path)
        file_size = info["size"]
        return file_size
