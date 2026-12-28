(() => {
  const $ = selector => document.querySelector(selector)
  const root = document.documentElement
  const id = document.body.dataset.note
  const entries = [...document.querySelectorAll(".entry")]
  const read = key => {
    try { return JSON.parse(localStorage.getItem("book:" + key)) || [] }
    catch { return [] }
  }
  let timeout
  function notify(message) {
    clearTimeout(timeout)
    $(".toast .alert").textContent = message
    $(".toast").hidden = false
    timeout = setTimeout(() => $(".toast").hidden = true, 1800)
  }
  function persist(key, value) {
    try { localStorage.setItem("book:" + key, value) }
    catch { notify("浏览器禁止存储，本次更改无法保存") }
  }
  $("#theme").onclick = () => {
    root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark"
    persist("theme", root.dataset.theme)
  }
  const chapters = [...document.querySelectorAll(".tree details")]
  const current = $(".entry[aria-current]")
  function revealCurrent() {
    const tree = $(".tree")
    if (!current || !tree.clientHeight) return
    const y = current.getBoundingClientRect().top - tree.getBoundingClientRect().top
    if (y < 0 || y > tree.clientHeight - current.offsetHeight) tree.scrollTop += y - tree.clientHeight / 3
  }
  function drawer(open) {
    document.body.classList.toggle("nav-open", open)
    $("#menu").setAttribute("aria-expanded", open)
    $("#shade").hidden = !open
    if (open) {
      $("#dismiss").focus()
      revealCurrent()
    } else $("#menu").focus()
  }
  $("#menu").onclick = () => drawer(true)
  $("#dismiss").onclick = $("#shade").onclick = () => drawer(false)
  matchMedia("(min-width:821px)").onchange = () => {
    if (!$("#shade").hidden) drawer(false)
  }
  revealCurrent()
  function foldLabel() {
    const action = chapters.some(c => c.open) ? "全部折叠" : "全部展开"
    $("#fold").title = action
    $("#fold").setAttribute("aria-label", action)
  }
  chapters.forEach(chapter => chapter.ontoggle = foldLabel)
  $("#fold").onclick = () => {
    const open = !chapters.some(c => c.open)
    chapters.forEach(c => c.open = open)
  }

  const saved = new Set(read("saved"))
  const done = new Set(read("done"))
  function toggle(set, key) {
    if (!set.delete(id)) set.add(id)
    persist(key, JSON.stringify([...set]))
    update()
  }
  function update() {
    $("#save").setAttribute("aria-pressed", saved.has(id))
    $("#save").title = saved.has(id) ? "取消收藏" : "收藏知识点"
    $("#master").setAttribute("aria-pressed", done.has(id))
    $("#master span").textContent = done.has(id) ? "已掌握" : "标记为已掌握"
    entries.forEach(a => a.classList.toggle("done", done.has(a.dataset.id)))
    $("#count").textContent = $("#progress").value = entries.filter(a => done.has(a.dataset.id)).length
  }
  if (id) {
    update()
    $("#save").onclick = () => {
      toggle(saved, "saved")
      notify(saved.has(id) ? "已加入我的收藏" : "已取消收藏")
    }
    $("#master").onclick = () => toggle(done, "done")
    $("#copy").onclick = async () => {
      const url = new URL($("#copy").dataset.url, location.origin).href
      try { await navigator.clipboard.writeText(url); notify("链接已复制") }
      catch { window.prompt("复制知识点链接", url) }
    }
    const compact = matchMedia("(max-width:1080px)")
    const readingButton = $("#reading-mode")
    function syncLayout() {
      const reading = root.classList.contains("reading-mode")
      readingButton.setAttribute("aria-pressed", reading)
      readingButton.title = reading ? "退出沉浸阅读 (Esc)" : "沉浸阅读"
      readingButton.querySelector("span").textContent = reading ? "退出沉浸" : "沉浸阅读"
      $(compact.matches || reading ? "#mobile-action" : ".outline-panel").append($("#review"))
    }
    compact.onchange = syncLayout
    readingButton.onclick = () => {
      // Keep the current paragraph in view when the text reflows.
      const top = $(".topbar").offsetHeight
      const anchor = scrollY > 0 && [...$(".markdown").children].find(
        block => block.getBoundingClientRect().bottom > top
      )
      const before = anchor && anchor.getBoundingClientRect().top
      const reading = root.classList.toggle("reading-mode")
      syncLayout()
      if (anchor) window.scrollBy(0, anchor.getBoundingClientRect().top - before)
      if (!reading) revealCurrent()
      highlight()
      persist("reading", reading ? "1" : "0")
    }
    syncLayout()
    const links = [...document.querySelectorAll(".outline-panel nav a")]
    const sections = links.map(a => document.getElementById(decodeURIComponent(a.hash.slice(1))))
    function highlight() {
      const offset = $(".topbar").offsetHeight + 35
      let index = 0
      sections.forEach((section, i) => {
        if (section && section.getBoundingClientRect().top <= offset) index = i
      })
      if (scrollY && innerHeight + scrollY >= root.scrollHeight - 2) index = links.length - 1
      links.forEach((link, i) => link.classList.toggle("active", i === index))
    }
    window.addEventListener("scroll", highlight, {passive: true})
    window.addEventListener("load", highlight)
    highlight()
  }

  const modal = $("#finder")
  const input = $("#query")
  const box = $("#results")
  function display(items, message) {
    box.replaceChildren()
    if (!items.length) box.textContent = message
    for (const {url, title, category} of items) {
      const link = document.createElement("a")
      link.href = url
      const label = document.createElement("small")
      label.textContent = category
      link.append(title, label)
      box.append(link)
    }
  }
  function localItems(list) {
    return list.map(a => ({
      title: a.querySelector("span").textContent,
      url: a.href,
      category: a.closest("details").querySelector("summary span").textContent
    }))
  }
  let timer, controller
  function cancelSearch() {
    clearTimeout(timer)
    controller?.abort()
  }
  function show(favorites) {
    cancelSearch()
    input.hidden = favorites
    input.value = ""
    $("#dialog-title").textContent = favorites ? "我的收藏" : "搜索知识点"
    const items = favorites ? entries.filter(a => saved.has(a.dataset.id)) : entries
    display(localItems(items), favorites ? "还没有收藏，点击文章右上角的书签即可收藏。" : "暂无已发布的知识点")
    modal.showModal()
    if (!favorites) input.focus()
  }
  $("#search").onclick = () => show(false)
  $("#favorites").onclick = () => show(true)
  modal.onclose = cancelSearch
  input.oninput = () => {
    cancelSearch()
    const term = input.value.trim()
    if (!term) return display(localItems(entries), "暂无已发布的知识点")
    box.textContent = "搜索中…"
    timer = setTimeout(async () => {
      controller = new AbortController()
      try {
        const response = await fetch(document.body.dataset.search + "?q=" + encodeURIComponent(term), {signal: controller.signal})
        if (!response.ok) throw new Error()
        display((await response.json()).results, "没有匹配的知识点")
      } catch (error) {
        if (error.name !== "AbortError") box.textContent = "搜索失败，请重试。"
      }
    }, 180)
  }
  document.addEventListener("keydown", event => {
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
      event.preventDefault()
      show(false)
    }
    if (event.key === "Escape" && !modal.open && !event.repeat) {
      if (!$("#shade").hidden) drawer(false)
      else if (root.classList.contains("reading-mode")) $("#reading-mode").click()
    }
    if (event.key === "Enter" && event.target === input && !event.isComposing) box.querySelector("a")?.click()
  })
})()
