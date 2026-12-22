<script setup>
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { CalendarDays, Pencil, Trash2, Network, UserRoundPlus } from '@lucide/vue'
import { admin, api, fullDate, notify, useLoad, year } from '../api'
import Avatar from '../components/Avatar.vue'
import Modal from '../components/Modal.vue'
import LoadState from '../components/LoadState.vue'

const route = useRoute()
const router = useRouter()
const person = ref(null)
const people = ref([])
const confirm = ref(false)
const busy = ref(false)
const message = ref('')
const { loading, error, reload } = useLoad(async () => {
  const [profile, all] = await Promise.all([api('/members/' + route.params.id), api('/members')])
  person.value = profile
  people.value = all
})
const groups = computed(() => [
  { title: 'Eltern', add: 'Elternteil ergänzen', query: 'kind', ids: person.value.parents },
  { title: 'Kinder', add: 'Kind ergänzen', query: 'elternteil', ids: person.value.children },
])
async function remove() {
  busy.value = true
  try {
    await api('/members/' + person.value.id, 'DELETE')
    notify('Das Mitglied wurde gelöscht.')
    router.replace('/stammbaum')
  } catch (err) { message.value = err.message }
  finally { busy.value = false }
}
</script>

<template>
  <main class="wrap narrow">
    <RouterLink class="back" :to="{path:'/stammbaum', query:{ fokus:route.params.id }}"><Network /> Zum Stammbaum</RouterLink>
    <LoadState :loading="loading" :error="error" @retry="reload">
      <article class="paper profile" v-if="person">
        <div class="portrait-band orchard"></div>
        <Avatar :person="person" large />
        <h1>{{ person.name }}</h1>
        <p class="birthday"><CalendarDays /> Geboren am {{ fullDate(person.birthdate) }}</p>
        <RouterLink class="secondary" :to="'/person/' + person.id + '/bearbeiten'"><Pencil /> Informationen bearbeiten</RouterLink>
        <section class="relations">
          <div v-for="group in groups" :key="group.title">
            <h2>{{ group.title }}</h2>
            <RouterLink v-for="p in people.filter(p => group.ids.includes(p.id))" :key="p.id" :to="'/person/' + p.id" class="mini-person">
              <Avatar :person="p" /><span>{{ p.name }}<small>geb. {{ year(p) }}</small></span>
            </RouterLink>
            <p v-if="!group.ids.length" class="muted">Noch keine Einträge</p>
            <RouterLink class="text-button" :to="{ path:'/neu', query: { [group.query]: person.id } }"><UserRoundPlus />{{ group.add }}</RouterLink>
          </div>
        </section>
        <button v-if="admin" class="text-button danger" @click="confirm = true"><Trash2 /> Mitglied löschen</button>
      </article>
    </LoadState>
    <Modal v-if="confirm && person" label="Mitglied löschen" :busy="busy" @dismiss="confirm = false">
      <h2>Mitglied löschen?</h2>
      <p>Das Profil von <strong>{{ person.name }}</strong> wird samt Foto und Verbindungen endgültig gelöscht. Verwandte und Fotoalben bleiben erhalten.</p>
      <p role="alert" class="error" v-if="message">{{ message }}</p>
      <div class="actions">
        <button class="secondary" :disabled="busy" @click="confirm = false">Abbrechen</button>
        <button class="primary red" :disabled="busy || !admin" @click="remove">Endgültig löschen</button>
      </div>
    </Modal>
  </main>
</template>
