// Alle Maße sind in Pixeln vor der Vergrößerung. Die Linien liegen unter den Karten.
const minCardWidth = 182
const maxCardWidth = 300
const baseCardHeight = 142
const horizontalPadding = 16
const nameLineHeight = 19
const gap = 18
const groupGap = 32
const rowGap = 68

function createNameMeasurer() {
  const context = typeof document === 'undefined' ? null : document.createElement('canvas').getContext('2d')
  if (!context) return text => text.length * 8.5
  context.font = '700 16.4px Fraunces, Georgia, serif'
  return text => context.measureText(text).width
}

function countNameLines(name, maxWidth, measure) {
  const words = name.trim().split(/\s+/).filter(Boolean)
  let lines = 0
  let line = ''

  for (const word of words) {
    if (measure(word) > maxWidth) {
      if (line) {
        lines++
        line = ''
      }
      let part = ''
      for (const character of word) {
        if (part && measure(part + character) > maxWidth) {
          lines++
          part = character
        } else {
          part += character
        }
      }
      line = part
      continue
    }

    const candidate = line ? `${line} ${word}` : word
    if (!line || measure(candidate) <= maxWidth) {
      line = candidate
    } else {
      lines++
      line = word
    }
  }
  return lines + (line ? 1 : 0) || 1
}

function measureCard(person, measureName) {
  const name = String(person.name ?? '')
  const width = Math.min(maxCardWidth, Math.max(minCardWidth, measureName(name) + horizontalPadding))
  const lines = countNameLines(name, width - horizontalPadding, measureName)
  return {
    width,
    height: baseCardHeight + Math.max(0, lines - 1) * nameLineHeight,
  }
}

export function arrange(people) {
  const byId = new Map(people.map(person => [person.id, person]))
  const measureName = createNameMeasurer()
  const dimensions = new Map(people.map(person => [person.id, measureCard(person, measureName)]))
  const open = new Map(people.map(p => [p.id, p.parents.length]))
  const layer = new Map(people.map(p => [p.id, 0]))
  const ordered = people.filter(p => !p.parents.length)
  // Von den Wurzeln nach unten. Erst einordnen, sobald alle Eltern bekannt sind.
  for (const person of ordered) {
    for (const id of person.children) {
      layer.set(id, Math.max(layer.get(id), layer.get(person.id) + 1))
      open.set(id, open.get(id) - 1)
      if (!open.get(id)) ordered.push(byId.get(id))
    }
  }
  // Ein Elternteil ohne eigene Vorfahren steht direkt über den eigenen Kindern.
  for (const p of [...ordered].reverse()) {
    if (p.children.length) layer.set(p.id, Math.min(...p.children.map(id => layer.get(id))) - 1)
  }
  const levels = people.length ? Math.max(...layer.values()) + 1 : 0
  const rows = Array.from({ length: levels }, () => [])
  for (const p of people) rows[layer.get(p.id)].push(p)
  const rowHeights = rows.map(row => Math.max(0, ...row.map(p => dimensions.get(p.id).height)))
  const rowTops = []
  let nextY = 22
  for (const height of rowHeights) {
    rowTops.push(nextY)
    nextY += height + rowGap
  }

  const rowGroups = rows.map((row, level) => {
    const seen = new Set()
    const groups = []
    // Menschen mit gemeinsamen Kindern werden als Gruppe nebeneinander platziert.
    for (const person of row) {
      if (seen.has(person.id)) continue
      const group = [person]
      seen.add(person.id)
      for (const p of group) {
        for (const child of p.children) {
          for (const id of byId.get(child).parents) {
            if (layer.get(id) === level && !seen.has(id)) {
              group.push(byId.get(id))
              seen.add(id)
            }
          }
        }
      }
      groups.push(group)
    }
    return groups
  })
  const rowWidths = rows.map((row, level) => row.reduce((sum, p) => sum + dimensions.get(p.id).width, 0)
    + Math.max(0, row.length - 1) * gap + Math.max(0, rowGroups[level].length - 1) * groupGap)
  const span = Math.max(0, ...rowWidths)
  const spots = new Map()
  rows.forEach((row, level) => {
    const groups = rowGroups[level].map(group => {
      const above = group.flatMap(p => p.parents.map(id => spots.get(id).x))
      const center = above.length ? above.reduce((a, b) => a + b, 0) / above.length : Infinity
      return { group, center }
    })
    groups.sort((a, b) => a.center - b.center)
    const width = rowWidths[level]
    let x = 44 + (span - width) / 2
    for (const { group } of groups) {
      for (const p of group) {
        const size = dimensions.get(p.id)
        spots.set(p.id, { person: p, x: x + size.width / 2, y: rowTops[level],
          width: size.width, height: size.height, level })
        x += size.width + gap
      }
      x += groupGap
    }
  })
  const width = span + 88
  const families = new Map()
  for (const person of people) {
    if (!person.parents.length) continue
    const parents = [...person.parents].sort((a, b) => a - b)
    const key = parents.join('/') + ':' + layer.get(person.id)
    if (!families.has(key)) families.set(key, { parents, children: [] })
    families.get(key).children.push(spots.get(person.id))
  }

  const lines = []
  const dots = []
  const average = list => list.reduce((sum, p) => sum + p.x, 0) / list.length
  for (const { parents, children } of families.values()) {
    const top = children[0].y
    const near = parents.map(id => spots.get(id)).filter(p => p.level === children[0].level - 1)
    const mid = near.length ? average(near) : average(children)
    const join = top - rowGap + 19
    const branch = top - 23
    for (const id of parents) {
      const p = spots.get(id)
      const y = p.y + p.height
      if (near.includes(p)) {
        lines.push('M' + p.x + ',' + y + ' V' + join + ' H' + mid)
      } else {
        // Eine Verbindung über mehrere Reihen am Rand herumführen.
        const edge = p.x < width / 2 ? 19 : width - 19
        lines.push('M' + p.x + ',' + y + ' v12 H' + edge + ' V' + join + ' H' + mid)
      }
    }
    if (parents.length > 1) dots.push({ x: mid, y: join })
    lines.push('M' + mid + ',' + join + ' V' + branch)
    for (const c of children) {
      lines.push('M' + mid + ',' + branch + ' H' + c.x + ' V' + top)
    }
  }
  const height = 44 + rowHeights.reduce((sum, rowHeight) => sum + rowHeight, 0)
    + Math.max(0, levels - 1) * rowGap
  return { width, height,
    nodes: [...spots.values()], lines, dots, levels }
}
