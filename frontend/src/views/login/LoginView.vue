<template>
  <div class="login-page">
    <div id="loginbackground">
      <LoginCard />
    </div>
  </div>
</template>

<script>
  import LoginCard from "../../components/LoginCard/logincard.vue"
  export default {
    name: 'LoginView',
    components: {
      LoginCard
    }
  }
</script>

<style scoped>
.login-page body, html {
  margin: 0;
  height: 100%;
  font-family: 'Arial', sans-serif;
  background-size: cover;
  background-position: center;
  overflow: hidden;
}

#loginbackground {
  display: flex;
  justify-content: center;
  align-items: center;
  width: 100vw;
  height: 100vh;
  position: relative;
  opacity: 0.9;
}

.login-page body::before {
  content: "";
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  background: rgba(255, 255, 255, 0.1); 
  backdrop-filter: blur(1px);
  z-index: 0;
}
</style>
