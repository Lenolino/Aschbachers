<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Network, Images, UserRoundPlus, LogOut, ShieldCheck, Shield } from '@lucide/vue'
import { admin, session, api, notify } from '../api'
import Modal from './Modal.vue'
import PasswordInput from './PasswordInput.vue'

const route = useRoute()
const router = useRouter()
const show = ref(false)
const password = ref('')
const error = ref('')
const busy = ref(false)
const tabs = [
  { label: 'Stammbaum', path: '/stammbaum', icon: Network },
  { label: 'Neues Familienmitglied', path: '/neu', icon: UserRoundPlus },
  { label: 'Fotoalben', path: '/alben', icon: Images },
]
function selected(tab) {
  return route.path.startsWith(tab.path) || (tab.path === '/stammbaum' && route.path.startsWith('/person/'))
}
function dismiss() {
  error.value = ''
  show.value = false
  password.value = ''
}
async function changeRole() {
  busy.value = true
  error.value = ''
  try {
    session.value = admin.value ? await api('/session/admin', 'DELETE')
      : await api('/session/admin', 'POST', { password: password.value })
    dismiss()
    notify(admin.value ? 'Admin-Zugang freigeschaltet.' : 'Admin-Zugang beendet.')
  } catch (err) {
    error.value = err.message
  } finally {
    busy.value = false
  }
}
async function logout() {
  if (busy.value) return
  busy.value = true
  try {
    session.value = await api('/session', 'DELETE')
    router.replace('/stammbaum')
  } catch (err) { notify('Abmelden fehlgeschlagen. ' + err.message) }
  finally { busy.value = false }
}
</script>

<template>
  <header class="top">
    <div class="bar">
      <RouterLink class="brand" to="/stammbaum"><img src="/zweig.svg" alt="">Die Aschbachers</RouterLink>
      <nav aria-label="Hauptmenü">
        <RouterLink v-for="tab in tabs" :key="tab.path" :to="tab.path" :class="{ current: selected(tab) }">
          <component :is="tab.icon" aria-hidden="true" /><span>{{ tab.label }}</span>
        </RouterLink>
      </nav>
      <div class="tools">
        <span v-if="session.demo" class="tag" title="Separater Bereich mit Beispieldaten">Demo</span>
        <button class="icon" :class="{ active: admin }" title="Admin-Bereich" aria-label="Admin-Bereich" @click="show = true">
          <ShieldCheck v-if="admin" /><Shield v-else />
        </button>
        <button class="icon" title="Abmelden" aria-label="Abmelden" :disabled="busy" @click="logout"><LogOut /></button>
      </div>
    </div>
  </header>
  <Modal v-if="show" label="Admin-Bereich" :busy="busy" @dismiss="dismiss">
    <h2>Admin-Bereich</h2>
    <form v-if="session.canUnlock" @submit.prevent="changeRole" class="stack">
      <p v-if="admin">Du kannst bis {{ new Date(session.adminUntil * 1000).toLocaleTimeString('de-AT', { hour: '2-digit', minute: '2-digit' }) }} Uhr Mitglieder, Alben und Dateien löschen.</p>
      <template v-else>
        <p>Zum Löschen von Mitgliedern, Alben und Dateien brauchst du das separate Admin-Passwort.</p>
        <div>
          <label for="admin">Admin-Passwort</label>
          <PasswordInput id="admin" v-model="password" placeholder="Passwort" focus />
        </div>
      </template>
      <p v-if="error" role="alert" class="error">{{ error }}</p>
      <button class="primary" :disabled="busy">{{ admin ? 'Admin-Zugang beenden' : 'Freischalten' }}</button>
    </form>
    <p v-else>Der Admin-Zugang ist noch nicht eingerichtet. Richte ihn mit start.py --admin ein; bis dahin sind Löschungen gesperrt.</p>
  </Modal>
</template>
