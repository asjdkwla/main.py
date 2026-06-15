<template>
  <div id="app-layout">
    <AppNav />
    <main class="main-content">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import AppNav from './components/AppNav.vue'
</script>

<style scoped>
#app-layout {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}
.main-content {
  flex: 1;
  padding: 20px;
  max-width: 1400px;
  width: 100%;
  margin: 0 auto;
}
</style>
