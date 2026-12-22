<script setup>
import { onMounted, onUnmounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { api, session, notice } from './api'
import LoginPage from './pages/LoginPage.vue'
import TopBar from './components/TopBar.vue'
import LoadState from './components/LoadState.vue'

const route = useRoute()
const error = ref('')
async function init() {
  error.value = ''
  try { session.value = await api('/session') }
  catch (err) { error.value = err.message }
}
function resume(e) { if (e.persisted) location.reload() }
onMounted(() => { init(); window.addEventListener('pageshow', resume) })
onUnmounted(() => window.removeEventListener('pageshow', resume))
watch(() => route.path, () => {
  document.title = 'Die Aschbachers'
})
</script>

<template>
  <LoadState v-if="!session" :loading="!error" :error="error" @retry="init" />
  <LoginPage v-else-if="!session.authenticated" />
  <template v-else>
    <TopBar />
    <RouterView :key="route.path" />
  </template>
  <div class="toast" v-if="notice" role="status">{{ notice }}</div>
</template>
