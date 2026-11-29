export async function render() {
  const main = document.getElementById('main')
  main.innerHTML = `
    <div class="chatgpt-shell">
      <aside class="chat-sidebar">
        <a class="chat-brand" href="/" aria-label="FormSathi home"><span class="brand-mark">F</span><span>FormSathi</span></a>
        <button class="new-chat-btn" id="new-chat"><span>＋</span> New chat</button>
        <div class="sidebar-label">YOUR GUIDE</div>
        <a class="sidebar-item active" href="/chat">⌕ <span>Scheme discovery</span></a>
        <a class="sidebar-item" href="/how-it-works">▤ <span>How it works</span></a>
        <a class="sidebar-item" href="/benefits">◈ <span>Benefits & services</span></a>
        <a class="sidebar-item" href="/safety">◇ <span>Safety & trust</span></a>
        <div class="sidebar-bottom"><div class="sidebar-note">FormSathi helps you understand government support. Always verify requirements with official sources.</div><a href="/privacy">Privacy</a></div>
      </aside>
      <section class="chat-main">
        <header class="chat-top"><div class="chat-top-title">FormSathi <span>▾</span></div><a href="/" class="chat-top-link">Back to website</a></header>
        <div class="chat-thread" id="chat-thread">
          <div class="chat-welcome" id="chat-welcome">
            <div class="welcome-symbol">F</div>
            <h1>What can I help you<br>understand today?</h1>
            <p>Ask about government schemes, eligibility, documents, or application steps.</p>
            <div class="prompt-grid">
              <button class="prompt-card">I am a student. What scholarships can I explore?<span>↗</span></button>
              <button class="prompt-card">Help me understand eligibility requirements.<span>↗</span></button>
              <button class="prompt-card">What documents are usually required?<span>↗</span></button>
              <button class="prompt-card">I need support for my family. Where do I start?<span>↗</span></button>
            </div>
          </div>
        </div>
        <div class="chat-composer-wrap">
          <div class="chat-connection-note"><span class="note-dot"></span> AI responses are not connected yet. Your message will not be answered by an AI.</div>
          <form class="chat-composer" id="chat-form">
            <button type="button" class="composer-attach" id="attach-btn" title="Attach a document">＋</button>
            <input type="file" id="chat-file" hidden accept=".pdf,.png,.jpg,.jpeg">
            <textarea id="chat-input" rows="1" placeholder="Ask FormSathi anything..." aria-label="Message FormSathi"></textarea>
            <button class="composer-send" type="submit" aria-label="Send message">↑</button>
          </form>
          <div class="composer-footer">FormSathi can help you prepare. Verify important details with official sources.</div>
        </div>
      </section>
    </div>
  `
  const thread = document.getElementById('chat-thread')
  const welcome = document.getElementById('chat-welcome')
  const input = document.getElementById('chat-input')
  const form = document.getElementById('chat-form')
  const addMessage = (text) => {
    if (welcome) welcome.remove()
    const bubble = document.createElement('div')
    bubble.className = 'chat-user-message'
    bubble.textContent = text
    thread.appendChild(bubble)
    thread.scrollTop = thread.scrollHeight
    document.querySelector('.chat-composer-wrap').scrollIntoView({behavior:'smooth',block:'end'})
    const info = document.createElement('div')
    info.className = 'chat-unavailable-message'
    info.innerHTML = '<div class="assistant-mark">F</div><div><strong>FormSathi</strong><p>The AI chat service is not connected yet, so I can’t answer this message. Your message is shown here only in this session.</p></div>'
    thread.appendChild(info)
    thread.scrollTop = thread.scrollHeight
    document.querySelector('.chat-composer-wrap').scrollIntoView({behavior:'smooth',block:'end'})
  }
  thread.addEventListener('click', e => { const btn=e.target.closest('.prompt-card'); if(btn){ input.value=btn.firstChild.textContent.trim(); input.focus({ preventScroll: true }); document.querySelector('.chat-composer-wrap').scrollIntoView({behavior:'smooth',block:'end'}); } })
  form.addEventListener('submit', e => { e.preventDefault(); const text=input.value.trim(); if(!text) return; addMessage(text); input.value=''; input.style.height='auto' })
  input.addEventListener('input', () => { input.style.height='auto'; input.style.height=Math.min(input.scrollHeight,150)+'px' })
  document.getElementById('new-chat').addEventListener('click', () => render())
  document.getElementById('attach-btn').addEventListener('click', () => document.getElementById('chat-file').click())
  document.getElementById('chat-file').addEventListener('change', e => { const f=e.target.files?.[0]; if(f) { const notice=document.createElement('div'); notice.className='file-selected'; notice.textContent='Selected: '+f.name+' (upload is not connected yet)'; document.querySelector('.chat-composer-wrap').prepend(notice) } })
}
