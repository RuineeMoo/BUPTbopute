<template>
<div class="container" style="background-image: url('./src/assets/room.jpg');">
    <el-card class="box-card" style="height: 500px; border-radius: 30px; box-shadow: 0px 0px 50px black; box-shadow: inset 5px 5px 10px gray, inset -5px -5px 10px gray; border: none;">
    <h2>Air-conditioning</h2>
    <div class="info-box" style="height: 150px; box-shadow: inset 5px 5px 20px #006666, inset -5px -5px 20px #006666;">
        <el-row class="info-row">
            <el-col :span="12">
                <div class="info-label">时间：</div>
                <div class="info-value">{{ nowTime }}</div>
            </el-col>
        </el-row>
        <el-row class="info-row">
            <el-col :span="12">
                <div class="info-label">当前温度：</div>
                <div class="info-value">{{ currentTemperature }}</div>
            </el-col>
            <el-col :span="12">
                <div class="info-label">设定温度：</div>
                <div class="info-value">{{ setTemperature }}</div>
            </el-col>
        </el-row>

        <el-row class="info-row">
            <el-col :span="12">
                <div class="info-label">当前风速：</div>
                <div class="info-value">{{ currentWindSpeed }}</div>
            </el-col>
            <el-col :span="12">
                <div class="info-label">设定风速：</div>
                <div class="info-value">{{ setWindSpeed }}</div>
            </el-col>
        </el-row>

        <el-row class="info-row">
            <el-col :span="24">
                <div class="info-label">空调费用：</div>
                <div class="info-value">{{ airConditioningCost }}</div>
            </el-col>
        </el-row>
    </div>

    <div class="row">
        <el-form ref="form1" :model="form1" inline>
            <el-form-item label="房间号">
                <el-input :value="form1.field1" style="width: 200px;" disabled></el-input>
            </el-form-item>
            <el-form-item>
                <el-button :class="buttonClass" @click="togglePower">{{ powerButtonLabel }}</el-button>
            </el-form-item>
        </el-form>
    </div>

    <div class="row">
    <el-form ref="form2" :model="form2" inline>
        <el-form-item label="设置温度">
            <el-input v-model="form2.field2" style="width: 200px;"></el-input>
        </el-form-item>
        <el-form-item>
            <el-button type="primary" @click="submitForm('form2')">SET</el-button>
        </el-form-item>
    </el-form>
    </div>

    <div class="row">
        <el-form ref="form3" :model="form3" inline>
            <el-form-item label="设置风速">
                <el-select v-model="form3.field3" placeholder="请选择" style="width: 200px;">
                <el-option label="Low" value="Low"></el-option>
                <el-option label="Medium" value="Medium"></el-option>
                <el-option label="High" value="High"></el-option>
                </el-select>
            </el-form-item>
            <el-form-item>
                <el-button type="primary" @click="submitForm('form3')">SET</el-button>
            </el-form-item>
        </el-form>
    </div>
    </el-card>
</div>
</template>

<script>
import api from '../../api';
export default {
data() {
    return {
        form1: {
            field1: ''
        },
        form2: {
            field2: ''
        },
        form3: {
            field3: ''
        },
        nowTime: '',
        haveOn: false,
        isPoweredOn: false,
        currentTemperature: null,
        setTemperature: null,
        realSetTemperature: null,
        currentWindSpeed: null,
        setWindSpeed: null,
        airConditioningCost: null,
    };
},
created() {
    if (this.$route.query.roomNumber) {
        this.form1.field1 = this.$route.query.roomNumber;
    }
},
mounted() {
    this.updateTime();
    this.anotherTimer = setInterval(this.updateTime, 1000);
    this.timer = setInterval(() => {
            this.currentTime = new Date();
            this.calculateTemperature();
        }, 20000);
  },
computed: {
    buttonClass() {
        return this.isPoweredOn ? 'button-on' : 'button-off';
    },
    powerButtonLabel() {
        return this.isPoweredOn ? '关机' : '开机';
    }
},
beforeDestroy() {
    if (this.intervalId) {
        clearInterval(this.intervalId);
    }
    clearInterval(this.anotherTimer);
},
methods: {
    togglePower() {
        this.isPoweredOn = !this.isPoweredOn;
        console.log(this.isPoweredOn ? "开机" : "关机");
        if (this.isPoweredOn) {
            this.intervalId = setInterval(this.fetchRoomInfo, 5000);
            this.fetchAirConditioningInfo();
        }
        else {
            this.turnOFF();
        }
        this.initialTime = new Date();
        this.currentTime = new Date();
        const room1_init = 32;
        const room2_init = 28;
        const room3_init = 30;
        const room4_init = 29;
        const room5_init = 35;
        /*const room1_init = 10;
        const room2_init = 15;
        const room3_init = 18;
        const room4_init = 12;
        const room5_init = 14;*/
        const temp_init_dict = {
            "101": room1_init,
            "102": room2_init,
            "103": room3_init,
            "104": room4_init,
            "105": room5_init
        };
        if(!this.haveOn) {
            this.haveOn = true;
            this.currTemp = temp_init_dict[this.form1.field1];
        }
        if(this.isPoweredOn) {
            this.realSetTemperature = this.setTemperature;
        }
        else {
            this.realSetTemperature = temp_init_dict[this.form1.field1];
        }
        console.log("当前温度：", this.currTemp)
        clearInterval(this.timer);
        this.timer = setInterval(() => {
            this.currentTime = new Date();
            this.calculateTemperature();
        }, 20000);
    },
    calculateTemperature() {
        if (this.currTemp == this.realSetTemperature) {
            return;
        }
        else if (this.currTemp > this.realSetTemperature) {
            this.currTemp -= 0.5 ;
        }
        else {
            this.currTemp += 0.5 ;
        }
        console.log("当前温度：", this.currTemp)
        console.log("发送请求")
    },
    fetchRoomInfo(){
        this.send_cur_temperature();
        api.getQueryRoomInfo({
            room_number: this.form1.field1
        }).then(res => {
            console.log("res:", res);
            this.currentTemperature = this.currTemp;
            if(this.isPoweredOn) {
                this.realSetTemperature = res.data.set_temperature;
                this.setTemperature = this.realSetTemperature;
            }
            this.currentWindSpeed = res.data.speed;
            this.setWindSpeed = res.data.speed;
            this.airConditioningCost = res.data.bill;
        }).catch(err => {
            console.error('Error fetching room info:', err);
            alert("error！");
        });
    },
    send_cur_temperature() {
        console.log("发送出去的温度：", this.currTemp)
        api.postCurTemperature({
            room_number: this.form1.field1, current_temp: this.currTemp
        }).catch(err => {
            console.log(err);
            console.log('send failed');
            alert("请检查房间号是否正确！");
        });
    },
    fetchAirConditioningInfo() {
        this.fetchRoomInfo();
        this.submitForm('form1');
    },
    submitForm(form_name) {
        if(form_name === "form1") {
            api.postTurnOn({
                room_number: this.form1.field1
            }).then(res => {
                console.log(res);
                if (res) {
                    console.log('turn on success');
                    console.log(res.data);
                }
            }).catch(err => {
                console.log(err);
                console.log('turn on failed');
                alert("开机失败，请检查房间号是否正确！");
            });
        } else if (form_name === "form2") {
            api.postSetTemperature({
                room_number: this.form1.field1, temperature: parseInt(this.form2.field2)
            }).catch(err =>{
                console.log(err);
                console.log('set failed');
                alert("请检查房间号是否正确！");
            });
        } else if (form_name === "form3") {
            let speed_ = this.form3.field3;
            speed_ = speed_.toLowerCase();
            api.postSetSpeed({
                room_number: this.form1.field1, speed: speed_
            }).catch(err =>{
                console.log(err);
                console.log('set failed');
                alert("请检查房间号是否正确！");
            });
        }
    },
    turnOFF() {
        api.postTurnOff({
            room_number: this.form1.field1
        }).then(res => {
            console.log(res);
            if (res) {
                console.log('turn off success');
                console.log(res.data);
            }
        }).catch(err => {
            console.log(err);
            console.log('turn off failed');
            alert("关机失败，请检查房间号是否正确！");
        });
    },
    updateTime() {
      const now = new Date();
      this.nowTime = now.toLocaleTimeString();
    }
}
};
</script>

<style scoped>
.container {
display: flex;
justify-content: center;
align-items: center;
height: 100vh;
}

.box-card {
width: 33%;
}

.info-box {
border: 1px solid #dcdfe6;
padding: 10px;
margin-bottom: 20px;
flex-direction: column;
background-color:#049797;
}

.row {
margin-bottom: 20px;
}

.button-on {
    background-color: #f85050;
}

.button-off {

}

.info-row {
  margin-bottom: 10px;
}

.info-label, .info-value {
  display: inline-block;
}

.info-label {
  margin-right: 10px;
}
</style>
