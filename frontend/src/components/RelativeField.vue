<script setup>
import { computed, ref } from 'vue'
import { X } from '@lucide/vue'
import { year } from '../api'
const props = defineProps({ title: String, people: Array, exclude: Array, id: String })
const ids = defineModel({ type: Array, required: true })
const chosen = computed(() => props.people.filter(p => ids.value.includes(p.id)))
const options = computed(() => props.people.filter(p => !ids.value.includes(p.id) && !props.exclude.includes(p.id)))
const selected = ref('')
function add() {
  if (selected.value) ids.value = [...ids.value, Number(selected.value)]
  selected.value = ''
}
</script>

<template>
  <div class="relative">
    <label :for="id">{{ title }}</label>
    <div v-if="chosen.length" class="chips">
      <button v-for="person in chosen" :key="person.id" type="button" :title="'Verbindung zu ' + person.name + ' entfernen'"
        :aria-label="'Verbindung zu ' + person.name + ' entfernen'" @click="ids = ids.filter(value => value !== person.id)">
        {{ person.name }} · {{ year(person) }} <X />
      </button>
    </div>
    <select :id="id" v-model="selected" :disabled="!options.length" @change="add">
      <option value="">{{ options.length ? 'Person auswählen' : 'Keine weitere Person' }}</option>
      <option v-for="p in options" :key="p.id" :value="p.id">{{ p.name }} ({{ year(p) }})</option>
    </select>
  </div>
</template>
