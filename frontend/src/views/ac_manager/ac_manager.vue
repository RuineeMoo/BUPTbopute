<template>
<div class="container" style="background-image: url('./src/assets/room.jpg');">
    <el-card class="box-card" style="position: fixed; top: 50px; left: 300px; height: 300px; width: 450px; border-radius: 30px; box-shadow: 0px 0px 50px black; box-shadow: inset 5px 5px 10px gray, inset -5px -5px 10px gray; border: none;">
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
                <div class="info-value">{{ form1.currentTemperature }}</div>
            </el-col>
            <el-col :span="12">
                <div class="info-label">设定温度：</div>
                <div class="info-value">{{ form1.setTemperature }}</div>
            </el-col>
        </el-row>

        <el-row class="info-row">
            <el-col :span="12">
                <div class="info-label">当前风速：</div>
                <div class="info-value">{{ form1.currentWindSpeed }}</div>
            </el-col>
            <el-col :span="12">
                <div class="info-label">设定风速：</div>
                <div class="info-value">{{ form1.setWindSpeed }}</div>
            </el-col>
        </el-row>

        <el-row class="info-row">
            <el-col :span="24">
                <div class="info-label">空调费用：</div>
                <div class="info-value">{{ form1.airConditioningCost }}</div>
            </el-col>
        </el-row>
    </div>

    <div class="row">
        <el-form ref="form1" :model="form1" inline>
            <el-form-item label="房间号">
                <el-input :value="form1.id" style="width: 200px;" disabled></el-input>
            </el-form-item>
        </el-form>
    </div>
    </el-card>
    <el-card class="box-card" style="position: fixed; top: 50px; right: 300px; height: 300px; width: 450px; border-radius: 30px; box-shadow: 0px 0px 50px black; box-shadow: inset 5px 5px 10px gray, inset -5px -5px 10px gray; border: none;">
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
                <div class="info-value">{{ form2.currentTemperature }}</div>
            </el-col>
            <el-col :span="12">
                <div class="info-label">设定温度：</div>
                <div class="info-value">{{ form2.setTemperature }}</div>
            </el-col>
        </el-row>

        <el-row class="info-row">
            <el-col :span="12">
                <div class="info-label">当前风速：</div>
                <div class="info-value">{{ form2.currentWindSpeed }}</div>
            </el-col>
            <el-col :span="12">
                <div class="info-label">设定风速：</div>
                <div class="info-value">{{ form2.setWindSpeed }}</div>
            </el-col>
        </el-row>

        <el-row class="info-row">
            <el-col :span="24">
                <div class="info-label">空调费用：</div>
                <div class="info-value">{{ form2.airConditioningCost }}</div>
            </el-col>
        </el-row>
    </div>

    <div class="row">
        <el-form ref="form1" :model="form1" inline>
            <el-form-item label="房间号">
                <el-input :value="form2.id" style="width: 200px;" disabled></el-input>
            </el-form-item>
        </el-form>
    </div>
    </el-card>
    <el-card class="box-card" style="position: fixed; bottom: 50px; left: 50px; height: 300px; width: 450px; border-radius: 30px; box-shadow: 0px 0px 50px black; box-shadow: inset 5px 5px 10px gray, inset -5px -5px 10px gray; border: none;">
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
                <div class="info-value">{{ form3.currentTemperature }}</div>
            </el-col>
            <el-col :span="12">
                <div class="info-label">设定温度：</div>
                <div class="info-value">{{ form3.setTemperature }}</div>
            </el-col>
        </el-row>

        <el-row class="info-row">
            <el-col :span="12">
                <div class="info-label">当前风速：</div>
                <div class="info-value">{{ form3.currentWindSpeed }}</div>
            </el-col>
            <el-col :span="12">
                <div class="info-label">设定风速：</div>
                <div class="info-value">{{ form3.setWindSpeed }}</div>
            </el-col>
        </el-row>

        <el-row class="info-row">
            <el-col :span="24">
                <div class="info-label">空调费用：</div>
                <div class="info-value">{{ form3.airConditioningCost }}</div>
            </el-col>
        </el-row>
    </div>

    <div class="row">
        <el-form ref="form1" :model="form1" inline>
            <el-form-item label="房间号">
                <el-input :value="form3.id" style="width: 200px;" disabled></el-input>
            </el-form-item>
        </el-form>
    </div>
    </el-card>
    <el-card class="box-card" style="position: fixed; bottom: 50px; margin: auto; height: 300px; width: 450px; border-radius: 30px; box-shadow: 0px 0px 50px black; box-shadow: inset 5px 5px 10px gray, inset -5px -5px 10px gray; border: none;">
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
                <div class="info-value">{{ form4.currentTemperature }}</div>
            </el-col>
            <el-col :span="12">
                <div class="info-label">设定温度：</div>
                <div class="info-value">{{ form4.setTemperature }}</div>
            </el-col>
        </el-row>

        <el-row class="info-row">
            <el-col :span="12">
                <div class="info-label">当前风速：</div>
                <div class="info-value">{{ form4.currentWindSpeed }}</div>
            </el-col>
            <el-col :span="12">
                <div class="info-label">设定风速：</div>
                <div class="info-value">{{ form4.setWindSpeed }}</div>
            </el-col>
        </el-row>

        <el-row class="info-row">
            <el-col :span="24">
                <div class="info-label">空调费用：</div>
                <div class="info-value">{{ form4.airConditioningCost }}</div>
            </el-col>
        </el-row>
    </div>

    <div class="row">
        <el-form ref="form1" :model="form1" inline>
            <el-form-item label="房间号">
                <el-input :value="form4.id" style="width: 200px;" disabled></el-input>
            </el-form-item>
        </el-form>
    </div>
    </el-card>
    <el-card class="box-card" style="position: fixed; bottom: 50px; right: 50px; height: 300px; width: 450px; border-radius: 30px; box-shadow: 0px 0px 50px black; box-shadow: inset 5px 5px 10px gray, inset -5px -5px 10px gray; border: none;">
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
                <div class="info-value">{{ form5.currentTemperature }}</div>
            </el-col>
            <el-col :span="12">
                <div class="info-label">设定温度：</div>
                <div class="info-value">{{ form5.setTemperature }}</div>
            </el-col>
        </el-row>

        <el-row class="info-row">
            <el-col :span="12">
                <div class="info-label">当前风速：</div>
                <div class="info-value">{{ form5.currentWindSpeed }}</div>
            </el-col>
            <el-col :span="12">
                <div class="info-label">设定风速：</div>
                <div class="info-value">{{ form5.setWindSpeed }}</div>
            </el-col>
        </el-row>

        <el-row class="info-row">
            <el-col :span="24">
                <div class="info-label">空调费用：</div>
                <div class="info-value">{{ form5.airConditioningCost }}</div>
            </el-col>
        </el-row>
    </div>

    <div class="row">
        <el-form ref="form1" :model="form1" inline>
            <el-form-item label="房间号">
                <el-input :value="form5.id" style="width: 200px;" disabled></el-input>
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
            id: '101',
            currentTemperature: null,
            setTemperature: null,
            currentWindSpeed: null,
            setWindSpeed: null,
            airConditioningCost: null,
        },
        form2: {
            id: '102',
            isPoweredOn: false,
            currentTemperature: null,
            setTemperature: null,
            currentWindSpeed: null,
            setWindSpeed: null,
            airConditioningCost: null,
        },
        form3: {
            id: '103',
            currentTemperature: null,
            setTemperature: null,
            currentWindSpeed: null,
            setWindSpeed: null,
            airConditioningCost: null,
        },
        form4: {
            id: '104',
            currentTemperature: null,
            setTemperature: null,
            currentWindSpeed: null,
            setWindSpeed: null,
            airConditioningCost: null,
        },
        form5: {
            id: '105',
            currentTemperature: null,
            setTemperature: null,
            currentWindSpeed: null,
            setWindSpeed: null,
            airConditioningCost: null,
        },
        nowTime: '',
    };
},
created() {

},
mounted() {
    this.updateTime();
    this.anotherTimer = setInterval(this.updateTime, 1000);
    this.timer = setInterval(() => {
            this.currentTime = new Date();
            this.fetchRoomInfo();
        }, 5000);
  },
computed: {
},
beforeDestroy() {
    if (this.intervalId) {
        clearInterval(this.intervalId);
    }
    clearInterval(this.anotherTimer);
},
methods: {
    fetchRoomInfo(){
        api.getQueryRoomInfo({
            room_number: this.form1.id
        }).then(res => {
            console.log("res:", res);
            this.form1.currentTemperature = res.data.cur_temperature;
            this.form1.setTemperature = res.data.set_temperature;
            this.form1.currentWindSpeed = res.data.speed;
            this.form1.setWindSpeed = res.data.speed;
            this.form1.airConditioningCost = res.data.bill;
        });
        api.getQueryRoomInfo({
            room_number: this.form2.id
        }).then(res => {
            console.log("res:", res);
            this.form2.currentTemperature = res.data.cur_temperature;
            this.form2.setTemperature = res.data.set_temperature;
            this.form2.currentWindSpeed = res.data.speed;
            this.form2.setWindSpeed = res.data.speed;
            this.form2.airConditioningCost = res.data.bill;
        });
        api.getQueryRoomInfo({
            room_number: this.form3.id
        }).then(res => {
            console.log("res:", res);
            this.form3.currentTemperature = res.data.cur_temperature;
            this.form3.setTemperature = res.data.set_temperature;
            this.form3.currentWindSpeed = res.data.speed;
            this.form3.setWindSpeed = res.data.speed;
            this.form3.airConditioningCost = res.data.bill;
        });
        api.getQueryRoomInfo({
            room_number: this.form4.id
        }).then(res => {
            console.log("res:", res);
            this.form4.currentTemperature = res.data.cur_temperature;
            this.form4.setTemperature = res.data.set_temperature;
            this.form4.currentWindSpeed = res.data.speed;
            this.form4.setWindSpeed = res.data.speed;
            this.form4.airConditioningCost = res.data.bill;
        });
        api.getQueryRoomInfo({
            room_number: this.form5.id
        }).then(res => {
            console.log("res:", res);
            this.form5.currentTemperature = res.data.cur_temperature;
            this.form5.setTemperature = res.data.set_temperature;
            this.form5.currentWindSpeed = res.data.speed;
            this.form5.setWindSpeed = res.data.speed;
            this.form5.airConditioningCost = res.data.bill;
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
