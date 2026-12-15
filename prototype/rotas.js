const cells = nav.rows.join('')
const passable = {
  100: Uint8Array.from(cells, value => value & 1),
  200: Uint8Array.from(cells, value => value & 2)
}

function routeTracks(tracks, players) {
  const width = nav.width
  const steps = [-width, width, -1, 1, -width-1, -width+1, width-1, width+1]
  let open

  function nearest(point) {
    const x = (point.x - nav.x) / nav.size - .5
    const y = (point.y - nav.y) / nav.size - .5
    const cell = Math.round(y) * width + Math.round(x)
    if (open[cell]) return cell
    let best, shortest = Infinity
    for (let i = 0; i < open.length; i++) {
      if (!open[i]) continue
      const distance = (i % width - x)**2 + (Math.floor(i / width) - y)**2
      if (distance < shortest) {
        shortest = distance
        best = i
      }
    }
    return best
  }

  // Visit every cell crossed by a shortcut, including both sides of a corner.
  function clear(a, b) {
    let x = Math.round(a.x), y = Math.round(a.y)
    const endX = Math.round(b.x), endY = Math.round(b.y)
    const dx = b.x-a.x, dy = b.y-a.y
    const sx = Math.sign(dx), sy = Math.sign(dy)
    while (x !== endX || y !== endY) {
      const tx = x === endX ? Infinity : (x + sx*.5 - a.x)/dx
      const ty = y === endY ? Infinity : (y + sy*.5 - a.y)/dy
      if (Math.abs(tx-ty) < 1e-9 && (!open[y*width+x+sx] || !open[(y+sy)*width+x])) return false
      if (tx <= ty) x += sx
      if (ty <= tx) y += sy
      if (!open[y*width+x]) return false
    }
    return true
  }

  const coords = i => ({x:i % width, y:Math.floor(i/width)})
  const distance = (a,b) => Math.hypot(a.x-b.x, a.y-b.y)
  function route(start, goal) {
    const first = coords(start), last = coords(goal)
    if (clear(first, last)) return [first, last]
    const cost = new Float64Array(open.length).fill(Infinity)
    const parent = new Int32Array(open.length)
    const queue = [{cell:start, score:0}]
    cost[start] = 0
    while (queue.length) {
      const {cell} = queue.pop()
      if (cell === goal) break
      for (const step of steps) {
        const next = cell + step
        if (!open[next]) continue
        const diagonal = Math.abs(step) > 1 && Math.abs(step) !== width
        if (diagonal && (!open[cell + Math.sign(step)*width] || !open[next - Math.sign(step)*width])) continue
        const candidate = cost[cell] + (diagonal ? Math.SQRT2 : 1)
        if (candidate >= cost[next]) continue
        cost[next] = candidate
        parent[next] = cell
        const score = candidate + distance(coords(next), last)
        let index = queue.length
        while (index && queue[index-1].score < score) index--
        queue.splice(index, 0, {cell:next, score})
      }
    }
    if (!Number.isFinite(cost[goal])) throw Error('Corredor desconectado no minimapa')
    const cells = [last]
    for (let cell = goal; cell !== start; cell = parent[cell]) cells.push(coords(parent[cell]))
    const corners = [first]
    for (let i = cells.length-1; i > 0;) {
      let next = 0
      while (next < i-1 && !clear(cells[i],cells[next])) next++
      corners.push(cells[next])
      i = next
    }
    // Trim corners only when the new segment stays in the corridor.
    const path = [first]
    for (let i = 1; i < corners.length-1; i++) {
      const bend = corners[i]
      const toward = (point, radius) => {
        const f = Math.min(.42, radius / distance(bend,point))
        return {x:bend.x+(point.x-bend.x)*f, y:bend.y+(point.y-bend.y)*f}
      }
      for (const radius of [5, 2, 1, 0]) {
        if (!radius) {
          path.push(bend)
          break
        }
        const a = toward(corners[i-1],radius), b = toward(corners[i+1],radius)
        const curve = [a]
        for (let j = 1; j < 8; j++) {
          const u = j/8, v = 1-u
          curve.push({x:v*v*a.x+2*u*v*bend.x+u*u*b.x, y:v*v*a.y+2*u*v*bend.y+u*u*b.y})
        }
        curve.push(b)
        if (curve.every((p,k)=>open[Math.round(p.y)*width+Math.round(p.x)] && (!k || clear(curve[k-1],p)))) {
          path.push(...curve)
          break
        }
      }
    }
    path.push(last)
    return path
  }

  return tracks.map((track, index) => {
    open = passable[players[index].team]
    const stops = track.map(p => ({...p,cell:nearest(p)}))
    const result = []
    for (let i = 0; i < stops.length; i++) {
      const stop = stops[i]
      const prior = result.at(-1)
      const point = coords(stop.cell)
      if (prior && !prior.death) {
        const path = route(prior.cell, stop.cell)
        path[0].along = 0
        let length = 0
        for (let j = 1; j < path.length; j++) {
          length += distance(path[j-1],path[j])
          path[j].along = length
        }
        // Discard inferred fight positions if either adjacent leg is too fast.
        if (length * nav.size > (stop.t-prior.t) * 520 && (stop.estimated || prior.estimated)) {
          if (stop.estimated) continue
          result.pop()
          while (result.at(-1)?.waypoint) result.pop()
          i--
          continue
        }
        const duration = stop.t-prior.t
        // A late respawn estimate may leave too little time to walk from base.
        if (result.at(-2)?.death && length * nav.size > duration * 520) {
          const skip = length - duration * 520 / nav.size
          const next = path.findIndex(p=>p.along>=skip)
          const a = path[next-1], b = path[next]
          const fraction = (skip-a.along)/(b.along-a.along)
          prior.x = a.x+(b.x-a.x)*fraction
          prior.y = a.y+(b.y-a.y)*fraction
          path.splice(0,next,{x:prior.x,y:prior.y,along:skip})
          for (const point of path) point.along -= skip
          length -= skip
        }
        const ramp = Math.min(.12, 1.2/duration, Math.max(0,(1-length*nav.size/(duration*620))/2))
        for (let j = 1; j < path.length; j++) {
          const a = path[j-1], b = path[j]
          const steps = Math.ceil(distance(a,b)/3)
          for (let k = 1; k <= steps; k++) {
            if (j===path.length-1 && k===steps) break
            const fraction = k/steps
            const along = (a.along + (b.along-a.along)*fraction)/length
            const progress = along + ramp*Math.sin(2*Math.PI*along)/Math.PI
            result.push({x:a.x+(b.x-a.x)*fraction, y:a.y+(b.y-a.y)*fraction,
              t:prior.t+duration*progress, waypoint:true})
          }
        }
      }
      result.push({...stop,...point})
    }
    return result.map(p=>({...p,x:nav.x+(p.x+.5)*nav.size,y:nav.y+(p.y+.5)*nav.size}))
  })
}
