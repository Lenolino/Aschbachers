<script setup>
import { ref } from 'vue'
import { Eye, EyeOff, KeyRound } from '@lucide/vue'
const value = defineModel({ type: String, default: '' })
defineProps({ id: String, placeholder: String, focus: Boolean })
const visible = ref(false)
</script>
<template>
  <div class="password-field">
    <KeyRound aria-hidden="true" />
    <input :id="id" v-model="value" :type="visible ? 'text' : 'password'" required maxlength="256"
      :autofocus="focus" :placeholder="placeholder" autocomplete="current-password" spellcheck="false" autocapitalize="off">
    <button class="icon" type="button" :aria-label="visible ? 'Eingabe verbergen' : 'Eingabe anzeigen'" @click="visible = !visible">
      <EyeOff v-if="visible" /><Eye v-else />
    </button>
  </div>
</template>
