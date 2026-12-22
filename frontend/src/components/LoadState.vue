<script setup>
import { LoaderCircle, RefreshCw } from '@lucide/vue'
defineProps({ loading: Boolean, error: String })
defineEmits(['retry'])
</script>
<template>
  <div v-if="loading" class="state" role="status"><LoaderCircle class="spin" /> Einen Moment …</div>
  <div v-else-if="error" class="state" role="alert">
    <p class="error">{{ error }}</p>
    <button class="secondary" @click="$emit('retry')"><RefreshCw /> Erneut versuchen</button>
  </div>
  <slot v-else />
</template>
