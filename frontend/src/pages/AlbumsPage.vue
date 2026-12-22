<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { Images, Plus, ImagePlus, Trash2 } from '@lucide/vue'
import { admin, api, mediaURL, notify, useLoad } from '../api'
import LoadState from '../components/LoadState.vue'
import Modal from '../components/Modal.vue'

const router = useRouter()
const albums = ref([])
const { loading, error, reload } = useLoad(async () => { albums.value = await api('/albums') })
const show = ref(false)
const title = ref('')
const desc = ref('')
const busy = ref(false)
const issue = ref('')
const albumToDelete = ref(null)
const deleting = ref(false)
const deleteIssue = ref('')
function dismiss() {
  show.value = false
  issue.value = title.value = desc.value = ''
}
function confirmDelete(album) {
  albumToDelete.value = album
  deleteIssue.value = ''
}
function dismissDelete() {
  if (deleting.value) return
  albumToDelete.value = null
  deleteIssue.value = ''
}
async function create() {
  busy.value = true
  issue.value = ''
  try {
    const album = await api('/albums', 'POST', { title: title.value, description: desc.value })
    notify('Album erstellt.')
    router.push('/alben/' + album.id)
  } catch (err) { issue.value = err.message }
  finally { busy.value = false }
}
async function removeAlbum() {
  if (!albumToDelete.value || !admin.value || deleting.value) return
  deleting.value = true
  deleteIssue.value = ''
  try {
    await api('/albums/' + albumToDelete.value.id, 'DELETE')
    albums.value = albums.value.filter(album => album.id !== albumToDelete.value.id)
    notify('Das Album und alle enthaltenen Dateien wurden gelöscht.')
    albumToDelete.value = null
  } catch (err) { deleteIssue.value = err.message }
  finally { deleting.value = false }
}
</script>
<template>
  <main class="wrap">
    <div class="heading">
      <div><h1>Fotoalben</h1><p>Gemeinsame Erinnerungen in Bildern und Videos</p></div>
      <button class="primary" @click="show = true"><Plus /> Neues Album</button>
    </div>
    <LoadState :loading="loading" :error="error" @retry="reload">
      <div class="empty orchard" v-if="!albums.length">
        <Images /><h2>Das erste Album</h2><p>Lege ein Album an, um Fotos und Videos mit der Familie zu teilen.</p>
        <button class="primary" @click="show = true"><Plus /> Album erstellen</button>
      </div>
      <div v-else class="albums">
        <article class="album" v-for="album in albums" :key="album.id">
          <RouterLink class="album-link" :to="'/alben/' + album.id">
            <div class="album-cover">
              <img v-if="album.cover" :src="mediaURL(album.cover, true)" alt="" loading="lazy"><ImagePlus v-else />
            </div>
            <div class="album-text">
              <h2>{{ album.title }}</h2>
              <p v-if="album.description">{{ album.description }}</p>
              <small><Images />{{ album.count === 0 ? 'Noch leer' : album.count + (album.count === 1 ? ' Datei' : ' Dateien') }}</small>
            </div>
          </RouterLink>
          <button v-if="admin" class="text-button danger album-delete" @click="confirmDelete(album)">
            <Trash2 /> Album löschen
          </button>
        </article>
      </div>
    </LoadState>
    <Modal v-if="show" label="Neues Album" :busy="busy" @dismiss="dismiss">
      <h2>Neues Album</h2>
      <form class="stack" @submit.prevent="create">
        <div>
          <label for="album">Albumname *</label>
          <input id="album" required autofocus maxlength="100" v-model.trim="title" placeholder="Z. B. Weihnachten in Krems">
        </div>
        <div>
          <label for="desc">Beschreibung (optional)</label>
          <textarea id="desc" maxlength="1000" v-model.trim="desc" placeholder="Was möchtet ihr festhalten?" rows="4"></textarea>
        </div>
        <p class="error" v-if="issue" role="alert">{{ issue }}</p>
        <div class="actions">
          <button type="button" class="text-button" @click="dismiss" :disabled="busy">Abbrechen</button>
          <button class="primary" :disabled="busy || !title.trim()">Album erstellen</button>
        </div>
      </form>
    </Modal>
    <Modal v-if="albumToDelete" label="Album löschen" :busy="deleting" @dismiss="dismissDelete">
      <h2>Album löschen?</h2>
      <p><strong>{{ albumToDelete.title }}</strong> und alle darin enthaltenen Fotos und Videos werden endgültig gelöscht.</p>
      <p v-if="deleteIssue" role="alert" class="error">{{ deleteIssue }}</p>
      <div class="actions">
        <button class="secondary" :disabled="deleting" @click="dismissDelete">Abbrechen</button>
        <button class="primary red" :disabled="deleting || !admin" @click="removeAlbum">Endgültig löschen</button>
      </div>
    </Modal>
  </main>
</template>
