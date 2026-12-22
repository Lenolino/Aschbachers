<script setup>
import { ref } from 'vue'
import { LockKeyhole, PawPrint } from '@lucide/vue'
import { api, session } from '../api.js'
import PasswordInput from '../components/PasswordInput.vue'

const answer = ref('')
const pending = ref(false)
const error = ref('')
async function enter() {
  if (pending.value) return
  pending.value = true
  error.value = ''
  try {
    session.value = await api('/session', 'POST', { answer: answer.value })
  } catch (err) {
    error.value = err.message
  } finally {
    pending.value = false
  }
}
</script>
<template>
  <main class="entrance">
    <form class="gate" @submit.prevent="enter">
      <div class="flourish"><i></i><img src="/zweig.svg" alt=""><i></i></div>
      <h1>Die Aschbachers</h1>
      <p class="welcome">Willkommen im Familienarchiv</p>
      <div class="paw"><PawPrint aria-hidden="true" /></div>
      <label for="family-answer">Wie hieß der Aschbacher Hund?</label>
      <PasswordInput id="family-answer" placeholder="Deine Antwort" v-model="answer" />
      <p v-if="error" class="error" role="alert">{{ error }}</p>
      <button class="primary" :disabled="pending || !answer.trim()">{{ pending ? 'Wird geprüft …' : 'Anmelden' }}</button>
      <small><LockKeyhole aria-hidden="true" /> Nur für die Familie</small>
    </form>
  </main>
</template>
