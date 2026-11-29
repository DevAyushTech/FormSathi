export async function render() {
  const main = document.getElementById('main')
  main.innerHTML = `
    <section class="wrap page-hero">
      <div class="eyebrow">WHAT FORMSATHI OFFERS</div>
      <h1>More clarity.<br>Less confusion.</h1>
      <p>
        Each capability is designed to reduce the friction between you and the government assistance
        you may be eligible for.
      </p>
    </section>

    <section class="wrap section">
      <div class="editorial-grid benefits-grid">
        <article class="benefit-card benefit-feature">
          <div class="benefit-number">01</div>
          <h3>Simplified Scheme Information</h3>
          <p>
            Government scheme documents are often dense, legalistic, and spread across multiple PDFs.
            FormSathi extracts the core information — purpose, benefits, eligibility, documents,
            deadlines, application process — and presents it in clear, structured language.
          </p>
          <div class="benefit-details">
            <h4>What this means for you:</h4>
            <ul>
              <li>No more deciphering bureaucratic language</li>
              <li>Key details organized in one place</li>
              <li>Links to official source documents</li>
              <li>Updates noted when schemes change</li>
            </ul>
          </div>
          <p class="benefit-note"><em>Information is based on available public sources. Always verify with the official scheme page.</em></p>
        </article>

        <article class="benefit-card">
          <div class="benefit-number">02</div>
          <h3>Personalized Scheme Discovery</h3>
          <p>
            Instead of browsing endless lists, you share your profile — location, income category,
            education, family details, occupation — and FormSathi surfaces schemes that may be
            relevant. It's a starting point for exploration, not a definitive match.
          </p>
          <div class="benefit-details">
            <h4>What this means for you:</h4>
            <ul>
              <li>Relevant schemes surfaced first</li>
              <li>Filter by category (education, health, housing, etc.)</li>
              <li>See why a scheme was suggested</li>
              <li>Results depend on available data</li>
            </ul>
          </div>
          <p class="benefit-note"><em>Discovery is based on matching criteria to available scheme data. Not all schemes may be in the database.</em></p>
        </article>

        <article class="benefit-card">
          <div class="benefit-number">03</div>
          <h3>Document Understanding</h3>
          <p>
            Upload documents like Aadhaar, income certificates, caste certificates, mark sheets,
            or bank statements. FormSathi analyzes them to extract structured information:
            names, dates, income figures, categories, issuance authorities — and explains what
            each document proves for scheme applications.
          </p>
          <div class="benefit-details">
            <h4>What this means for you:</h4>
            <ul>
              <li>Key data extracted automatically</li>
              <li>Document purpose identified</li>
              <li>Validity and expiry checked</li>
              <li>Cross-referenced with scheme needs</li>
            </ul>
          </div>
          <p class="benefit-note"><em>Document analysis is AI-assisted. Always verify extracted information against the original.</em></p>
        </article>

        <article class="benefit-card">
          <div class="benefit-number">04</div>
          <h3>Eligibility Guidance</h3>
          <p>
            Eligibility criteria can involve multiple intersecting conditions: income below X,
            belonging to category Y, resident of Z state, age between A and B, family income
            under C. FormSathi organizes these into a clear checklist so you can see what you
            meet, what needs documentation, and what may not apply.
          </p>
          <div class="benefit-details">
            <h4>What this means for you:</h4>
            <ul>
              <li>Criteria broken into checkable items</li>
              <li>Met / needs evidence / not met status</li>
              <li>Which documents prove each criterion</li>
              <li>No official eligibility decision made</li>
            </ul>
          </div>
          <p class="benefit-note"><em>Guidance is informational. Final eligibility is determined by the issuing authority.</em></p>
        </article>

        <article class="benefit-card">
          <div class="benefit-number">05</div>
          <h3>Document Gap Identification</h3>
          <p>
            One of the most common reasons applications are delayed or rejected is missing
            documentation. By comparing your uploaded documents against a scheme's requirements,
            FormSathi can flag what you have, what's expiring soon, and what you still need to
            obtain — before you start the application.
          </p>
          <div class="benefit-details">
            <h4>What this means for you:</h4>
            <ul>
              <li>Missing documents identified early</li>
              <li>Expiring certificates flagged</li>
              <li>Alternative documents suggested where accepted</li>
              <li>Helps avoid last-minute scrambles</li>
            </ul>
          </div>
          <p class="benefit-note"><em>Gap analysis is based on stated requirements. Some offices may accept alternatives not listed.</em></p>
        </article>

        <article class="benefit-card benefit-feature">
          <div class="benefit-number">06</div>
          <h3>Application Preparation</h3>
          <p>
            Knowing the steps before you begin saves time and reduces errors. FormSathi outlines
            the application workflow: which portal or office, which forms, what attachments,
            any fees, what happens after submission, and typical timelines — so you can prepare
            completely before starting.
          </p>
          <div class="benefit-details">
            <h4>What this means for you:</h4>
            <ul>
              <li>Step-by-step application overview</li>
              <li>Online vs offline process clarified</li>
              <li>Required attachments listed</li>
              <li>Post-submission expectations set</li>
            </ul>
          </div>
          <p class="benefit-note"><em>Procedures can change. Verify current process on the official portal before applying.</em></p>
        </article>

        <article class="benefit-card">
          <div class="benefit-number">07</div>
          <h3>Conversational Assistance</h3>
          <p>
            Instead of navigating complex menus, search filters, and department hierarchies,
            you simply ask: "What scholarships can my daughter apply for?" or "I have an
            income certificate from last year — is it still valid?" FormSathi responds in
            context, remembers your conversation, and guides you forward.
          </p>
          <div class="benefit-details">
            <h4>What this means for you:</h4>
            <ul>
              <li>Natural language questions</li>
              <li>Context-aware follow-ups</li>
              <li>No need to learn an interface</li>
              <li>Available when you need it</li>
            </ul>
          </div>
          <p class="benefit-note"><em>The conversational assistant is connected to the API and can guide you through questions, with official-source links when available.</em></p>
        </article>
      </div>
    </section>

    <section class="wrap section scheme-catalog-section">
      <div class="page-hero">
        <div class="eyebrow">OFFICIAL SOURCE DIRECTORY</div>
        <h2>Explore trusted scheme portals</h2>
        <p>Search the catalog for official government websites. Always confirm current eligibility, deadlines and application instructions at the source.</p>
      </div>
      <form id="scheme-search-form" class="scheme-search-form">
        <input id="scheme-search" type="search" placeholder="Search: scholarship, farmer, housing, jobs…" aria-label="Search official scheme portals">
        <button type="submit">Search</button>
      </form>
      <div id="scheme-catalog-results" class="scheme-catalog-results"><p>Loading official portals…</p></div>
    </section>

    <section class="wrap section" style="padding-bottom: 80px;">
      <div class="final-cta">
        <h2>Ready to explore?</h2>
        <p>Discover how FormSathi can help simplify your journey.</p>
        <a class="button" href="/chat">Start Your Journey</a>
      </div>
    </section>
  `
  const searchForm=document.getElementById('scheme-search-form')
  const searchInput=document.getElementById('scheme-search')
  const results=document.getElementById('scheme-catalog-results')
  const loadCatalog=async(q='')=>{
    results.textContent='Loading…'
    try{
      const base=(import.meta.env.VITE_API_BASE_URL||'https://formsathi-api.onrender.com').replace(/\/$/,'')
      const response=await fetch(base+'/api/v1/schemes/catalog'+(q?'?q='+encodeURIComponent(q):''))
      const data=await response.json()
      if(!response.ok)throw new Error(data.detail||'Catalog unavailable')
      results.innerHTML=''
      if(!data.items.length){results.textContent='No portals matched. Try a broader search.';return}
      data.items.forEach(item=>{
        const card=document.createElement('article');card.className='scheme-source-card'
        const h=document.createElement('h3');h.textContent=item.title
        const p=document.createElement('p');p.textContent=item.description
        const a=document.createElement('a');a.href=item.official_url;a.target='_blank';a.rel='noopener noreferrer';a.textContent='Visit official portal ↗'
        const small=document.createElement('small');small.textContent=item.source_owner+' · Catalog verified '+item.verified_at
        card.append(h,p,a,small);results.append(card)
      })
    }catch(error){results.textContent='Official portal catalog is temporarily unavailable. Please try again later.'}
  }
  searchForm.addEventListener('submit',event=>{event.preventDefault();loadCatalog(searchInput.value.trim())})
  loadCatalog()

}
