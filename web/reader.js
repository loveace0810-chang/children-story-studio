'use strict'
const main = document.querySelector('main')
const portrait = matchMedia('(orientation: portrait)')
let cleanup = () => {}

function node(parent, tag, text = '') {
  const el = document.createElement(tag)
  el.textContent = text
  parent.append(el)
  return el
}
function button(parent, label, action) {
  const el = node(parent, 'button', label)
  el.onclick = action
  return el
}
function picture(parent, path, alt) {
  const img = node(parent, 'img')
  img.alt = alt
  img.draggable = false
  img.src = path + '.webp'
  return img
}
function reset(mode) {
  cleanup()
  cleanup = () => {}
  main.replaceChildren()
  main.className = mode
}
function shelf() {
  reset('shelf')
  document.title = catalog.title
  node(main, 'h1', catalog.title)
  const grid = node(main, 'section')
  catalog.books.forEach((book, i) => {
    const card = node(grid, 'article')
    const cover = button(card, '', () => read(i))
    picture(cover, i + '/cover', book.title).loading = 'lazy'
    node(card, 'h2', book.title)
    node(card, 'small', book.author)
    const actions = node(card, 'div')
    button(actions, '看故事', () => read(i))
    if (book.starts) button(actions, '聆聽', () => read(i, true))
    if (book.find.length) button(actions, '玩遊戲', () => play(i))
  })
}
function frame(mode, title) {
  reset(mode)
  const nav = node(main, 'nav')
  button(nav, '‹ 書架', shelf)
  node(nav, 'strong', title)
  const area = node(main, 'section')
  const tools = node(main, 'footer')
  return { nav, area, tools }
}
function read(i, autoplay = false) {
  const book = catalog.books[i]
  const { nav, area, tools } = frame('reader', book.title)
  const audio = new Audio()
  let page = 0, single = portrait.matches, start, key, listen
  const pair = n => !single && n >= 2 && n < book.last - 1
  const left = () => pair(page) ? page - page % 2 : page
  const layout = button(nav, '', () => { single = !single; render() })
  const zoom = button(nav, '放大', () => {
    const on = main.classList.toggle('zoom')
    zoom.textContent = on ? '還原' : '放大'
    area.scrollTo(0, 0)
  })
  const prev = button(tools, '上一頁', () => turn(-1))
  const label = node(tools, 'output')
  const next = button(tools, '下一頁', () => turn(1))
  if (book.starts) {
    listen = button(tools, '聆聽', async () => {
      if (!audio.paused) return audio.pause()
      if (audio.ended) { page = 0; render() }
      if (!audio.hasAttribute('src')) audio.src = i + '/story.mp3'
      audio.currentTime = book.starts[page]
      try { await audio.play() } catch { listen.textContent = '再試一次' }
    })
    audio.onplay = () => { listen.textContent = '暫停' }
    audio.onpause = () => { listen.textContent = '聆聽' }
    audio.ontimeupdate = () => {
      if (audio.paused || audio.seeking) return
      const n = book.starts.findLastIndex(t => t <= audio.currentTime)
      if (n >= 0 && n !== page) { page = n; render() }
    }
  }
  function render() {
    const n = left(), count = pair(n) ? 2 : 1
    layout.textContent = single ? '雙頁' : '單頁'
    prev.disabled = n === 0
    next.disabled = n === book.last
    label.textContent = n === 0 ? '封面' : n === book.last ? '封底' : count === 2 ? n + '–' + (n + 1) : n
    if (key === n + ':' + count) return
    key = n + ':' + count
    area.replaceChildren()
    const paper = node(area, 'div')
    paper.style.setProperty('--ratio', count / book.ratio)
    for (let j = n; j < n + count; j++) picture(paper, i + '/' + j, book.title + ' ' + j)
    area.scrollTo(0, 0)
    if (n + count <= book.last) {
      const ahead = new Image()
      ahead.fetchPriority = 'low'
      ahead.src = i + '/' + (n + count) + '.webp'
      ahead.decode().catch(() => {})
    }
  }
  function turn(direction) {
    const n = left()
    const target = n + (direction > 0 && pair(n) ? 2 : direction)
    if (target < 0 || target > book.last) return
    page = pair(target) ? target - target % 2 : target
    if (audio.hasAttribute('src')) audio.currentTime = book.starts[page]
    render()
  }
  area.onpointerdown = e => {
    if (!e.isPrimary) { start = null; return }
    start = [e.clientX, e.clientY]
    area.setPointerCapture(e.pointerId)
  }
  area.onpointercancel = () => { start = null }
  area.onpointerup = e => {
    if (!start || !e.isPrimary) return
    const dx = e.clientX - start[0], dy = e.clientY - start[1]
    start = null
    if (Math.abs(dy) > 12 || main.classList.contains('zoom')) return
    turn(Math.abs(dx) > 28 ? -Math.sign(dx) : e.clientX < area.getBoundingClientRect().left + area.clientWidth / 2 ? -1 : 1)
  }
  portrait.onchange = () => { single = portrait.matches; render() }
  cleanup = () => { audio.pause(); portrait.onchange = null }
  render()
  if (autoplay) listen.click()
}

// A story-specific search game. The demo and active rounds share the same page coordinates.
function play(i, initiallyMuted = false) {
  const book = catalog.books[i]
  const { nav, area, tools } = frame('game', '找一找')
  const hint = node(tools, 'strong')
  hint.setAttribute('aria-live', 'polite')
  const progress = node(tools, 'output')
  const speech = new Audio()
  let muted = initiallyMuted, timer
  function speak() {
    speech.pause()
    const clip = book.find[index]?.voice
    if (!muted && clip) {
      speech.src = i + '/' + clip
      speech.play().catch(() => {})
    }
  }
  if (book.find.some(t => t.voice)) {
    const sound = button(nav, muted ? '靜音' : '聲音', () => {
      muted = !muted
      sound.textContent = muted ? '靜音' : '聲音'
      speak()
    })
  }
  cleanup = () => { clearTimeout(timer); speech.pause() }
  let index = 0
  const action = button(tools, '開始遊戲', () => {
    if (index === book.find.length) return play(i, muted)
    show(false)
  })
  function show(demo) {
    const target = book.find[index]
    cleanup()
    const paper = area.firstElementChild || node(area, 'div')
    paper.querySelector('button')?.remove()
    paper.style.setProperty('--ratio', 1 / book.ratio)
    if (paper.dataset.page !== String(target.page)) {
      paper.replaceChildren()
      picture(paper, i + '/' + target.page, book.title)
      paper.dataset.page = target.page
    }
    speak()
    const hit = button(paper, '', event => {
      event.stopPropagation()
      if (demo) return
      index++
      if (index < book.find.length) return show(false)
      cleanup()
      paper.onclick = null
      hit.remove()
      hint.textContent = '全部找到了！'
      progress.textContent = index + ' / ' + index
      action.hidden = false
      action.textContent = '再玩一次'
    })
    hit.setAttribute('aria-label', target.name)
    hit.style.left = target.x + '%'
    hit.style.top = target.y + '%'
    hit.className = demo ? 'cue' : ''
    hint.textContent = (demo ? '示範　點一下' : '找一找　') + target.name
    progress.textContent = index + ' / ' + book.find.length
    action.hidden = !demo
    let misses = 0
    if (!demo) timer = setTimeout(() => hit.classList.add('cue'), 8000)
    paper.onclick = e => {
      if (e.target === hit || demo) return
      if (++misses >= 2) hit.classList.add('cue')
      else speak()
    }
  }
  show(true)
}
shelf()
