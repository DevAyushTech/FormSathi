export function initFooter() {
  const html = `
    <div class="wrap">
      <div class="foot-row">
        <div>
          <span class="formsathi-logo foot-logo" role="img" aria-label="FormSathi logo"></span><span class="foot-brand-name">FormSathi</span>
          <span class="foot-brand-sub">Government Schemes Assistant</span>
        </div>
        <nav aria-label="Footer navigation">
          <small>NAVIGATE</small>
          <a href="/">Home</a>
          <a href="/how-it-works">How It Works</a>
          <a href="/about">About</a>
          <a href="/benefits">Benefits</a>
          <a href="/safety">Safety & Trust</a>
        </nav>
        <div>
          <small>INFORMATION</small>
          <a href="/privacy">Privacy</a>
          <a href="/chat">Chat</a>
        </div>
      </div>
      <p class="disclaimer">FormSathi provides informational assistance only. Scheme eligibility, application decisions, and approvals are determined by the respective government authorities.</p>
    </div>
  `

  document.getElementById('site-footer').innerHTML = `<footer>${html}</footer>`

  const dialogHtml = `
    <button id="close" aria-label="Close chat entry">Close</button>
    <div class="eyebrow">FORMSATHI / CHAT</div>
    <h2 id="chat-title">Start your journey</h2>
    <p style="color: var(--brown-mid); margin-top: 12px;">Chat is not connected yet. In the meantime, explore how scheme discovery and application guidance will work.</p>
    <a class="button" href="/how-it-works" style="margin-top: 20px;">Explore the process</a>
  `
  document.getElementById('chat-dialog').innerHTML = dialogHtml

  document.getElementById('close').onclick = () => document.getElementById('chat-dialog').close()
}
