export async function render() {
  const main = document.getElementById('main')
  main.innerHTML = `
    <section class="wrap page-hero">
      <div class="eyebrow">THE PROCESS</div>
      <h1>Your journey,<br>made easier.</h1>
      <p>
        A clear, step-by-step process to help you discover, understand, and apply for government schemes
        with confidence.
      </p>
    </section>

    <section class="wrap section">
      <div class="editorial-grid">
        <article class="step-card">
          <div class="step-num">STEP 01</div>
          <h3>Tell Us About Yourself</h3>
          <p>
            Share relevant information about your circumstances through a natural conversation.
            FormSathi asks only what's needed — education, family situation, location, occupation,
            or specific needs — to understand your context.
          </p>
          <ul class="step-details">
            <li>Conversational, not form-based</li>
            <li>Only relevant questions are asked</li>
            <li>Information stays private</li>
            <li>You can skip or update anytime</li>
          </ul>
        </article>

        <article class="step-card">
          <div class="step-num">STEP 02</div>
          <h3>Discover Relevant Schemes</h3>
          <p>
            Based on what you share, FormSathi explores government schemes that may match your
            profile. Results are drawn from available scheme databases and presented with
            clear summaries of purpose, benefits, and target groups.
          </p>
          <ul class="step-details">
            <li>Matched to your circumstances</li>
            <li>Clear, jargon-free summaries</li>
            <li>Links to official sources</li>
            <li>Results depend on available data</li>
          </ul>
        </article>

        <article class="step-card">
          <div class="step-num">STEP 03</div>
          <h3>Understand Scheme Requirements</h3>
          <p>
            For any scheme you're interested in, FormSathi breaks down eligibility conditions,
            required documents, income limits, residency rules, and application procedures
            into simpler language — with references to the original government sources.
          </p>
          <ul class="step-details">
            <li>Eligibility criteria explained</li>
            <li>Document checklists provided</li>
            <li>Important deadlines highlighted</li>
            <li>Source references included</li>
          </ul>
        </article>

        <article class="step-card">
          <div class="step-num">STEP 04</div>
          <h3>Upload and Understand Documents</h3>
          <p>
            Upload relevant documents (Aadhaar, income certificates, mark sheets, etc.) for
            AI-powered analysis. FormSathi extracts key information, identifies what each
            document proves, and flags potential issues or missing details.
          </p>
          <ul class="step-details">
            <li>Information extraction</li>
            <li>Document purpose identification</li>
            <li>Missing info detection</li>
            <li>Supporting evidence mapping</li>
          </ul>
        </article>

        <article class="step-card">
          <div class="step-num">STEP 05</div>
          <h3>Review Eligibility</h3>
          <p>
            Compare your circumstances against the scheme's stated requirements in a
            structured way. FormSathi organizes the criteria so you can see what you meet,
            what needs verification, and what may be gaps — without making official decisions.
          </p>
          <ul class="step-details">
            <li>Criteria comparison view</li>
            <li>Met / needs review / missing</li>
            <li>No official eligibility decision</li>
            <li>Evidence-backed assessment</li>
          </ul>
        </article>

        <article class="step-card">
          <div class="step-num">STEP 06</div>
          <h3>Prepare Your Application</h3>
          <p>
            Get a clear picture of what the application requires: documents to attach,
            forms to fill, offices to visit or portals to use, fees (if any), and steps
            to follow. Understand the process before you begin.
          </p>
          <ul class="step-details">
            <li>Required documents checklist</li>
            <li>Application steps outlined</li>
            <li>Important instructions noted</li>
            <li>Information to verify flagged</li>
          </ul>
        </article>

        <article class="step-card editorial-feature">
          <div class="step-num">STEP 07</div>
          <h3>Verify and Proceed</h3>
          <p>
            Before submitting any application, verify critical information — deadlines,
            eligibility, required documents, and procedures — with the official government
            source or department. FormSathi is a guide, not an authority. Final decisions
            rest with the respective government body.
          </p>
          <ul class="step-details">
            <li>Cross-check with official sources</li>
            <li>Confirm deadlines and fees</li>
            <li>Verify document requirements</li>
            <li>You remain in control</li>
          </ul>
        </article>
      </div>
    </section>

    <section class="wrap section" style="padding-bottom: 80px;">
      <div class="final-cta">
        <h2>Ready to begin?</h2>
        <p>Start your journey with a simple conversation.</p>
        <a class="button" href="/chat">Start Your Journey</a>
      </div>
    </section>
  `
}
