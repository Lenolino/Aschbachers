<script setup>
import { computed, onUnmounted, ref } from 'vue'
import { onBeforeRouteLeave, useRoute } from 'vue-router'
import { Upload, Images, CirclePlay, ImagePlus, X, Trash2 } from '@lucide/vue'
import { admin, api, fileError, mediaURL, notify, session, upload, useLoad } from '../api'
import LoadState from '../components/LoadState.vue'
import Viewer from '../components/Viewer.vue'

const path = '/albums/' + useRoute().params.id
const album = ref(null)
const { loading, error, reload } = useLoad(async () => { album.value = await api(path) })
const limits = session.value.limits
const accept = [...limits.images, ...limits.videos].map(t => '.' + t).join(',')
const input = ref(null)
const opened = ref(null)
const jobs = ref([])
const sending = ref(false)
const hovering = ref(false)
const mediaToDelete = ref(null)
const deleting = ref(false)
const deleteError = ref('')
const failed = computed(() => jobs.value.filter(job => job.error))
const current = computed(() => jobs.value.find(job => job.active))
const position = computed(() => jobs.value.findIndex(job => job.active) + 1)
let disposed = false
onUnmounted(() => { disposed = true })
onBeforeRouteLeave(() => {
  if (session.value?.authenticated && sending.value) {
    notify('Bitte warte, bis das Hochladen abgeschlossen ist.')
    return false
  }
  return true
})

async function queue(files) {
  hovering.value = false
  if (!album.value || sending.value || !files?.length) return
  jobs.value = Array.from(files, file => ({ file, name: file.name, progress: 0, error: fileError(file, true) }))
  if (input.value) input.value.value = ''
  sending.value = true
  let count = 0
  try {
    for (const job of jobs.value) {
      if (disposed || !session.value.authenticated) return
      if (job.error) continue
      job.active = true
      const data = new FormData()
      data.append('file', job.file)
      try {
        const added = await upload(path + '/media', 'POST', data, v => { job.progress = v })
        album.value.media.push(added)
        count++
      } catch (err) { job.error = err.message }
      finally { job.active = false }
    }
    if (count) notify(count === 1 ? 'Eine Datei hinzugefügt.' : count + ' Dateien hinzugefügt.')
  } finally {
    sending.value = false
    for (const job of jobs.value) delete job.file
  }
}
function confirmDelete(item) {
  mediaToDelete.value = item
  deleteError.value = ''
}
function dismissDelete() {
  if (deleting.value) return
  mediaToDelete.value = null
  deleteError.value = ''
}
async function removeMedia() {
  if (!mediaToDelete.value || !admin.value || deleting.value) return
  deleting.value = true
  deleteError.value = ''
  try {
    await api('/media/' + mediaToDelete.value.id, 'DELETE')
    album.value.media = album.value.media.filter(item => item.id !== mediaToDelete.value.id)
    notify('Die Datei wurde gelöscht.')
    mediaToDelete.value = null
  } catch (err) { deleteError.value = err.message }
  finally { deleting.value = false }
}
</script>
<template>
  <main class="wrap gallery" @dragover.prevent="hovering = true" @dragleave.self="hovering = false" @drop.prevent="queue($event.dataTransfer.files)">
    <RouterLink class="back" to="/alben"><Images /> Alle Fotoalben</RouterLink>
    <LoadState :loading="loading" :error="error" @retry="reload">
      <template v-if="album">
        <div class="heading">
          <div><h1>{{ album.title }}</h1><p v-if="album.description">{{ album.description }}</p></div>
          <input type="file" ref="input" :accept="accept" multiple hidden @change="queue($event.target.files)">
          <button class="primary" :disabled="sending" @click="input.click()"><Upload /> Dateien hinzufügen</button>
        </div>
        <p class="limits">Fotos bis {{ limits.photoMB }} MB ({{ limits.images.join(', ').toUpperCase() }})<template v-if="limits.videos.length">
          · Videos bis {{ limits.videoMB }} MB ({{ limits.videos.join(', ').toUpperCase() }})</template> · Je Datei</p>
        <div class="transfer" v-if="current" role="status">
          <p>{{ position }} von {{ jobs.length }} · {{ current.name }} · {{ current.progress === 100 ? 'Wird verarbeitet …' : current.progress + ' %' }}</p>
          <progress :value="current.progress" max="100" aria-label="Fortschritt der aktuellen Datei"></progress>
        </div>
        <div v-if="failed.length" role="alert" class="transfer error">
          <button v-if="!sending" class="icon" aria-label="Fehler ausblenden" @click="jobs = []"><X /></button>
          <p v-for="(job, i) in failed" :key="i">{{ job.name }} – {{ job.error }}</p>
        </div>
        <button v-if="!album.media.length || hovering" class="drop" :class="{ over: hovering }"
          :disabled="sending" @click="input.click()" @dragleave.stop="hovering = false">
          <ImagePlus /><strong>Fotos oder Videos hier ablegen</strong><span>oder auf dem Gerät auswählen</span>
        </button>
        <div class="gallery-grid">
          <div v-for="(item, i) in album.media" :key="item.id" class="gallery-item">
            <button class="gallery-photo" :aria-label="'Öffnen: ' + item.original_name" @click="opened = i">
              <img loading="lazy" :src="mediaURL(item.id, true)" alt="">
              <CirclePlay v-if="item.kind === 'video'" />
            </button>
            <button v-if="admin" class="icon media-delete" :disabled="sending"
              :aria-label="'Datei löschen: ' + item.original_name" title="Datei löschen" @click="confirmDelete(item)">
              <Trash2 />
            </button>
          </div>
        </div>
        <Viewer v-if="opened !== null" :entries="album.media" :start="opened" @dismiss="opened = null" />
      </template>
    </LoadState>
    <Modal v-if="mediaToDelete" label="Datei löschen" :busy="deleting" @dismiss="dismissDelete">
      <h2>Datei löschen?</h2>
      <p><strong>{{ mediaToDelete.original_name }}</strong> wird endgültig aus diesem Album gelöscht.</p>
      <p v-if="deleteError" role="alert" class="error">{{ deleteError }}</p>
      <div class="actions">
        <button class="secondary" :disabled="deleting" @click="dismissDelete">Abbrechen</button>
        <button class="primary red" :disabled="deleting || !admin" @click="removeMedia">Endgültig löschen</button>
      </div>
    </Modal>
  </main>
</template>
