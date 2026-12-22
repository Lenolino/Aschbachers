<script setup>
import { computed, nextTick, onUnmounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { Search, Network, List, Plus, Minus, Maximize, UserRoundPlus, X, Trees } from '@lucide/vue'
import { api, useLoad, year } from '../api'
import { arrange } from '../treeLayout'
import Avatar from '../components/Avatar.vue'
import LoadState from '../components/LoadState.vue'

const route = useRoute()
const people = ref([])
const layout = computed(() => arrange(people.value))
const query = ref('')
const mode = ref('baum')
const scale = ref(1)
const panel = ref(null)
const selected = ref(Number(route.query.fokus) || null)
const sorted = computed(() => [...people.value].sort((a, b) => a.name.localeCompare(b.name, 'de-AT')))
const matches = computed(() => sorted.value.filter(p =>
  p.name.toLocaleLowerCase('de-AT').includes(query.value.trim().toLocaleLowerCase('de-AT'))))
const { loading, error, reload } = useLoad(async () => { people.value = await api('/members') })

function center(node, smooth = false) {
  const el = panel.value
  if (!el) return
  el.scrollTo({
    left: (node?.x ?? layout.value.width / 2) * scale.value - el.clientWidth / 2,
    top: node ? (node.y + (node.height ?? 0) / 2) * scale.value - el.clientHeight / 2 : 0,
    behavior: smooth ? 'smooth' : 'instant',
  })
}
async function focusPerson(id) {
  query.value = ''
  selected.value = id
  await nextTick()
  center(layout.value.nodes.find(p => p.person.id === id), true)
}
async function fit(showAll = true) {
  const el = panel.value
  if (!el) return
  const { width, height } = layout.value
  const fitted = Math.min(1, el.clientWidth / width, el.clientHeight / height)
  scale.value = Math.max(showAll ? 0.28 : 0.86, fitted)
  await nextTick()
  center(showAll ? null : layout.value.nodes.find(n => n.person.id === selected.value))
}
async function zoom(step) {
  const el = panel.value
  const x = el.scrollWidth > el.clientWidth ? (el.scrollLeft + el.clientWidth / 2) / scale.value : layout.value.width / 2
  const y = el.scrollHeight > el.clientHeight ? (el.scrollTop + el.clientHeight / 2) / scale.value : layout.value.height / 2
  scale.value = Math.max(0.28, Math.min(1.7, scale.value + step))
  await nextTick()
  center({ x, y })
}
watch(panel, el => { if (el) nextTick(() => fit(false)) })
let drag = null
let suppressClick = false
function startPan(event) {
  if (event.pointerType !== 'mouse' || event.button !== 0) return
  suppressClick = false
  drag = { x: event.clientX, y: event.clientY, left: panel.value.scrollLeft, top: panel.value.scrollTop }
  window.addEventListener('pointerup', stopPan, { once: true })
}
function pan(event) {
  if (!drag || !panel.value) return
  const dx = event.clientX - drag.x
  const dy = event.clientY - drag.y
  if (Math.abs(dx) + Math.abs(dy) < 6) return
  suppressClick = true
  panel.value.scrollTo(drag.left - dx, drag.top - dy)
}
function stopPan() {
  drag = null
  setTimeout(() => { suppressClick = false }, 0)
}
function ignoreDrag(event) {
  if (suppressClick) { event.preventDefault(); event.stopPropagation() }
}
onUnmounted(() => window.removeEventListener('pointerup', stopPan))
</script>

<template>
  <main class="wrap tree-page">
    <div class="heading">
      <div>
        <h1>Unser Stammbaum</h1>
        <p v-if="people.length">{{ people.length }} {{ people.length === 1 ? 'Person' : 'Personen' }} <b>·</b>
          {{ layout.levels }} {{ layout.levels === 1 ? 'Generation' : 'Generationen' }}</p>
      </div>
      <div v-if="people.length" class="tree-controls">
        <div class="search">
          <Search aria-hidden="true" />
          <input v-model="query" placeholder="Name suchen" aria-label="Name suchen" maxlength="120"
            @keydown.esc="query = ''" @keydown.enter.prevent="mode === 'baum' && matches.length && focusPerson(matches[0].id)">
          <button v-if="query" class="icon" aria-label="Suche löschen" @click="query = ''"><X /></button>
          <div v-if="mode === 'baum' && query.trim()" class="suggestions">
            <button v-for="p in matches" :key="p.id" @click="focusPerson(p.id)"><Avatar :person="p" />
              <span>{{ p.name }} · {{ year(p) }}</span></button>
            <p v-if="!matches.length">Kein Name gefunden.</p>
          </div>
        </div>
        <div class="switch" aria-label="Ansicht">
          <button title="Stammbaum" aria-label="Stammbaum" :aria-pressed="mode === 'baum'" @click="mode = 'baum'"><Network /></button>
          <button title="Liste" aria-label="Liste" :aria-pressed="mode === 'liste'" @click="mode = 'liste'"><List /></button>
        </div>
      </div>
    </div>
    <LoadState :loading="loading" :error="error" @retry="reload">
      <div v-if="!people.length" class="empty orchard">
        <Trees /><h2>Hier beginnt eure Geschichte</h2>
        <p>Trage die erste Person ein. Ihre Eltern und Kinder kannst du später ergänzen.</p>
        <RouterLink class="primary" to="/neu"><UserRoundPlus /> Erstes Mitglied eintragen</RouterLink>
      </div>
      <template v-else-if="mode === 'baum'">
        <div class="orchard diagram">
          <div class="viewport" ref="panel" tabindex="0" aria-label="Verschiebbarer Stammbaum"
            @pointerdown="startPan" @pointermove="pan" @dragstart.prevent @click.capture="ignoreDrag" @pointercancel="stopPan">
            <div class="canvas-space" :style="{ width: layout.width * scale + 'px', height: layout.height * scale + 'px' }">
              <div class="map" :style="{ width: layout.width + 'px', height: layout.height + 'px', transform: 'scale(' + scale + ')' }">
                <svg aria-hidden="true" class="edges" :width="layout.width" :height="layout.height">
                  <path v-for="(line, i) in layout.lines" :key="i" :d="line" />
                  <circle v-for="(dot, i) in layout.dots" :key="'d' + i" :cx="dot.x" :cy="dot.y" r="4.1" />
                </svg>
                <RouterLink v-for="node in layout.nodes" :key="node.person.id" class="node"
                  :class="{ picked: selected === node.person.id }" :to="'/person/' + node.person.id"
                  :title="node.person.name" :style="{ left: node.x - node.width / 2 + 'px', top: node.y + 'px',
                    width: node.width + 'px', height: node.height + 'px' }">
                  <Avatar :person="node.person" />
                  <strong>{{ node.person.name }}</strong>
                  <small>geb. {{ year(node.person) }}</small>
                </RouterLink>
              </div>
            </div>
          </div>
          <div class="zoom">
            <button class="icon" aria-label="Verkleinern" :disabled="scale <= 0.28" @click="zoom(-0.15)"><Minus /></button>
            <button title="Auf 100 Prozent setzen" @click="zoom(1 - scale)">{{ Math.round(scale * 100) }} %</button>
            <button class="icon" aria-label="Vergrößern" :disabled="scale >= 1.7" @click="zoom(0.15)"><Plus /></button>
            <button class="icon" aria-label="Gesamten Baum einpassen" title="Gesamten Baum einpassen" @click="fit()"><Maximize /></button>
          </div>
        </div>
        <p class="hint">Wähle eine Person für ihr Profil. Ziehe den Stammbaum, um ihn zu verschieben.</p>
      </template>
      <div v-else class="directory">
        <RouterLink v-for="p in matches" :key="p.id" :to="'/person/' + p.id" class="mini-person">
          <Avatar :person="p" /><span>{{ p.name }}<small>geb. {{ year(p) }}</small></span>
        </RouterLink>
        <p v-if="!matches.length">Kein Name gefunden.</p>
      </div>
    </LoadState>
  </main>
</template>
