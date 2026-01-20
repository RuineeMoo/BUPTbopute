import json

class Base:
    def keys(self):
        return self.__dict__.keys()

    def __getitem__(self, item):
        return getattr(self, item)

    def __setitem__(self, key, value):
        return setattr(self, key, value)

    def __repr__(self):
        return str(self.__dict__)

    def jsonify(self):
        return json.dumps(eval(str(self.__dict__)))

class Slave(Base):
    def __init__(self, roomId, idCard):
        self.id = roomId
        self.idCard = idCard
        self.name = ''
        self.checkInDate = ''
        self.cost = 0
        self.expectTemp = 25
        #self.expectTemp = 22
        self.speed = 'medium'
        self.temp = 30
        self.power = False
        self.haveCheckIn = False
        self._showDetails = False
        self.record = 'NULL'
        self.init_temper = 30
        self.is_blowing_in = False

    def set_temp(self, temp: int):
        self.expectTemp = temp

    def set_speed(self, speed: int):
        self.speed = speed