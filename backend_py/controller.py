import threading
import pymysql
import time
import pandas as pd
from queue import Queue
from slave import *
import copy
from mysqlTable import *

DATABASE_USER_NAME = "MySQL"
DATABASE_USER_PASSWORD = "MySQL"
DATABASE_SCHEMA = "backend"
DATABASE_USER_PORT = 3306
DATABASE_USER_HOST = "localhost"
lock = threading.Lock()
speed_rec = ['medium'] * 40
serving_time = [0]*40
room_serial_dict = {
}

def trans_roomid_to_id(roomid):
    id = ((int(roomid) - 100) // 100) * 10 + (int(roomid) - 1) % 100
    return id

def trans_id_to_roomid(id):
    roomid = ((id//10)+1)*100 + id % 10 + 1
    return roomid

class Controller(Base):
    def __init__(self):
        self.db = pymysql.connect(
            host=DATABASE_USER_HOST,
            port=DATABASE_USER_PORT,
            user=DATABASE_USER_NAME,
            password=DATABASE_USER_PASSWORD,
            database=DATABASE_SCHEMA,
            charset='utf8'
        )
        self.cursor = self.db.cursor()
        self.cursor.execute(identity_drop)
        self.cursor.execute(identity_create)
        self.cursor.execute(slave_drop)
        self.cursor.execute(slave_create)
        self.cursor.execute(oprecord_drop)
        self.cursor.execute(oprecord_create)
        self.cursor.execute(checkrecord_drop)
        self.cursor.execute(checkrecord_create)
        self.cursor.execute(bill_drop)
        self.cursor.execute(bill_create)
        self.cursor.execute(detail_drop)
        self.cursor.execute(detail_create)
        self.db.commit()
        self.add_identity('admin', 'password', '0')
        self.add_identity('reception', 'password', '1')
        self.power = False
        self.state = 'Standby'
        self.mode = 'Cold'
        self.temp = 25
        self.rate = 1
        self.frequence = 120
        self.opened_time = 0
        self.rec_no_detail = 1
        self.SLAVE_NUM = 5
        self.slaves = []
        roomid=[101,102,103,104,105]
        for i in range(self.SLAVE_NUM):
            self.slaves.append(Slave(int(roomid[i]), ''))
            self.init_slave(self.slaves[i].__dict__)
        self.slave_init = copy.deepcopy(self.slaves)
        self.signals = [threading.Condition() for i in range(self.SLAVE_NUM)]
        self.request_queue = Queue()
        self.blowing_list = []
        self.schedule_queue = []
        self.schedule_queue_medium = []
        self.schedule_queue_high = []
        self.schedule_queue_low = []
        self.socketio = None

    def center_data(self) -> dict:
        center = {}
        center['power'] = self.power
        center['state'] = self.state
        center['mode'] = self.mode
        center['temp'] = self.temp
        center['freq'] = self.frequence
        return center

    def init_slave(self, d: dict):
        try:
            sql = 'insert into slave values(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)'
            self.cursor.execute(sql, (d['id'], d['name'], d['idCard'], d['checkInDate'],
                                      d['cost'], d['expectTemp'], d['speed'], d['temp'], False, '0', '0',False, False))
            self.db.commit()
        except:
            sql = 'update slave set name=%s, idCard=%s, checkInDate=%s, cost=%s, expectTemp=%s, speed=%s, temp=%s, \
                    power=%s, timer=%s, min=%s, haveCheckIn=%s, showDetails=%s where id = %s'
            self.cursor.execute(sql, (d['name'], d['idCard'], d['checkInDate'], d['cost'],
                                      d['expectTemp'], d['speed'], d['temp'], False, '0', '0',False, False, d['id']))
            self.db.commit()

    def get_all_room(self) -> list:
        rooms = []
        db = pymysql.connect(
            host=DATABASE_USER_HOST,
            port=DATABASE_USER_PORT,
            user=DATABASE_USER_NAME,
            password=DATABASE_USER_PASSWORD,
            database=DATABASE_SCHEMA,
            charset='utf8'
        )
        cursor = db.cursor()
        lock.acquire()
        cursor.execute("select * from slave")
        lock.release()
        db.commit()
        while 1:
            res = cursor.fetchone()
            if res is None:
                break
            id = trans_roomid_to_id(int(res[0]))
            d = {
                'id': res[0],
                'haveCheckIn': False if res[10] == '0' else True,
                'name': res[1],
                'idCard': res[2],
                'checkInDate': res[3],
                'cost': res[4],
                'expectTemp': res[5],
                'speed': res[6],
                'temp': res[7],
                'power': False if res[8] == '0' else True,
                '_showDetails': False if res[11] == '0' else True,
                'is_blowing_in': self.slaves[id].is_blowing_in
            }
            rooms.append(d)
        cursor.close()
        db.close()
        return rooms

    def get_CheckRecord_Record(self, roomId: str):
        sql = 'select Record from checkrecord where id = %s and state =%s'
        self.cursor.execute(sql, (roomId, '1'))
        self.db.commit()
        rec_no = ''
        if self.cursor is not None:
            row = self.cursor.fetchone()
            if row is not None:
                rec_no = row[0]
        return rec_no

    def get_slave_power(self, roomId: str):
        try:
            sql = 'select power from slave where id = %s'
            lock.acquire()
            self.cursor.execute(sql, (roomId))
            power = self.cursor.fetchone()[0]
            self.db.commit()
            lock.release()
        except Exception as reason:
            power = '0'
            print(reason)
        return power

    def get_CheckRecord_count(self):
        query = " select count(*) from checkrecord "
        db = pymysql.connect(
            host=DATABASE_USER_HOST,
            port=DATABASE_USER_PORT,
            user=DATABASE_USER_NAME,
            password=DATABASE_USER_PASSWORD,
            database=DATABASE_SCHEMA,
            charset='utf8'
        )
        cursor = db.cursor()
        cursor.execute(query)
        count = cursor.fetchone()[0]
        db.commit()
        cursor.close()
        db.close()
        return count

    def get_OpRecord_count(self):
        query = " select count(*) from oprecord "
        lock.acquire()
        self.cursor.execute(query)
        count = self.cursor.fetchone()[0]
        self.db.commit()
        lock.release()
        return count

    def get_slave_timer(self, roomId: str):
        sql = 'select timer from slave where id = %s'
        db = pymysql.connect(
            host=DATABASE_USER_HOST,
            port=DATABASE_USER_PORT,
            user=DATABASE_USER_NAME,
            password=DATABASE_USER_PASSWORD,
            database=DATABASE_SCHEMA,
            charset='utf8'
        )
        cursor = db.cursor()
        cursor.execute(sql, (roomId))
        tim = cursor.fetchone()[0]
        db.commit()
        cursor.close()
        db.close()
        return tim

    def get_slave_min(self, roomId: str):
        sql = 'select min from slave where id = %s'
        db = pymysql.connect(
            host=DATABASE_USER_HOST,
            port=DATABASE_USER_PORT,
            user=DATABASE_USER_NAME,
            password=DATABASE_USER_PASSWORD,
            database=DATABASE_SCHEMA,
            charset='utf8'
        )
        cursor = db.cursor()
        cursor.execute(sql, (roomId))
        min = cursor.fetchone()[0]
        db.commit()
        cursor.close()
        db.close()
        return min

    def update_slave_timer(self, roomId: str, timer: str):
        sql = 'update slave set timer=%s where id = %s'
        lock.acquire()
        self.cursor.execute(sql, (timer, roomId))
        lock.release()
        self.db.commit()

    def update_slave_min(self, roomId: str, min: str):
        sql = 'update slave set min=%s where id = %s'
        lock.acquire()
        self.cursor.execute(sql, (min, roomId))
        lock.release()
        self.db.commit()

    def get_slave_speed(self, roomId: str):
        sql = 'select speed from slave where id = %s'
        db = pymysql.connect(
            host=DATABASE_USER_HOST,
            port=DATABASE_USER_PORT,
            user=DATABASE_USER_NAME,
            password=DATABASE_USER_PASSWORD,
            database=DATABASE_SCHEMA,
            charset='utf8'
        )
        cursor = db.cursor()
        cursor.execute(sql, (roomId))
        speed = cursor.fetchone()[0]
        db.commit()
        cursor.close()
        db.close()
        return speed

    def cal_power(self, roomId: str, speed: str):
        current_power = 0
        tim = self.get_slave_timer(roomId)
        if speed == 'high':
            current_power = 1 * float(tim) / 60
        if speed == 'medium':
            current_power = 0.5 * float(tim) / 60
        if speed == 'low':
            current_power = (1/3) * float(tim) / 60
        return current_power

    def cal_cost(self, roomId: str, current_power: float):
        sql = 'select cost from slave where id = %s'
        self.cursor.execute(sql, roomId)
        cost = self.cursor.fetchone()[0]
        cost = round(float(cost), 2) + self.rate * (1/2) * round(float(current_power), 2)
        return cost

    def update_cost_and_wind(self, roomId: str, typ: str, old: str, new: str):  # time以秒为单位
        speed = ' '
        if typ =='1' and new == '1':
            query_time = time.strftime('%Y-%m-%d %H:%M:%S ', time.localtime(time.time()))
            rec_no_detail = self.rec_no_detail
            speed = old
            sql1 = 'insert into detail(record, room_id, query_time, speed, rate, have_done) values(%s, %s, %s, %s, %s, %s)'
            db = pymysql.connect(
                host=DATABASE_USER_HOST,
                port=DATABASE_USER_PORT,
                user=DATABASE_USER_NAME,
                password=DATABASE_USER_PASSWORD,
                database=DATABASE_SCHEMA,
                charset='utf8'
            )
            lock.acquire()
            cursor = db.cursor()
            cursor.execute(sql1, (rec_no_detail, roomId, query_time, old, self.rate, "0"))
            lock.release()
            db.commit()
            cursor.close()
            room_serial_dict[str(roomId)] = self.rec_no_detail
            self.rec_no_detail = self.rec_no_detail + 1
            print(room_serial_dict)
            db.close()
        if typ != '3':
            speed = self.get_slave_speed(roomId)
        else:
            self.serve_done(roomId)
            id = trans_roomid_to_id((roomId))
            self.slaves[id]['is_blowing_in'] = False
            query_time = time.strftime('%Y-%m-%d %H:%M:%S ', time.localtime(time.time()))
            rec_no_detail = self.rec_no_detail
            speed = old
            sql1 = 'insert into detail(record, room_id, query_time, speed, rate, have_done) values(%s, %s, %s, %s, %s, %s)'
            db = pymysql.connect(
                host=DATABASE_USER_HOST,
                port=DATABASE_USER_PORT,
                user=DATABASE_USER_NAME,
                password=DATABASE_USER_PASSWORD,
                database=DATABASE_SCHEMA,
                charset='utf8'
            )
            lock.acquire()
            cursor = db.cursor()
            cursor.execute(sql1, (rec_no_detail, roomId, query_time, new, self.rate, "0"))
            lock.release()
            db.commit()
            cursor.close()
            room_serial_dict[str(roomId)] = self.rec_no_detail
            self.rec_no_detail = self.rec_no_detail + 1
            print(room_serial_dict)
            db.close()
        current_power = self.cal_power(roomId, speed)
        cost = self.cal_cost(roomId, current_power)
        rec_no = self.get_CheckRecord_Record(roomId)
        now_time = time.strftime('%Y-%m-%d %H:%M:%S ',time.localtime(time.time()))
        sql = 'insert into oprecord(Record, roomid, time, type, old, new, wind, cost) values(%s, %s, %s, %s, %s, %s, %s, %s)'
        db = pymysql.connect(
            host=DATABASE_USER_HOST,
            port=DATABASE_USER_PORT,
            user=DATABASE_USER_NAME,
            password=DATABASE_USER_PASSWORD,
            database=DATABASE_SCHEMA,
            charset='utf8'
        )
        cursor = db.cursor()
        cursor.execute(sql, (rec_no, roomId, now_time, typ, old, new, str(round(current_power, 2)), str(round(cost, 2))))
        db.commit()
        cursor.execute("update slave set cost=%s where id=%s", (round(cost, 2), roomId))
        cursor.execute("update bill set cost=%s where roomid=%s", (round(cost, 2), roomId))
        db.commit()
        if typ == '1' and new == '0':
            sql2 = 'select timer,min,speed from slave where  id = %s '
            cursor.execute(sql2, roomId)
            res = cursor.fetchone()
            tim = int(res[0])
            min = int(res[1])
            serve_time = 60 * min + tim
            sql1 = 'update detail set serve_time=%s,cost=%s,have_done=%s  where room_id = %s and have_done = %s'
            cursor.execute(sql1, (serve_time, cost, '1', roomId, '0'))
            db.commit()
        cursor.close()
        db.close()

    def serve_start(self,roomId :str):
        sql1 = 'update detail set start_time=%s where room_id = %s and have_done = %s'
        start_time = time.strftime('%Y-%m-%d %H:%M:%S ', time.localtime(time.time()))
        db = pymysql.connect(
            host=DATABASE_USER_HOST,
            port=DATABASE_USER_PORT,
            user=DATABASE_USER_NAME,
            password=DATABASE_USER_PASSWORD,
            database=DATABASE_SCHEMA,
            charset='utf8'
        )
        cursor = db.cursor()
        cursor.execute(sql1,(start_time, roomId,'0'))
        db.commit()
        cursor.close()
        db.close()

    def serve_done(self,roomId :str):
        rec = room_serial_dict[str(roomId)]
        sql = 'select start_time from detail where  record = %s '
        db = pymysql.connect(
            host=DATABASE_USER_HOST,
            port=DATABASE_USER_PORT,
            user=DATABASE_USER_NAME,
            password=DATABASE_USER_PASSWORD,
            database=DATABASE_SCHEMA,
            charset='utf8'
        )
        cursor = db.cursor()
        lock.acquire()
        cursor.execute(sql, rec)
        lock.release()
        end_time = time.strftime('%Y-%m-%d %H:%M:%S ', time.localtime(time.time()))
        sql2 = 'select timer,min,speed from slave where  id = %s '
        lock.acquire()
        cursor = db.cursor()
        cursor.execute(sql2, roomId)
        lock.release()
        res = cursor.fetchone()
        tim = int(res[0])
        min = int(res[1])
        serve_time = 60 * min + tim
        speed = res[2]
        current_power = 0
        if speed == 'high':
            current_power = 1 * float(serve_time) / 60
        if speed == 'medium':
            current_power = 0.5 * float(serve_time) / 60
        if speed == 'low':
            current_power = (1 / 3) * float(serve_time) / 60
        cost = self.rate * round(float(current_power), 2)
        print("cost:",cost)
        sql0 = "SELECT cost FROM detail WHERE record = %s"
        sql1 = 'update detail set end_time=%s, serve_time=%s,cost=%s,have_done=%s  where record = %s'
        sql2 = 'update detail set end_time=%s,have_done=%s  where record = %s'
        lock.acquire()
        cursor.execute(sql0,rec)
        result = cursor.fetchone()[0]
        if result != None:
            cursor.execute(sql2, (end_time,  '1', rec))
        else:
            cursor.execute(sql1, (end_time, serve_time, cost, '1', rec))
        lock.release()
        db.commit()
        cursor.close()
        db.close()

    def checkIn(self, roomId: str, name: str, idCard: str,
                date: str, show: bool):
        db = pymysql.connect(
            host=DATABASE_USER_HOST,
            port=DATABASE_USER_PORT,
            user=DATABASE_USER_NAME,
            password=DATABASE_USER_PASSWORD,
            database=DATABASE_SCHEMA,
            charset='utf8'
        )
        cursor = db.cursor()
        lock.acquire()
        sql = 'update slave set name=%s, idCard=%s, checkInDate=%s, timer=%s, haveCheckIn=%s, showDetails=%s where id = %s'
        cursor.execute(sql, (name, idCard, date, '0', True, show, roomId))
        lock.release()
        db.commit()
        sql = 'insert into checkrecord(Record,idcard, id, checkInDate, checkOutDate, state) values(%s, %s, %s, %s, %s, %s)'
        sql1 = 'insert into bill( record, roomid,checkInDate, checkOutDate, cost) values(%s, %s, %s, %s, %s)'
        sql2 = 'insert into identity( account,password,identity) values(%s, %s, %s)'
        rec_num = self.get_CheckRecord_count()
        lock.acquire()
        cursor.execute(sql, (rec_num, idCard, roomId, date, 'NULL', '1'))
        cursor.execute(sql1, (rec_num, roomId, date, 'NULL', 'NULL'))
        cursor.execute(sql2, (roomId, idCard, '2'))
        lock.release()
        cursor.close()
        db.commit()
        id=trans_roomid_to_id(int(roomId))
        self.slaves[id].record = rec_num
        db.close()

    def checkOut(self, roomId: str, date: str):
        sql = 'select power from slave where id = %s'
        lock.acquire()
        self.cursor.execute(sql, roomId)
        lock.release()
        res = self.cursor.fetchone()[0]
        if res != '0':
            self.update_cost_and_wind(roomId, '1', '1', '0')
            sql = 'update slave set power=(not power), showDetails=%s, haveCheckIn = %s where id = %s'
            lock.acquire()
            self.cursor.execute(sql, (False, '0', roomId))
            lock.release()
            self.db.commit()
            self.update_slave_timer(roomId, 0)
            self.update_slave_min(roomId, 0)
        id = trans_roomid_to_id(roomId)
        rec_no = self.get_CheckRecord_Record(roomId)
        sql = 'update checkrecord set checkOutDate=%s, state=%s where Record=%s'
        sql1 = 'update bill set checkOutDate=%s where Record=%s'
        sql2 = 'DELETE FROM identity WHERE account = %s'
        lock.acquire()
        self.cursor.execute(sql, (date, '0', rec_no))
        self.cursor.execute(sql1, (date, rec_no))
        self.cursor.execute(sql2, str(roomId))
        self.db.commit()
        lock.release()
        self.slave_init[id].temp = self.slaves[id].temp
        self.init_slave(self.slave_init[id])
        self.db.commit()
        self.print_list(roomId)

    def add_identity(self, account: str, password: str,identity: str) -> bool:
        try:
            sql = 'insert into identity values(%s, %s,%s )'
            lock.acquire()
            self.cursor.execute(sql, (account, password,identity))
            self.db.commit()
            lock.release()
        except Exception as reason:
            print("add_identity", reason)
            return False
        return True

    def login(self, account: str, passowrd: str) -> bool:
        sql = "select * from identity where account = %s"
        lock.acquire()
        self.cursor.execute(sql, account)
        res = self.cursor.fetchone()
        lock.release()
        self.db.commit()
        if res == None or res[0] != account or res[1] != passowrd:
            return False
        else:
            return res[2]

    def get_one_room(self, roomId: str) -> dict:
        db = pymysql.connect(
            host=DATABASE_USER_HOST,
            port=DATABASE_USER_PORT,
            user=DATABASE_USER_NAME,
            password=DATABASE_USER_PASSWORD,
            database=DATABASE_SCHEMA,
            charset='utf8'
        )
        cursor = db.cursor()
        lock.acquire()
        cursor.execute("select * from slave where id = %s", roomId)
        lock.release()
        db.commit()
        res = cursor.fetchone()
        id = trans_roomid_to_id(int(res[0]))
        d = {
            'roomid': res[0],
            'name': res[1],
            'idCard': res[2],
            'checkInDate': res[3],
            'cost': res[4],
            'expectTemp': res[5],
            'speed': res[6],
            'temp': res[7],
            'power': False if res[8] == '0' else True,
            'haveCheckIn': False if res[11] == '0' else True,
            '_showDetails': False if res[12] == '0' else True,
            'init_temper': self.slaves[id].init_temper,
            'is_blowing_in': self.slaves[id].is_blowing_in
        }
        cursor.close()
        db.close()
        return d

    def get_room_bill(self, roomId: str) -> dict:
        db = pymysql.connect(
            host=DATABASE_USER_HOST,
            port=DATABASE_USER_PORT,
            user=DATABASE_USER_NAME,
            password=DATABASE_USER_PASSWORD,
            database=DATABASE_SCHEMA,
            charset='utf8'
        )
        cursor = db.cursor()
        lock.acquire()
        cursor.execute("select * from bill where roomid = %s", roomId)
        lock.release()
        db.commit()
        res = cursor.fetchone()
        d = {
            'record': res[0],
            'roomid': res[1],
            'checkInDate': res[2],
            'checkOutDate': res[3],
            'cost': res[4],
        }
        cursor.close()
        db.close()
        return d

    def get_room_detail(self, roomId: str) -> dict:
        data = []
        db = pymysql.connect(
            host=DATABASE_USER_HOST,
            port=DATABASE_USER_PORT,
            user=DATABASE_USER_NAME,
            password=DATABASE_USER_PASSWORD,
            database=DATABASE_SCHEMA,
            charset='utf8'
        )
        cursor = db.cursor()
        lock.acquire()
        cursor.execute("select * from detail where room_id = %s",roomId)
        lock.release()
        db.commit()
        while 1:
            res = cursor.fetchone()
            if res is None:
                break
            d = {
                'record': res[0],
                'room_id': res[1],
                'query_time': res[2],
                'start_time': res[3],
                'end_time': res[4],
                'serve_time': res[5],
                'speed': res[6],
                'cost': res[7],
                'rate': res[8],
            }
            data.append(d)
        cursor.close()
        db.close()
        return data

    def slaveFilpPower(self, roomId: str, speed: str = 'medium'):
        db = pymysql.connect(
            host=DATABASE_USER_HOST,
            port=DATABASE_USER_PORT,
            user=DATABASE_USER_NAME,
            password=DATABASE_USER_PASSWORD,
            database=DATABASE_SCHEMA,
            charset='utf8'
        )
        sql = 'update slave set power=(not power), showDetails=%s where id = %s'
        cursor = db.cursor()
        cursor.execute(sql, (True, roomId))
        db.commit()
        sql = 'select power from slave where id = %s'
        lock.acquire()
        cursor.execute(sql, roomId)
        lock.release()
        res = cursor.fetchone()[0]
        print(res)
        if res == '0':
            lock.acquire()
            self.update_cost_and_wind(roomId, '1', '1', '0')
            lock.release()
            self.update_slave_timer(roomId, 0)
            self.update_slave_min(roomId, 0)
        else:
            self.update_cost_and_wind(roomId, '1', speed, '1')
        cursor.close()
        db.close()

    def ExpectTemSet(self, roomId: str, temp: int):
        self.db.ping(reconnect=True)
        lock.acquire()
        self.cursor.execute("select expectTemp from slave where id=%s", roomId)
        res = self.cursor.fetchone()[0]
        exp_temp = temp
        self.cursor.execute(
            "update slave set expectTemp=%s, showDetails=%s where id=%s", (str(exp_temp), True, roomId))
        lock.release()
        self.update_cost_and_wind(roomId, '2', res, exp_temp)
        self.update_slave_timer(roomId, 0)
        self.update_slave_min(roomId, 0)
        self.db.commit()

    def InitTemSet(self, roomId: str, temp: int):
        self.db.ping(reconnect=True)
        lock.acquire()
        self.cursor.execute(
            "update slave set temp=%s, showDetails=%s where id=%s", (str(temp), True, roomId))
        lock.release()
        self.db.commit()

    def setSpeed(self, roomId: str, wind: str):
        res = self.get_slave_speed(roomId)
        lock.acquire()
        self.cursor.execute(
            "update slave set speed=%s, showDetails=%s where id=%s", (wind, True, roomId))
        lock.release()
        self.update_cost_and_wind(roomId, '3', res, wind)
        self.update_slave_timer(roomId, 0)
        self.update_slave_min(roomId, 0)
        self.db.commit()

    def get_OpRecord_id(self, Record: str):
        sql = 'select id from checkrecord where Record = {}'.format(Record)
        lock.acquire()
        self.cursor.execute(sql)
        lock.release()
        id = self.cursor.fetchone()[0]
        self.db.commit()
        return id

    def get_room_list(self):
        db = pymysql.connect(
        host=DATABASE_USER_HOST,
            port=DATABASE_USER_PORT,
            user=DATABASE_USER_NAME,
            password=DATABASE_USER_PASSWORD,
            database=DATABASE_SCHEMA,
            charset='utf8'
        )
        cursor = db.cursor()
        lock.acquire()
        cursor.execute("select * from slave")
        lock.release()
        db.commit()
        ret = []
        while 1:
            t = cursor.fetchone()
            temp = {}
            if t is None:
                break
            temp = {
                'id': t[0],
                'name': t[1],
                'idCard': t[2],
                'checkInDate': t[3],
                'cost': t[4],
                'expectTemp': t[5],
                'speed': t[6],
                'temp': t[7],
                'power': t[8],
                'timer': t[9],
                'haveCheckIn': t[10],
                'showDetails': t[11]
            }
            ret.append(temp)
        cursor.close()
        db.close()
        return ret

    def get_form(self, sd, ed, sr, er):
        sql = "select * from oprecord where time between \"{}\" and \"{}\"".format(sd, ed)
        self.cursor.execute(sql)
        ret = []
        all_record = self.cursor.fetchall()
        count = 0
        if all_record is not None:
            count = len(all_record)
        i = 0
        while i < count:
            t = all_record[i]
            if t is None:
                break
            rid = self.get_OpRecord_id(t[0])
            if int(sr[0]) <= int(rid) and int(rid) <= int(er[0]):
                ret.append({
                    "id": rid,
                    "time": t[1],
                    "type": t[2],
                    "old": t[3],
                    "new": t[4],
                    "wind": t[5],
                    "cost": t[6]
                })
            i = i + 1
        self.db.commit()
        return ret

    def update_state(self):
        db = pymysql.connect(
            host=DATABASE_USER_HOST,
            port=DATABASE_USER_PORT,
            user=DATABASE_USER_NAME,
            password=DATABASE_USER_PASSWORD,
            database=DATABASE_SCHEMA,
            charset='utf8'
        )
        wind = {'low': 60, 'medium': 60, 'high': 60, 'Shutdown': 60}
        for idx, slave in enumerate(self.slaves):
            if slave['power']:
                if slave.speed != speed_rec[idx]:
                    if slave.speed == 'medium':
                        if speed_rec[idx] == 'high':
                            self.schedule_queue_high.remove(idx)
                            print("self.schedule_queue_high", self.schedule_queue_high)
                            self.schedule_queue = self.schedule_queue_high + self.schedule_queue_medium + self.schedule_queue_low
                        else :
                            self.schedule_queue_low.remove(idx)
                            print("self.schedule_queue_low", self.schedule_queue_low)
                            self.schedule_queue = self.schedule_queue_high + self.schedule_queue_medium + self.schedule_queue_low
                    elif slave.speed == 'high':
                        if speed_rec[idx] == 'medium':
                            self.schedule_queue_medium.remove(idx)
                            print("self.schedule_queue_medium", self.schedule_queue_medium)
                            self.schedule_queue = self.schedule_queue_high + self.schedule_queue_medium + self.schedule_queue_low
                        else:
                            self.schedule_queue_low.remove(idx)
                            print("self.schedule_queue_low", self.schedule_queue_low)
                            self.schedule_queue = self.schedule_queue_high + self.schedule_queue_medium + self.schedule_queue_low
                    else:
                        if speed_rec[idx] == 'high':
                            self.schedule_queue_high.remove(idx)
                            print("self.schedule_queue_high", self.schedule_queue_high)
                            self.schedule_queue = self.schedule_queue_high + self.schedule_queue_medium + self.schedule_queue_low
                        else:
                            self.schedule_queue_medium.remove(idx)
                            print("self.schedule_queue_medium", self.schedule_queue_medium)
                            self.schedule_queue = self.schedule_queue_high + self.schedule_queue_medium + self.schedule_queue_low
                if idx not in self.schedule_queue:
                    speed_rec[idx] = slave.speed
                    print(speed_rec[idx])
                    if speed_rec[idx] == 'medium':
                        self.schedule_queue_medium.append(idx)
                        print("self.schedule_queue_medium", self.schedule_queue_medium)
                        self.schedule_queue = self.schedule_queue_high + self.schedule_queue_medium + self.schedule_queue_low
                    elif speed_rec[idx] == 'high':
                        self.schedule_queue_high.append(idx)
                        print("self.schedule_queue_high", self.schedule_queue_high)
                        self.schedule_queue = self.schedule_queue_high + self.schedule_queue_medium + self.schedule_queue_low
                    else:
                        self.schedule_queue_low.append(idx)
                        print("self.schedule_queue_low", self.schedule_queue_low)
                        self.schedule_queue = self.schedule_queue_high + self.schedule_queue_medium + self.schedule_queue_low
                if idx in self.blowing_list:
                    if slave['is_blowing_in'] == False:
                        roomid = trans_id_to_roomid(idx)
                        self.update_cost_and_wind(roomid, '5', '0', '1')
                        print("update_cost_and_wind")
                        slave['is_blowing_in'] = True
                        self.serve_start(roomid)
                    else:
                        if len(self.schedule_queue)>= 4:
                            serving_time[idx] = serving_time[idx]+1
                            print(idx,serving_time)
                            print("self.schedule_queue_medium",self.schedule_queue_medium)
                            if serving_time[idx] == 20:
                                roomid = trans_id_to_roomid(idx)
                                speed = slave['speed']
                                print(speed)
                                self.update_cost_and_wind(roomid, '3', speed, speed)
                                slave['is_blowing_in'] = False
                                if speed == "high":
                                    print("self.schedule_queue_high",self.schedule_queue_high)
                                    serving_time[idx] = 0
                                elif speed == "medium":
                                    self.schedule_queue_medium.remove(idx)
                                    self.schedule_queue_medium.append(idx)
                                    serving_time[idx] = 0
                                    print("self.schedule_queue_medium", self.schedule_queue_medium)
                                    self.schedule_queue = self.schedule_queue_high + self.schedule_queue_medium + self.schedule_queue_low
                                else:
                                    self.schedule_queue_low.remove(idx)
                                    self.schedule_queue_low.append(idx)
                                    serving_time[idx] = 0
                                    print("self.schedule_queue_low", self.schedule_queue_low)
                                    self.schedule_queue = self.schedule_queue_high + self.schedule_queue_medium + self.schedule_queue_low
                        else:
                            serving_time[idx] = 0
                else:
                    if slave['is_blowing_in'] == True:
                        roomid = trans_id_to_roomid(idx)
                        self.update_cost_and_wind(roomid, '5', '1', '0')
                        slave['is_blowing_in'] = False
                        self.serve_done(roomid)
            else:
                if idx in self.schedule_queue_medium:
                    self.schedule_queue_medium.remove(idx)
                    self.schedule_queue = self.schedule_queue_high + self.schedule_queue_medium + self.schedule_queue_low
                if idx in self.schedule_queue_high:
                    self.schedule_queue_high.remove(idx)
                    self.schedule_queue = self.schedule_queue_high + self.schedule_queue_medium + self.schedule_queue_low
                if idx in self.schedule_queue_low:
                    self.schedule_queue_low.remove(idx)
                    self.schedule_queue = self.schedule_queue_high + self.schedule_queue_medium + self.schedule_queue_low
                if slave['is_blowing_in'] == True:
                    roomid = trans_id_to_roomid(idx)
                    self.update_cost_and_wind(roomid, '5', '1', '0')
                    slave['is_blowing_in'] = False
                    self.serve_done(roomid)
            if slave['power'] == True and slave['is_blowing_in'] == True:
                roomid = trans_id_to_roomid(idx)
                tim = int(self.get_slave_timer(str(roomid)))
                if tim != 0:
                    if tim % wind[slave.speed] == 0:
                        if float(slave.expectTemp) - float(slave.temp) >= 0.5:
                            slave.temp = str(float(slave.temp) + 0.5)
                            print("更新")
                        elif float(slave.expectTemp) - float(slave.temp) <= -0.5:
                            slave.temp = str(float(slave.temp) - 0.5)
                            print("更新")
            else:
                if self.opened_time % wind['Shutdown'] == 0:
                    if slave.init_temper > float(slave.temp):
                        slave.temp = str(float(slave.temp) + 0.5)
                    elif slave.init_temper < float(slave.temp):
                        slave.temp = str(float(slave.temp) - 0.5)
            detail_str = "%s" % "1" if slave._showDetails else "0"
            cursor = db.cursor()
            roomid = trans_id_to_roomid(idx)
            lock.acquire()
            cursor.execute("update slave set name=%s, idCard=%s, temp=%s, expectTemp=%s,showDetails=%s where id=%s",
                           (slave.name, slave.idCard, slave.temp, slave.expectTemp,detail_str, str(roomid)))
            lock.release()
            db.commit()
        cursor.close()
        db.close()

    def schedule(self):
        '''
        self.blowing_list = list(set(self.blowing_list))
        self.schedule_queue = list(set(self.schedule_queue))
        if self.opened_time % 4 == 0:
            if self.blowing_list.__len__() > 0:
                temp_idx = self.blowing_list[0]
                self.blowing_list.remove(temp_idx)
                self.schedule_queue.append(temp_idx)
                self.slaves[temp_idx]['is_blowing_in'] = False
                self.update_cost_and_wind(temp_idx,'5','1','0')
        print("\033c\n")
        print("送风队列:",self.blowing_list)
        print("等待队列:", self.schedule_queue)
        '''
        print("self.schedule_queue:",self.schedule_queue)
        num_elements_to_add = min(3, len(self.schedule_queue))
        elements_to_add = self.schedule_queue[:num_elements_to_add]
        self.blowing_list = elements_to_add
        print("blowing_list =", elements_to_add)
        '''
        for idx in elements_to_add:
            self.slaves[idx].is_blowing_in = True
            if self.blowing_list.__len__() < 3:
                print("<3")
                if self.schedule_queue.__len__() != 0:
                    print(self.schedule_queue)
                    idx = self.schedule_queue[0]
                    self.schedule_queue.pop(0)
                    self.blowing_list.append(idx)
                    print("blowing_list.append",idx)
                    self.slaves[idx].is_blowing_in = True
        '''

    def background(self):
        while 1:
            try:
                self.opened_time += 1
                time.sleep(1)
                self.respond_to_request()
                self.schedule()
                self.update_state()
                for i in range(self.SLAVE_NUM):
                    roomid = trans_id_to_roomid(i)
                    power = self.get_slave_power(str(roomid))
                    if power == '1':
                        tim = int(self.get_slave_timer(str(roomid)))
                        min = int(self.get_slave_min(str(roomid)))
                        if tim % 60 == 0 and tim != 0:
                            print("now time = %s" % (tim))
                            self.update_cost_and_wind(str(roomid), '4', '0', '0')
                            self.update_slave_timer(str(roomid), 0)
                            self.update_slave_min(str(roomid), min+1)
                        else:
                            if self.slaves[i].is_blowing_in == False:
                                self.update_slave_timer(str(roomid), 0)
                                self.update_slave_min(str(roomid), 0)
                            else:
                                self.update_slave_timer(str(roomid), tim + 6)
            except Exception as e:
                print(e)
                print("********出现了一下错误***********:", e)
                time.sleep(1)
                print("尝试重连")
                self.db.ping(reconnect=True)
                print("重连成功")

    def respond_to_request(self):
        while not self.request_queue.empty():
            request = self.request_queue.get()
            request()

    def print_list(self, roomId: str):
        db = pymysql.connect(
            host=DATABASE_USER_HOST,
            port=DATABASE_USER_PORT,
            user=DATABASE_USER_NAME,
            password=DATABASE_USER_PASSWORD,
            database=DATABASE_SCHEMA,
            charset='utf8'
        )
        cursor = db.cursor()
        lock.acquire()
        cursor.execute("select * from detail where room_id = %s",roomId)
        lock.release()
        columns = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()
        df = pd.DataFrame(rows, columns=columns)
        df = df.drop(columns = ['record','have_done'])
        detail_file = roomId + '.xlsx'
        df.to_excel(detail_file, index=True)
        cursor = db.cursor()
        lock.acquire()
        cursor.execute("select roomid,checkInDate,checkOutDate,cost from bill where roomid = %s", roomId)
        lock.release()
        columns = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()
        bf = pd.DataFrame(rows, columns=columns)
        bill_file = roomId + 'bill.xlsx'
        bf.to_excel(bill_file, index=False)
        count = df['speed'].tolist()
        day = 1
        for i in range(len(count)):
            if i > 0 and count[i] == count[i-1]:
                day += 1
        room_fees = {
            '101': 100,
            '102': 125,
            '103': 150,
            '104': 200,
            '105': 100
        }
        rf = {
            'room_id': [roomId],
            'AccFee': [room_fees[roomId] * day]
        }
        rf = pd.DataFrame(rf)
        AccFee_file = roomId + 'AccFee.xlsx'
        rf.to_excel(AccFee_file, index=False)

if __name__ == "__main__":
    controller = Controller()
    print(controller.keys())
