from pymongo.database import Database

class Server:
    __instance = None

    def __new__(cls, *args, **kwargs):
        if not cls.__instance:
            cls.__instance = super(Server, cls).__new__(cls, *args, **kwargs)
        return cls.__instance

    def __init__(self):
        if not hasattr(self, '_initialized'):
            self.__countries_counter = 0
            self.__cities_counter = 0
            self.__temperature_counter = 0
            self._initialized = True

    @classmethod
    def get_instance(cls):
        if not cls.__instance:
            cls.__instance = cls()
        return cls.__instance

    def get_countries_counter(self):
        self.__countries_counter += 1
        return self.__countries_counter
    
    def get_cities_counter(self):
        self.__cities_counter += 1
        return self.__cities_counter
    
    def get_temperature_counter(self):
        self.__temperature_counter += 1
        return self.__temperature_counter
    
    def set_db(self, db):
        self.__db = db

    def get_db(self) -> Database:
        return self.__db