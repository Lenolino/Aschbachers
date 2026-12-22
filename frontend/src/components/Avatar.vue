<script setup>
import { ref } from 'vue'
import { UserRound } from '@lucide/vue'
defineProps({ person: Object, large: Boolean, preview: String })
const missing = ref(false)
</script>

<template>
  <span class="avatar" :class="{ big: large }">
    <img v-if="preview || (person?.has_photo && !missing)"
      :src="preview || '/api/members/' + person.id + '/photo?small=' + !large + '&v=' + encodeURIComponent(person.updated_at)"
      :alt="large ? (person?.name || 'Fotovorschau') : ''" @error="missing = true" :loading="large ? 'eager' : 'lazy'">
    <UserRound v-else aria-hidden="true" :stroke-width="1.4" />
  </span>
</template>
