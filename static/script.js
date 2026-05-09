const STAR_COLORS = {
  1: '#FF0000',
  2: '#F59E0B',
  3: '#FAE251',
  4: '#A6FF96',
  5: '#08CB00',
}
const STAR_LABELS = { 1: '★', 2: '★★', 3: '★★★', 4: '★★★★', 5: '★★★★★' }
const STAR_TEXTS = {
  1: 'Poor',
  2: 'Fair',
  3: 'Okay',
  4: 'Good',
  5: 'Excellent!',
}

let feedbacks = []
let sessionCount = 0
let selectedStar = 0

const textarea = document.getElementById('feedback-text')
const charNum = document.getElementById('char-num')

textarea.addEventListener('input', () => {
  charNum.textContent = textarea.value.length
})

function selectStar(n) {
  selectedStar = n
  document.querySelectorAll('#star-picker button').forEach((btn, i) => {
    btn.classList.toggle('active', i < n)
    btn.style.color = i < n ? STAR_COLORS[n] : ''
  })
  document.getElementById('star-label').textContent = STAR_TEXTS[n]
}

document.getElementById('submit-btn').addEventListener('click', async () => {
  if (!selectedStar) {
    document.getElementById('star-label').textContent =
      '← Please pick a rating first'
    document.getElementById('star-label').style.color = 'rgba(220,80,80,0.8)'
    setTimeout(() => {
      document.getElementById('star-label').style.color = ''
      document.getElementById('star-label').textContent =
        'Tap to rate your experience'
    }, 1800)
    return
  }

  const btn = document.getElementById('submit-btn')
  btn.disabled = true
  btn.textContent = 'Submitting…'

  const text = textarea.value.trim() || '(no comment)'
  const entry = { text, time: new Date(), stars: selectedStar, insight: null }
  feedbacks.unshift(entry)
  sessionCount++

  document.getElementById('form-area').style.display = 'none'
  document.getElementById('success-area').style.display = 'block'
  textarea.value = ''
  charNum.textContent = '0'
  selectedStar = 0
  document.querySelectorAll('#star-picker button').forEach((b) => {
    b.classList.remove('active')
    b.style.color = ''
  })
  document.getElementById('star-label').textContent =
    'Tap to rate your experience'

  setTimeout(() => {
    document.getElementById('form-area').style.display = 'block'
    document.getElementById('success-area').style.display = 'none'
    btn.disabled = false
    btn.textContent = 'Submit'
  }, 2400)

  updateDashboard()
  analyzeWithClaude(entry)
})

function showScreen(id) {
  document
    .querySelectorAll('.screen')
    .forEach((s) => s.classList.remove('active'))
  document.getElementById(id).classList.add('active')
}

function doLogin() {
  updateDashboard()
  showScreen('screen-dashboard')
}

function updateDashboard() {
  document.getElementById('stat-total').textContent = feedbacks.length
  document.getElementById('stat-new').textContent = sessionCount
  const rated = feedbacks.filter((f) => f.stars !== null)
  if (rated.length) {
    const avg = rated.reduce((a, b) => a + b.stars, 0) / rated.length
    document.getElementById('stat-avg').textContent = avg.toFixed(1) + ' ★'
  }
  renderFeedbacks()
}

function renderFeedbacks() {
  const list = document.getElementById('fb-list')
  if (!feedbacks.length) {
    list.innerHTML =
      '<div class="empty-state"><div class="e-icon">☕</div><p>No feedback yet. Submit some from the customer form!</p></div>'
    return
  }
  list.innerHTML = feedbacks
    .map((f) => {
      const timeStr = f.time.toLocaleTimeString([], {
        hour: '2-digit',
        minute: '2-digit',
      })
      const color = f.stars ? STAR_COLORS[f.stars] : '#999'
      const starHtml = `<span class="star-badge" style="background:${color}18; color:${color};">${STAR_LABELS[f.stars]} ${f.stars} star${f.stars > 1 ? 's' : ''}</span>`
      const insightHtml = f.insight
        ? `<span class="insight-badge">💡 ${f.insight}</span>`
        : `<span class="analyzing-tag">Getting insight</span>`
      return `<div class="fb-card" style="border-left-color:${color}">
        <div class="fb-top">
          ${starHtml}
          <span class="fb-time">${timeStr}</span>
        </div>
        <div class="fb-text"><q>${f.text}</q></div>
        <div class="fb-meta">${insightHtml}</div>
      </div>`
    })
    .join('')
}

async function analyzeWithClaude(entry) {
  try {
    const prompt = `You are analyzing customer feedback for a coffee shop. The customer gave ${entry.stars} star(s) and said: "${entry.text}". Respond with ONLY valid JSON, no markdown:
{"insight": "<one short actionable business advice phrase, max 8 words>"}`

    const res = await fetch('https://api.anthropic.com/v1/messages', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        model: 'claude-sonnet-4-20250514',
        max_tokens: 80,
        messages: [{ role: 'user', content: prompt }],
      }),
    })
    const data = await res.json()
    const txt = data.content.map((c) => c.text || '').join('')
    const parsed = JSON.parse(txt.replace(/```json|```/g, '').trim())
    entry.insight = parsed.insight
  } catch (e) {
    entry.insight = 'Review manually'
  }
  updateDashboard()
}

// Pre-load sample feedbacks
const samples = [
  {
    text: 'The espresso was absolutely perfect — rich, smooth, and the barista remembered my name!',
    stars: 5,
  },
  {
    text: 'Waited 15 minutes for a simple latte. The drink was good but the queue moved too slowly.',
    stars: 2,
  },
  {
    text: 'Love the cozy atmosphere and the oat milk options. Will definitely be back every week.',
    stars: 4,
  },
]
samples.forEach((s) => {
  const entry = {
    text: s.text,
    time: new Date(Date.now() - Math.random() * 3600000),
    stars: s.stars,
    insight: null,
  }
  feedbacks.push(entry)
  analyzeWithClaude(entry)
})
updateDashboard()
