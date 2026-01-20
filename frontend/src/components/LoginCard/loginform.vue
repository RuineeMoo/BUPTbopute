<template>
  <div style="margin: 20px"></div>
  <el-form :label-position="labelPosition" label-width="100px" :model="formLabelAlign" style="width: 400px">
    <el-form-item label="用户名">
      <el-input v-model="formLabelAlign.username" type="text" placeholder="Please Input..."/>
    </el-form-item>

    <el-form-item label="密码">
      <el-input v-model="formLabelAlign.password" type="password" placeholder="Please Input..."/>
    </el-form-item>

    <el-form-item>
      <div style="width: 75%"></div>
      <el-button type="primary" @click="onSubmit">Login</el-button>
    </el-form-item>
  </el-form>
</template>

<script>
import api from '../../api';
import { ElMessage } from 'element-plus';
import {h} from 'vue';

export default {
  name: 'LoginForm',
  components: {
  },
  data() {
    return {
      labelPosition: 'right',
      formLabelAlign: {
        username: '',
        password: '',
      },
      code_value: ''
    }
  },
  methods: {
    onSubmit() {
        let role = null;
        if (this.formLabelAlign.username == 'reception') {
          role = 'reception';
        }
        else if (this.formLabelAlign.username == 'acmanager') {
          role = 'acmanager';
        }
        else if (this.formLabelAlign.username == '101') {
          role = '101';
        }
        else if (this.formLabelAlign.username == '102') {
          role = '102';
        }
        else if (this.formLabelAlign.username == '103') {
          role = '103';
        }
        else if (this.formLabelAlign.username == '104') {
          role = '104';
        }
        else if (this.formLabelAlign.username == '105') {
          role = '105';
        }
        this.$store.commit('setLogin', role);
        this.redirectUser(role);
    },
    redirectUser(role) {
      if(role == 'reception') {
        this.$router.push('/reception');
      }
      else if(role == 'acmanager') {
        this.$router.push('/acmanager');
      }
      else if(role == '101' || '102' || '103' || '104' || '105') {
        this.$router.push({ name: 'Client', query: { roomNumber: role } })
      }
    }
  }
}
</script>

<style scoped>

</style>