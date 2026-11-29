# Purpose: This file contains the configuration settings for the application, including database connection details and security settings.
#this file is used to load the environment variables from the .env file and make them available to the application.
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):#used to define the settings for the application. It inherits from BaseSettings, which is a class provided by Pydantic that allows you to define settings using environment variables.

    database_hostname: str
    database_port: str
    database_username: str
    database_password: str
    database_name: str 

    secret_key: str
    algorithm: str
    access_token_expire_minutes: int

    model_config = SettingsConfigDict(env_file=".env")#it is used to tell pydantic that the data is coming from the .env file and not from the request body. It is used in the routers to return the data from the database.


settings = Settings()


