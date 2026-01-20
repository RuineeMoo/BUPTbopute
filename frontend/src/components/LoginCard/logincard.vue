<template>
  <el-card shadow="always" style="width: 500px;">
      <el-col :span="12">
        <div style="margin-bottom: 30px;">
            <h2 style="margin-left: 60px;">BUPT</h2>
            <h3 style="margin-left: 60px;">波普特廉价酒店系统</h3>
        </div>
        <LoginForm />
      </el-col>
  </el-card>
</template>

<script setup>
import LoginForm from "./loginform.vue";
</script>

<style scoped>

</style>