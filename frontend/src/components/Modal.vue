<script setup>
import { onMounted, onBeforeUnmount, ref } from 'vue'
import { X } from '@lucide/vue'
const props = defineProps({ label: String, busy: Boolean, wide: Boolean })
const emit = defineEmits(['dismiss'])
const dialog = ref(null)
function close() { if (!props.busy) emit('dismiss') }
onMounted(() => dialog.value.showModal())
onBeforeUnmount(() => dialog.value?.close())
</script>
<template>
  <dialog ref="dialog" :class="{ wide }" :aria-label="label" @cancel.prevent="close"
    @click.self="close">
    <section class="modal-body">
      <button type="button" class="icon close" :disabled="busy" title="Schließen" aria-label="Schließen" @click="close"><X /></button>
      <slot />
    </section>
  </dialog>
</template>
