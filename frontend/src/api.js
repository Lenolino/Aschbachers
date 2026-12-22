import { computed, onMounted, onUnmounted, ref } from 'vue'

export const session = ref(null)
const clock = ref(Date.now())
export const admin = computed(() => (session.value?.adminUntil || 0) * 1000 > clock.value)
export const notice = ref('')
let dismiss

setInterval(() => {
  clock.value = Date.now()
  if (session.value?.authenticated && session.value.expires * 1000 < clock.value) {
    session.value = { authenticated: false }
    notify('Die Sitzung ist abgelaufen. Bitte melde dich wieder an.')
  }
}, 1000)

export function notify(message) {
  notice.value = message
  clearTimeout(dismiss)
  dismiss = setTimeout(() => { notice.value = '' }, 4200)
}

function failure(status, payload) {
  if (status === 401) session.value = { authenticated: false }
  if (status === 403 && session.value?.authenticated) session.value.adminUntil = 0
  const detail = payload?.detail
  return new Error(typeof detail === 'string' && detail !== 'Not Found'
    ? detail : 'Das hat nicht geklappt. Bitte lade die Seite neu.')
}

const offline = 'Der Server ist nicht erreichbar. Prüfe die Verbindung und versuche es erneut.'

export async function api(path, method = 'GET', data) {
  const headers = { 'X-Aschbachers': '1' }
  let body
  if (data !== undefined) {
    headers['Content-Type'] = 'application/json'
    body = JSON.stringify(data)
  }
  let response
  try {
    response = await fetch('/api' + path, { method, headers, body, cache: 'no-store' })
  } catch {
    throw new Error(offline)
  }
  if (response.status === 204) return null
  const payload = await response.json().catch(() => null)
  if (!response.ok || !payload) throw failure(response.status, payload)
  return payload
}

// XMLHttpRequest liefert auch beim Senden einer großen Datei einen echten Fortschritt.
export function upload(path, method, form, progress) {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest()
    xhr.open(method, '/api' + path)
    xhr.responseType = 'json'
    xhr.setRequestHeader('X-Aschbachers', '1')
    xhr.upload.onprogress = event => {
      if (event.lengthComputable) progress(Math.round(event.loaded / event.total * 100))
    }
    xhr.onerror = xhr.onabort = () => reject(new Error(offline))
    xhr.onload = () => {
      if (xhr.status >= 200 && xhr.status < 300 && xhr.response) resolve(xhr.response)
      else reject(failure(xhr.status, xhr.response))
    }
    xhr.send(form)
  })
}

export function useLoad(loader) {
  const loading = ref(true)
  const error = ref('')
  async function reload() {
    loading.value = true
    error.value = ''
    try { await loader() }
    catch (err) { error.value = err.message }
    finally { loading.value = false }
  }
  onMounted(reload)
  return { loading, error, reload }
}

export function useObjectURL() {
  const preview = ref('')
  function change(file) {
    if (preview.value) URL.revokeObjectURL(preview.value)
    preview.value = file ? URL.createObjectURL(file) : ''
  }
  onUnmounted(() => change(null))
  return { preview, change }
}

export function fileError(file, allowVideo = false) {
  const limits = session.value.limits
  const suffix = file.name.substring(file.name.lastIndexOf('.') + 1).toLowerCase()
  const photo = limits.images.includes(suffix)
  if (!file.name.includes('.') || (!photo && !(allowVideo && limits.videos.includes(suffix)))) {
    return 'Dieses Dateiformat wird nicht unterstützt.'
  }
  const maximum = photo ? limits.photoMB : limits.videoMB
  if (!file.size) return 'Diese Datei ist leer.'
  if (file.size > maximum * 1024 * 1024) return 'Die Datei ist größer als ' + maximum + ' MB.'
  return ''
}

export function fullDate(date) {
  return new Date(date + 'T12:00:00').toLocaleDateString('de-AT', { dateStyle: 'long' })
}
export const year = person => person.birthdate.slice(0, 4)
export const localDay = () => {
  const now = new Date()
  return new Date(now.getTime() - now.getTimezoneOffset() * 60000).toISOString().slice(0, 10)
}
export const mediaURL = (id, small = false) => '/api/media/' + id + (small ? '?small=true' : '')
