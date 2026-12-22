<script setup>
import { computed, ref } from 'vue'
import { ChevronLeft, ChevronRight, Download } from '@lucide/vue'
import { mediaURL } from '../api'
import Modal from './Modal.vue'

const props = defineProps({ entries: Array, start: Number })
defineEmits(['dismiss'])
const index = ref(props.start)
const current = computed(() => props.entries[index.value])
const broken = ref(false)
function move(by) {
  index.value = (index.value + props.entries.length + by) % props.entries.length
  broken.value = false
}
function key(event) {
  if (event.target.tagName === 'VIDEO') return
  if (event.key === 'ArrowRight') move(1)
  if (event.key === 'ArrowLeft') move(-1)
}
</script>
<template>
  <Modal label="Galerie" wide @dismiss="$emit('dismiss')" @keydown="key">
    <div class="viewer">
      <div class="stage">
        <p v-if="broken" role="alert">Dein Browser kann diese Datei nicht anzeigen. Du kannst das Original herunterladen.</p>
        <video v-else-if="current.kind === 'video'" :key="'v' + current.id" :src="mediaURL(current.id)"
          :poster="mediaURL(current.id, true)" controls playsinline @error="broken = true"></video>
        <img v-else :key="current.id" :src="mediaURL(current.id)" :alt="current.original_name" @error="broken = true" />
      </div>
      <div class="viewer-controls">
        <button class="icon" aria-label="Zurück" :disabled="entries.length < 2" @click="move(-1)"><ChevronLeft /></button>
        <span aria-live="polite">{{ index + 1 }} / {{ entries.length }}</span>
        <button class="icon" aria-label="Weiter" :disabled="entries.length < 2" @click="move(1)"><ChevronRight /></button>
        <a class="icon" :href="mediaURL(current.id)" :download="current.original_name" title="Original herunterladen" aria-label="Original herunterladen"><Download /></a>
      </div>
    </div>
  </Modal>
</template>
