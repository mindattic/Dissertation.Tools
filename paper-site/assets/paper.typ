// The typeset edition. paper_site.py writes `record` above this and the manuscript below it.
#let front = state("front", true)
#let ink = luma(20)
#let quiet = luma(90)

#let to-text(it) = {
  if type(it) == str { it }
  else if it.has("text") { if type(it.text) == str { it.text } else { to-text(it.text) } }
  else if it.has("children") { it.children.map(to-text).join() }
  else if it.has("body") { to-text(it.body) }
  else if it == [ ] { " " }
  else { "" }
}
// "Chapter 3: The Method" -> ("Chapter 3", "The Method")
#let split-title(body) = {
  let t = to-text(body)
  let m = if t == none { none } else { t.match(regex("^((?:Chapter|Appendix) \w+): (.+)$")) }
  if m == none { (none, body) } else { (m.captures.at(0), m.captures.at(1)) }
}

#set page(
  paper: "us-letter",
  margin: (x: 1.25in, top: 1.25in, bottom: 1.1in),
  header: context {
    let here-page = here().page()
    if here-page <= 2 { return }
    let opening = query(heading.where(level: 1)).filter(h => h.location().page() == here-page)
    if opening.len() > 0 { return }
    let before = query(selector(heading.where(level: 1)).before(here()))
    let title = if before.len() > 0 { split-title(before.last().body) } else { (none, none) }
    set text(size: 9pt, fill: quiet)
    block(width: 100%, stroke: (bottom: 0.4pt + quiet), inset: (bottom: 4pt), {
      emph(record.title.split(":").at(0))
      h(1fr)
      if title.at(0) != none [#title.at(0). ]
      title.at(1)
    })
  },
  footer: context {
    if here().page() <= 2 { return }
    align(center, text(size: 9.5pt, counter(page).display(if front.get() { "i" } else { "1" })))
  },
)
#set text(font: ("New Computer Modern", "New Computer Modern Math"), size: 11pt, weight: 450, fill: ink, lang: "en", hyphenate: true)
#set smartquote(enabled: false)      // the quotes are already typographic; Typst would make "4’s" a prime
#set par(justify: true, leading: 0.68em, spacing: 1.15em, linebreaks: "optimized")
#show math.equation: set text(font: "New Computer Modern Math", weight: 450)
#show raw: set text(font: "New Computer Modern Mono", size: 10pt)
#show link: it => if type(it.dest) == str { text(fill: rgb("#1c3f6e"), it) } else { it }
#set list(indent: 0.6em, body-indent: 0.6em)
#set enum(indent: 0.6em, body-indent: 0.6em)
#set quote(block: true)
#show quote.where(block: true): it => pad(left: 1.6em, right: 1em, it.body)

#show heading: set text(weight: "bold", hyphenate: false)
#show heading: set par(justify: false)
#show heading.where(level: 1): it => {
  pagebreak(weak: true)
  let (label, title) = split-title(it.body)
  v(if label == none { 0.35in } else { 0.9in })
  block(below: if label == none { 0.35in } else { 0.5in }, {
    if label != none { block(below: 14pt, text(size: 13pt, weight: 450, label)) }
    text(size: 21pt, title)
  })
}
#show heading.where(level: 2): it => block(above: 1.9em, below: 0.95em, text(size: 13.5pt, it.body))
#show heading.where(level: 3): it => block(above: 1.6em, below: 0.85em, text(size: 11.5pt, it.body))
#show heading.where(level: 4): it => block(above: 1.4em, below: 0.8em, text(size: 11pt, style: "italic", it.body))

// Tables in the booktabs manner: a rule above, one under the head, one below; none between.
#set table(stroke: none, inset: (x: 5pt, y: 4pt))
#show table: it => {
  set text(size: 9pt, hyphenate: true)
  set par(justify: false, leading: 0.55em)
  block(stroke: (top: 0.9pt, bottom: 0.9pt), inset: 0pt, it)
}
#show table.cell.where(y: 0): strong
#set table.hline(stroke: 0.5pt)
#set figure(numbering: none, supplement: none, gap: 0.8em)
#show figure.where(kind: table): set figure.caption(position: top)
#show figure.where(kind: table): set block(breakable: true, above: 1.5em, below: 1.7em)
// paper_site.py wraps a table of up to half a page in this; a longer one breaks and repeats its head.
#let keep(body) = block(breakable: false, width: 100%, above: 1.5em, below: 1.7em, body)
#show figure.caption: it => block(width: 100%, align(left, {
  set text(size: 9.5pt)
  set par(justify: false)
  it.body
}))

#let divider() = align(center, block(above: 1.4em, below: 1.4em, line(length: 25%, stroke: 0.4pt)))
#let figure-block(body) = {
  set par(justify: false)
  set text(size: 9.5pt)
  show image: it => align(center, it)
  block(breakable: false, above: 1.6em, below: 1.8em, width: 100%, body)
}
#let reference(body) = {
  set par(hanging-indent: 1.8em, justify: false, leading: 0.6em)
  set text(size: 10pt)
  block(above: 0.8em, below: 0.8em, body)
}

#let page-of(it) = {
  let at = it.location()
  numbering(if front.at(at) { "i" } else { "1" }, counter(page).at(at).first())
}
#let contents() = {
  heading(level: 1, outlined: false, bookmarked: true)[Contents]
  set par(justify: false, leading: 0.55em)
  show outline.entry.where(level: 1): it => {
    let (label, title) = split-title(it.element.body)
    block(above: 1em, below: 0.5em, breakable: false, link(it.element.location(), strong({
      if label != none { label + h(0.8em) }
      title
      h(1fr)
      page-of(it.element)
    })))
  }
  show outline.entry.where(level: 2): it => block(above: 0.45em, below: 0.45em, link(it.element.location(), pad(left: 1.5em, {
    it.element.body
    box(width: 1fr, inset: (x: 4pt), repeat(gap: 4pt, text(fill: quiet)[.]))
    page-of(it.element)
  })))
  set text(size: 10pt)
  outline(title: none, depth: 2)
}
#let main-matter() = {
  pagebreak(weak: true)
  front.update(false)
  counter(page).update(1)
}

// ---------------------------------------------------------------------------------------------- title page
#align(center, {
  v(1.5in)
  set par(justify: false)
  block(width: 90%, text(size: 25pt, weight: "bold", hyphenate: false, record.title))
  if record.subtitle != "" {
    v(6pt)
    block(width: 85%, text(size: 14.5pt, style: "italic", hyphenate: false, record.subtitle))
  }
  v(0.7in)
  text(size: 14pt, record.author)
  v(0.5in)
  text(size: 11.5pt)[#record.version \ #record.date]
  v(1fr)
  line(length: 30%, stroke: 0.4pt)
  v(4pt)
  text(size: 10.5pt)[#record.status. #record.review.]
  if record.doi != "" {
    v(2pt)
    text(size: 10.5pt, link("https://doi.org/" + record.doi))
  }
})
#pagebreak()
#v(1fr)
#block({
  set par(justify: false)
  set text(size: 10pt)
  [© #record.year #record.author. #record.rights

  #record.status, #lower(record.version), #record.date. #record.review.

  *Cite as.* #record.cite#link(record.link)]
})
#pagebreak()
