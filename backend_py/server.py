from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_socketio import SocketIO, emit
from controller import *
from controller import trans_roomid_to_id

CONTROLLER = Controller()
center = CONTROLLER.center_data()
app = Flask('server')
CORS(app)
app.config['SECRET_KEY'] = '199624f47e49f3fb1e3f66484f4f7814'
socketio = SocketIO(app, cors_allowed_origins="*")
CONTROLLER.socketio = socketio


@socketio.on('connect')
def handle_connect():
    print('received connection!')


@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected!')


@socketio.on('message')
def handle_message(message):
    print("receive: " + message)


@app.route('/')
@app.route('/home')
def home():
    return "Server Home"


@socketio.on('update_rooms')
def handle_update_rooms():
    d = CONTROLLER.get_all_room()
    emit("getRooms", d)


@app.route('/api/login', methods=['POST'])
def login():
    req = request.get_json(force=True)
    print(req)
    if CONTROLLER.login(req['account'], req['password']) == False:
        return jsonify({'identity': 9})
    return jsonify({'identity': CONTROLLER.login(req['account'], req['password']),
                    'status': 200})


@app.route('/api/checkin', methods=['POST'])
def checkIn():
    req = request.get_json(force=True)
    print(req)
    req['checkInDate'] = time.strftime('%Y-%m-%d %H:%M:%S ', time.localtime(time.time()))
    req['haveCheckIn'] = True
    id = trans_roomid_to_id(int(req['room_number']))
    CONTROLLER.slaves[id].checkInDate = req['checkInDate']
    CONTROLLER.slaves[id].haveCheckIn = req['haveCheckIn']
    CONTROLLER.slaves[id]._showDetails = True
    print(CONTROLLER.slaves[id].__dict__)
    CONTROLLER.checkIn(req['room_number'], CONTROLLER.slaves[id].name, CONTROLLER.slaves[id].idCard, req['checkInDate'], CONTROLLER.slaves[id]._showDetails)
    print("checkin")
    d = CONTROLLER.get_all_room()
    socketio.emit("getRooms", d)
    return req


@app.route('/api/checkout', methods=['POST'])
def checkOut():
    req = request.get_json(force=True)
    print(req)
    for k in req.keys():
        if k == 'room_number':
            continue
        if k == 'power' or k == '_showDetails':
            req[k] = 'False'
        else:
            req[k] = ''
    id = trans_roomid_to_id(int(req['room_number']))
    CONTROLLER.slaves[id].__dict__.update(CONTROLLER.slave_init[id])
    now_time = time.strftime('%Y-%m-%d %H:%M:%S ', time.localtime(time.time()))
    CONTROLLER.checkOut(req['room_number'], now_time)
    socketio.emit("getRooms", CONTROLLER.get_all_room())
    return req


@app.route('/api/turn_on', methods=['POST'])
def turn_on_Power():
    req = request.get_json(force=True)
    print(req)
    roomid = int(req['room_number'])
    id = trans_roomid_to_id(roomid)
    print(id)
    CONTROLLER.slaves[id]['power'] = 1
    def task(roomid):
        CONTROLLER.slaveFilpPower(str(roomid), CONTROLLER.slaves[id]['speed'])
    send_and_wait_task(task, roomid)
    CONTROLLER.respond_to_request()
    CONTROLLER.update_state()
    data = CONTROLLER.get_one_room(req['room_number'])
    socketio.emit("getRooms", CONTROLLER.get_all_room())
    return jsonify(data)


@app.route('/api/turn_off', methods=['POST'])
def turn_off_Power():
    req = request.get_json(force=True)
    print(req)
    roomid = int(req['room_number'])
    id = trans_roomid_to_id(roomid)
    CONTROLLER.slaves[id]['power'] = 0
    def task(roomid):
        CONTROLLER.slaveFilpPower(str(roomid))
    send_and_wait_task(task, roomid)
    CONTROLLER.respond_to_request()
    CONTROLLER.update_state()
    data = CONTROLLER.get_one_room(req['room_number'])
    socketio.emit("getRooms", CONTROLLER.get_all_room())
    return jsonify(data)


@app.route('/api/setTemperature', methods=['POST'])
def expecttemp_set():
    req = request.get_json(force=True)
    print(req)
    roomid = int(req['room_number'])
    id = trans_roomid_to_id(roomid)
    CONTROLLER.slaves[id].expectTemp = int(req['temperature'])
    def task(roomid):
        CONTROLLER.ExpectTemSet(str(roomid), int(req['temperature']))
    send_and_wait_task(task, roomid)
    CONTROLLER.respond_to_request()
    CONTROLLER.update_state()
    data = CONTROLLER.get_one_room(str(roomid))
    print(data)
    socketio.emit("getRooms", CONTROLLER.get_all_room())
    return jsonify(data)


@app.route('/api/setTemperature_init', methods=['POST'])
def init_temp_set():
    req = request.get_json(force=True)
    print(req)
    roomid = int(req['room_number'])
    id = trans_roomid_to_id(roomid)
    CONTROLLER.slaves[id].temp = int(req['temperature'])
    CONTROLLER.slaves[id].init_temper = int(req['temperature'])
    def task(roomid):
        CONTROLLER.InitTemSet(str(roomid), int(req['temperature']))
    send_and_wait_task(task, roomid)
    CONTROLLER.respond_to_request()
    CONTROLLER.update_state()
    data = CONTROLLER.get_one_room(req['room_number'])
    print(data)
    socketio.emit("getRooms", CONTROLLER.get_all_room())
    return jsonify(data)


@app.route('/api/setSpeed', methods=['POST'])
def slave_set_speed():
    req = request.get_json(force=True)
    print(req)
    roomid = int(req['room_number'])
    id = trans_roomid_to_id((roomid))
    speed = req['speed'].lower()
    CONTROLLER.slaves[id]['speed'] = speed
    def task(roomid):
        CONTROLLER.setSpeed(roomid, req['speed'])
    send_and_wait_task(task, roomid)
    CONTROLLER.respond_to_request()
    CONTROLLER.update_state()
    data = CONTROLLER.get_one_room(req['room_number'])
    socketio.emit("getRooms", CONTROLLER.get_all_room())
    return jsonify(data)


@app.route('/api/query_room_info/', methods=['GET'])
def query_room_info():
    roomid = request.args.get('room_number', default=1, type=int)
    data = CONTROLLER.get_one_room(str(roomid))
    d = {
        'cur_temperature': data['temp'],
        'set_temperature': int(data['expectTemp']),
        'speed': str(data['speed']),
        'bill': data['cost']
    }
    return jsonify(d)


def send_and_wait_task(t, id):
    def task():
        t(id)
        return
    CONTROLLER.request_queue.put(task)


@app.route('/api/rooms/updateRooms', methods=['POST'])
def slave_updateRooms():
    req = request.get_json(force=True)
    for slave_state in req:
        CONTROLLER.slaves[int(slave_state['id'])].__dict__.update(slave_state)
        slave = CONTROLLER.slaves[int(slave_state['id'])]
        db = pymysql.connect("localhost", DATABASE_USER_NAME,
                             DATABASE_USER_PASSWORD, DATABASE_SCHEMA)
        cursor = db.cursor()
        cursor.execute("update slave set name=%s, idCard=%s where id=%s",
                       (slave.name, slave.idCard, slave.id))
        cursor.close()
        db.commit()
        db.close()
    return jsonify([s.__dict__ for s in CONTROLLER.slaves])


@app.route('/api/query_room_bill', methods=['GET'])
def query_room_bill():
    roomid = request.args.get('room_number', default=1, type=int)
    data = CONTROLLER.get_room_bill(str(roomid))
    return jsonify(data)


@app.route('/api/query_schedule', methods=['GET'])
def query_schedule():
    serving_queue = []
    waiting_queue = []
    schedule_all = CONTROLLER.schedule_queue
    blowing_list = CONTROLLER.blowing_list
    schedule = list(set(schedule_all) - set(blowing_list))
    for i in schedule:
        roomid = trans_id_to_roomid(i)
        waiting_queue.append(roomid)
    for i in blowing_list:
        roomid = trans_id_to_roomid(i)
        serving_queue.append(roomid)
    data = {
        'serving_queue': serving_queue,
        'waiting_queue': waiting_queue
    }
    return jsonify(data)


@app.route('/api/detail_bill', methods=['GET'])
def query_room_detail():
    roomid = request.args.get('room_number', default=1, type=int)
    data = CONTROLLER.get_room_detail(str(roomid))
    return jsonify(data)


@app.route('/api/form/roomList', methods=['GET'])
def get_room_list():
    ret = CONTROLLER.get_room_list()
    print(ret)
    return jsonify(ret)


@app.route('/api/send_current_temp', methods=['POST'])
def send_temp():
    req = request.get_json(force=True)
    print(req)
    roomid = int(req['room_number'])
    id = trans_roomid_to_id((roomid))
    current_temp = req['current_temp']
    CONTROLLER.slaves[id]['temp'] = float(current_temp)


if __name__ == "__main__":
    th = threading.Thread(target=CONTROLLER.background, name="我是后台线程")
    th.daemon = True
    th.start()
    socketio.run(app, host='10.29.68.174', allow_unsafe_werkzeug=True, port=8080)
    print("server.py中: main 函数退出.")
