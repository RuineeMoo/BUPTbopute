<template>
    <el-header style="background-color: lightgray; width: 100%;">
        <div class="text item" style="padding: 5px;">身份: {{ identity }}</div>
    </el-header>
</template>

<script>
export default {
  props: {
    identity: String,
    num: Number,
    total: Number,
  },
  data() {
    return {}
  },
}

</script>