<script setup>
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Camera, Network, Check } from '@lucide/vue'
import { api, fileError, localDay, notify, session, upload, useLoad, useObjectURL } from '../api'
import Avatar from '../components/Avatar.vue'
import RelativeField from '../components/RelativeField.vue'
import LoadState from '../components/LoadState.vue'

const route = useRoute()
const router = useRouter()
const id = Number(route.params.id) || null
const limits = session.value.limits
const people = ref([])
const profile = ref(null)
const form = ref({ name: '', birthdate: '', parents: [], children: [] })
const { loading, error, reload } = useLoad(async () => {
  const all = await api('/members')
  people.value = all.filter(p => p.id !== id).sort((a,b) => a.name.localeCompare(b.name, 'de'))
  if (id) {
    const current = await api('/members/' + id)
    profile.value = current
    const { name, birthdate, parents, children, updated_at } = current
    form.value = { name, birthdate, parents, children, updated_at }
  } else {
    for (const [field, query] of [['parents', 'elternteil'], ['children', 'kind']]) {
      const value = Number(route.query[query])
      if (all.some(p => p.id === value)) form.value[field] = [value]
    }
  }
})

const file = ref(null)
const fileInput = ref(null)
const { preview, change } = useObjectURL()
const progress = ref(0)
const saving = ref(false)
const problem = ref('')
const fileProblem = ref('')
const cancelPath = computed(() => id ? '/person/' + id : '/stammbaum')

function choose(e) {
  const next = e.target.files?.[0]
  if (!next) return
  fileProblem.value = fileError(next)
  file.value = fileProblem.value ? null : next
  change(file.value)
  e.target.value = ''
}
function resetPhoto() {
  change(null)
  file.value = null
  fileProblem.value = ''
}
async function save() {
  if (saving.value || fileProblem.value) return
  if (!form.value.name.trim()) {
    problem.value = 'Bitte gib den vollständigen Namen ein.'
    return
  }
  saving.value = true
  progress.value = 0
  problem.value = ''
  try {
    const data = new FormData()
    data.append('data', JSON.stringify(form.value))
    if (file.value) data.append('photo', file.value)
    const result = await upload(id ? '/members/' + id : '/members', id ? 'PUT' : 'POST',
      data, percent => { progress.value = percent })
    notify(id ? 'Änderungen gespeichert.' : result.name + ' wurde eingetragen.')
    await router.replace(id ? '/person/' + id : { path: '/stammbaum', query: { fokus: result.id } })
  } catch (err) { problem.value = err.message }
  finally { saving.value = false }
}
</script>
<template>
  <main class="wrap narrow">
    <RouterLink class="back" to="/stammbaum"><Network /> Zum Stammbaum</RouterLink>
    <LoadState :loading="loading" :error="error" @retry="reload">
      <form class="paper edit" @submit.prevent="save">
        <h1>{{ id ? 'Profil bearbeiten' : 'Neues Familienmitglied' }}</h1>
        <p>Mit * markierte Felder sind erforderlich.</p>
        <fieldset :disabled="saving">
          <div class="photo-picker">
            <Avatar :person="profile" :preview="preview" large />
            <div>
              <input ref="fileInput" type="file" hidden :accept="limits.images.map(v => '.' + v).join(',')" @change="choose">
              <button type="button" class="secondary" @click="fileInput.click()">
                <Camera /> {{ preview || profile?.has_photo ? 'Foto ersetzen' : 'Foto auswählen' }}
              </button>
              <p class="muted">Optional · {{ limits.images.join(', ').toUpperCase() }} · bis {{ limits.photoMB }} MB</p>
              <p class="error" v-if="fileProblem" role="alert">{{ fileProblem }}</p>
              <button v-if="file || fileProblem" class="text-button" type="button" @click="resetPhoto">Auswahl zurücksetzen</button>
            </div>
          </div>
          <div class="fields">
            <div><label for="full-name">Vollständiger Name *</label>
              <input id="full-name" v-model.trim="form.name" required maxlength="120" placeholder="Vor- und Nachname" autocomplete="off"></div>
            <div><label for="dob">Geburtsdatum *</label>
              <input type="date" id="dob" v-model="form.birthdate" required min="0001-01-01" :max="localDay()"></div>
          </div>
          <section class="connect">
            <h2>Im Stammbaum einordnen</h2>
            <template v-if="people.length">
              <p>Wähle bereits eingetragene Eltern oder Kinder dieser Person. Mit dem × löst du eine Verbindung.</p>
              <div class="fields">
                <RelativeField title="Eltern" id="parents" v-model="form.parents" :people="people" :exclude="form.children" />
                <RelativeField title="Kinder" id="children" v-model="form.children" :people="people" :exclude="form.parents" />
              </div>
            </template>
            <p v-else>Sobald weitere Mitglieder eingetragen sind, kannst du hier Eltern und Kinder auswählen.</p>
          </section>
          <p v-if="problem" role="alert" class="error">{{ problem }}</p>
          <progress v-if="file && saving" :value="progress" max="100" aria-label="Profilfoto hochladen" />
          <div class="actions">
            <RouterLink v-if="!saving" class="text-button" :to="cancelPath">Abbrechen</RouterLink>
            <button class="primary" :disabled="saving || !!fileProblem">
              <Check /> {{ saving ? 'Wird gespeichert …' : id ? 'Änderungen speichern' : 'Mitglied hinzufügen' }}
            </button>
          </div>
        </fieldset>
      </form>
    </LoadState>
  </main>
</template>
