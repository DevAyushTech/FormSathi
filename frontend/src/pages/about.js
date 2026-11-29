export async function render() {
  const main = document.getElementById('main')
  main.innerHTML = `
    <section class="wrap page-hero">
      <div class="eyebrow">ABOUT FORMSATHI</div>
      <h1>Why FormSathi<br>exists.</h1>
      <p>
        Government assistance programs can be difficult to navigate. FormSathi was built to change that.
      </p>
    </section>

    <section class="wrap section">
      <div class="editorial-grid">
        <article class="content-card">
          <div class="eyebrow">THE PROBLEM</div>
          <h2>Navigating government<br>schemes is harder than<br>it should be.</h2>
          <p style="color: var(--brown-mid); margin-top: 16px;">
            Millions of people in India are eligible for government assistance but don't access it.
            The barriers aren't just about awareness — they're about complexity.
          </p>
          <div class="problem-grid" style="margin-top: 24px;">
            <div class="problem-item">
              <h4>Fragmented Information</h4>
              <p>Scheme details are spread across different websites, PDFs, and department portals.</p>
            </div>
            <div class="problem-item">
              <h4>Complex Eligibility</h4>
              <p>Conditions involve income thresholds, categories, residency, and family composition.</p>
            </div>
            <div class="problem-item">
              <h4>Document Confusion</h4>
              <p>Applicants often don't know which documents prove what, or what's missing.</p>
            </div>
            <div class="problem-item">
              <h4>Unclear Application Steps</h4>
              <p>Procedures vary — online portals, offline offices, different forms for similar schemes.</p>
            </div>
          </div>
        </article>

        <article class="content-card" style="display: flex; flex-direction: column; justify-content: center;">
          <div class="eyebrow">THE IMPACT</div>
          <h2 style="font-size: clamp(24px, 2.5vw, 32px);">Eligible citizens miss out on support they deserve.</h2>
          <p style="color: var(--brown-mid); margin-top: 16px; font-size: 16px; line-height: 1.7;">
            The gap between available government schemes and actual access isn't about willingness — it's about navigability.
            People shouldn't need to be experts in bureaucracy to receive the support they're entitled to.
          </p>
        </article>
      </div>
    </section>

    <section class="wrap section section-warm" style="border-radius: 12px; margin-bottom: 32px;">
      <div class="editorial-grid">
        <article class="content-card" style="background: var(--cream);">
          <div class="eyebrow">OUR APPROACH</div>
          <h2>AI-assisted conversation,<br>organized information,<br>document understanding.</h2>
          <p style="color: var(--brown-mid); margin-top: 16px;">
            FormSathi brings three capabilities together in one experience:
          </p>
          <div class="approach-grid" style="margin-top: 24px;">
            <div class="approach-item">
              <h4>Conversational Guidance</h4>
              <p>Ask questions naturally. Get answers in plain language. No forms to decode.</p>
            </div>
            <div class="approach-item">
              <h4>Information Organization</h4>
              <p>Scheme details, eligibility, and procedures structured for clarity — with sources.</p>
            </div>
            <div class="approach-item">
              <h4>Document Intelligence</h4>
              <p>Upload documents. Extract key data. Identify gaps. Map evidence to requirements.</p>
            </div>
          </div>
        </article>
      </div>
    </section>

    <section class="wrap section">
      <div class="editorial-grid">
        <article class="content-card">
          <div class="eyebrow">OUR MISSION</div>
          <h2>Make government assistance<br>easier to understand<br>and navigate.</h2>
          <p style="color: var(--brown-mid); margin-top: 16px;">
            Not to replace government systems. Not to make decisions for people.
            Simply to bridge the gap between what schemes offer and what people can actually access.
          </p>
          <div style="margin-top: 24px; padding-top: 24px; border-top: 1px solid var(--rule);">
            <h4 style="margin-bottom: 16px;">What we believe:</h4>
            <ul style="list-style: none; padding: 0; display: grid; gap: 12px;">
              <li style="display: flex; gap: 10px; align-items: flex-start;"><strong style="color: var(--coffee);">Clarity over complexity</strong> — Information should be understandable.</li>
              <li style="display: flex; gap: 10px; align-items: flex-start;"><strong style="color: var(--coffee);">Guidance over gates</strong> — Help people navigate, don't block them.</li>
              <li style="display: flex; gap: 10px; align-items: flex-start;"><strong style="color: var(--coffee);">Evidence over assumptions</strong> — Base answers on sources, not guesses.</li>
              <li style="display: flex; gap: 10px; align-items: flex-start;"><strong style="color: var(--coffee);">Privacy by design</strong> — Your documents and data stay yours.</li>
              <li style="display: flex; gap: 10px; align-items: flex-start;"><strong style="color: var(--coffee);">Humility in AI</strong> — Acknowledge uncertainty. Never fabricate.</li>
            </ul>
          </div>
        </article>

        <article class="content-card">
          <div class="eyebrow">WHO WE'RE BUILDING FOR</div>
          <h2>Students. Families.<br>Applicants. People<br>who need clarity.</h2>
          <p style="color: var(--brown-mid); margin-top: 16px;">
            FormSathi is for anyone who has ever stared at a government website wondering:
            "Am I eligible? What documents do I need? Where do I even start?"
          </p>
          <div class="audience-grid" style="margin-top: 24px;">
            <div class="audience-item">
              <h4>Students & Scholars</h4>
              <p>Scholarships, education loans, hostel schemes, merit awards</p>
            </div>
            <div class="audience-item">
              <h4>Families & Households</h4>
              <p>Ration cards, housing, maternity benefits, child welfare, pension</p>
            </div>
            <div class="audience-item">
              <h4>Individual Applicants</h4>
              <p>Employment schemes, skill training, startup support, subsidies</p>
            </div>
            <div class="audience-item">
              <h4>People Unfamiliar with Process</h4>
              <p>First-time applicants, rural users, those without digital access</p>
            </div>
          </div>
          <p style="margin-top: 16px; font-size: 13px; color: var(--tan);">
            <em>Note: These are potential use cases. FormSathi does not guarantee eligibility or benefits for any group.</em>
          </p>
        </article>
      </div>
    </section>

    <section class="wrap section" style="padding-bottom: 80px;">
      <div class="final-cta">
        <h2>Ready to explore?</h2>
        <p>Start your journey with a simple conversation.</p>
        <a class="button" href="/chat">Start Your Journey</a>
      </div>
    </section>
  `
}
