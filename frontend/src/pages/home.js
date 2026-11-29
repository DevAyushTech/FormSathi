export async function render() {
  const main = document.getElementById('main')
  main.innerHTML = `
    <section class="fs-home-hero">
      <img class="fs-home-hero-image" src="/images/hero-government.jpg" alt="" fetchpriority="high" decoding="async" aria-hidden="true">
      <div class="fs-home-hero-inner wrap">
        <span class="fs-home-kicker">A CITIZEN'S GUIDE TO GOVERNMENT SCHEMES</span>
        <h1>Government Schemes,<br><span>Made Simple.</span></h1>
        <p>Find, understand, and apply for government schemes with AI-powered guidance — from eligibility and documents to step-by-step application support.</p>
        <div class="fs-home-actions"><a class="fs-home-btn fs-home-btn-light" href="/chat">☏ &nbsp;Start Your Journey</a><a class="fs-home-btn fs-home-btn-outline" href="/how-it-works">Learn How It Works ↗</a></div>
      </div>
    </section>
    <div class="fs-home-quick wrap" aria-label="Quick services">
      <a href="/chat"><span>⌕</span> Scheme Discovery</a><a href="/chat"><span>▤</span> Eligibility Check</a><a href="/chat"><span>▧</span> Document Support</a><a href="/chat"><span>↗</span> Application Help</a><a href="/chat"><span>☏</span> Ask FormSathi</a>
    </div>
    <section class="fs-home-services">
      <div class="wrap">
        <div class="fs-home-heading"><div><span class="fs-home-eyebrow">WHAT YOU CAN DO</span><h2>Start wherever you are.</h2></div><a href="/benefits" class="fs-home-link">Explore all services ↗</a></div>
        <div class="fs-home-service-grid">
          <a class="fs-home-service-card" href="/chat"><span class="fs-home-card-icon">⌕</span><h3>Discover Schemes</h3><p>Find government schemes that match your profile, needs, and goals.</p><span class="fs-home-card-arrow">↗</span></a>
          <a class="fs-home-service-card" href="/chat"><span class="fs-home-card-icon">▤</span><h3>Check Eligibility</h3><p>Understand eligibility criteria in clear language, without confusion.</p><span class="fs-home-card-arrow">↗</span></a>
          <a class="fs-home-service-card" href="/chat"><span class="fs-home-card-icon">▧</span><h3>Get Document List</h3><p>Know what documents are required and identify what you may be missing.</p><span class="fs-home-card-arrow">↗</span></a>
          <a class="fs-home-service-card" href="/chat"><span class="fs-home-card-icon">▱</span><h3>Application Support</h3><p>Understand the process and get guided through the next steps.</p><span class="fs-home-card-arrow">↗</span></a>
        </div>
      </div>
    </section>
    <section class="fs-home-process">
      <div class="wrap"><div class="fs-home-process-top"><div><span class="fs-home-eyebrow fs-home-eyebrow-light">THE PROCESS</span><h2>How FormSathi Works.</h2></div><p>A simple guided flow that takes you from your information to a clearer, actionable application plan.</p></div>
        <div class="fs-home-steps"><div class="fs-home-step"><i>♙</i><b>Tell Us</b><span>About Yourself</span></div><div class="fs-home-step"><i>◎</i><b>Discover</b><span>Relevant Schemes</span></div><div class="fs-home-step"><i>▧</i><b>Upload</b><span>Your Documents</span></div><div class="fs-home-step"><i>♢</i><b>Understand</b><span>Your Eligibility</span></div><div class="fs-home-step"><i>☷</i><b>Prepare</b><span>Your Application</span></div><div class="fs-home-step"><i>✓</i><b>Get</b><span>Guidance & Support</span></div></div>
      </div>
    </section>
    <section class="fs-home-why"><div class="wrap fs-home-why-layout"><div class="fs-home-why-copy"><span class="fs-home-eyebrow">WHY FORMSATHI</span><h2>Your personal guide<br>to government support.</h2><p>FormSathi brings government scheme information, document understanding, and application guidance together in one simple, AI-powered platform — so you can access the benefits you may be eligible for without confusion.</p></div><div class="fs-home-feature-grid"><article><i>ϟ</i><div><h3>Fast & Easy</h3><p>Get answers in simple language.</p></div></article><article><i>♢</i><div><h3>Reliable Information</h3><p>Guidance with sources to verify.</p></div></article><article><i>♧</i><div><h3>For Everyone</h3><p>Students, families, job seekers, and more.</p></div></article><article><i>⌑</i><div><h3>Privacy First</h3><p>Your information is treated with care.</p></div></article><article><i>✧</i><div><h3>AI-Powered Guidance</h3><p>Clear explanations, tailored to your questions.</p></div></article><article><i>❀</i><div><h3>All in One Place</h3><p>Schemes, documents, eligibility, and support.</p></div></article></div></div></section>
    <section class="fs-home-final-cta"><div class="fs-home-final-art" aria-hidden="true"><img src="/assets/formsathi-building-crop.png" alt="Indian government building with the national emblem and flag"></div><div class="fs-home-final-copy"><span class="fs-home-eyebrow">GET STARTED TODAY</span><h2>Explore government schemes<br>with FormSathi.</h2><a href="/chat" class="fs-home-btn fs-home-btn-dark">☏ &nbsp;Start Chat Now ↗</a></div></section>
  `
}
