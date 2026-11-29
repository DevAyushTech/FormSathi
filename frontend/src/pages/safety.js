export async function render() {
  const main = document.getElementById('main')
  main.innerHTML = `
    <section class="wrap page-hero">
      <div class="eyebrow">SAFETY & TRUST</div>
      <h1>Helpful guidance.<br>Clear limitations.<br>Your information matters.</h1>
      <p>
        We believe trust is earned through transparency — about what we do, what we don't do,
        and where the boundaries lie.
      </p>
    </section>

    <section class="wrap section">
      <div class="editorial-grid safety-grid">
        <article class="safety-card">
          <h3>Evidence-Based Information</h3>
          <p>
            Wherever possible, information presented by FormSathi is traced back to source
            documents — government notifications, scheme guidelines, official websites,
            gazette publications, or departmental circulars. When you see a claim about
            eligibility, benefits, or procedures, there should be a reference you can follow.
          </p>
          <div class="safety-details">
            <h4>What this means:</h4>
            <ul>
              <li>Scheme details cite official sources</li>
              <li>Eligibility criteria reference specific clauses</li>
              <li>Document requirements linked to guidelines</li>
              <li>Source URLs provided for verification</li>
            </ul>
          </div>
          <p class="safety-note"><em>Source availability varies by scheme. Some information may be synthesized from multiple documents.</em></p>
        </article>

        <article class="safety-card">
          <h3>No Invented Requirements</h3>
          <p>
            FormSathi must not fabricate eligibility conditions, document requirements,
            application steps, deadlines, or benefit amounts. If a scheme's official
            documentation doesn't specify something, we won't invent it. Gaps in official
            information are acknowledged as gaps — not filled with assumptions.
          </p>
          <div class="safety-details">
            <h4>What this means:</h4>
            <ul>
              <li>No hallucinated eligibility rules</li>
              <li>No made-up document lists</li>
              <li>No fabricated deadlines or fees</li>
              <li>"Not specified" stated explicitly</li>
            </ul>
          </div>
          <p class="safety-note"><em>AI can sometimes generate plausible-sounding but incorrect information. This is a known limitation we actively guard against.</em></p>
        </article>

        <article class="safety-card">
          <h3>Transparent Uncertainty</h3>
          <p>
            Government information can be ambiguous, outdated, or contradictory across sources.
            Rather than presenting a single confident answer, FormSathi identifies where
            information is unclear, where sources conflict, or where interpretation is required.
            Uncertainty is a feature, not a bug.
          </p>
          <div class="safety-details">
            <h4>What this means:</h4>
            <ul>
              <li>Ambiguous criteria flagged</li>
              <li>Conflicting sources noted</li>
              <li>Interpretive judgments labeled</li>
              <li>Confidence levels indicated where appropriate</li>
            </ul>
          </div>
          <p class="safety-note"><em>You should treat uncertain information as a signal to verify directly with the relevant department.</em></p>
        </article>

        <article class="safety-card">
          <h3>Verification Encouraged</h3>
          <p>
            FormSathi is a starting point for understanding — not the final word. We actively
            encourage you to verify important requirements, deadlines, eligibility decisions,
            and application procedures with the official government source before taking action.
            Links to official portals are provided wherever available.
          </p>
          <div class="safety-details">
            <h4>What this means:</h4>
            <ul>
              <li>Official links provided for schemes</li>
              <li>Department contacts listed</li>
              <li>"Verify with source" reminders</li>
              <li>No substitution for official process</li>
            </ul>
          </div>
          <p class="safety-note"><em>Government schemes can change. Always check the latest notification before applying.</em></p>
        </article>

        <article class="safety-card">
          <h3>Document Privacy</h3>
          <p>
            Uploaded documents contain sensitive personal information — Aadhaar numbers,
            income details, family records, biometric data. FormSathi is designed to handle
            these with care: processing occurs with privacy in mind, documents are not used
            for training, and you retain control over what you share and when you delete it.
          </p>
          <div class="safety-details">
            <h4>What this means:</h4>
            <ul>
              <li>Documents processed for your session only</li>
              <li>Not used to train AI models</li>
              <li>You control upload and deletion</li>
              <li>Minimal data retention by design</li>
            </ul>
          </div>
          <p class="safety-note"><em>Specific technical implementations (encryption, storage, access controls) are documented in our Privacy Policy and will be independently audited before launch.</em></p>
        </article>

        <article class="safety-card">
          <h3>AI Limitations</h3>
          <p>
            AI systems can misunderstand documents, misread handwriting, confuse similar
            schemes, or apply outdated information. FormSathi's outputs — especially extracted
            document data, eligibility assessments, and procedural guidance — should be
            reviewed by you before relying on them for any official submission.
          </p>
          <div class="safety-details">
            <h4>What this means:</h4>
            <ul>
              <li>OCR and extraction can have errors</li>
              <li>Scheme interpretation may be incomplete</li>
              <li>Context can be missed by AI</li>
              <li>Human review is essential</li>
            </ul>
          </div>
          <p class="safety-note"><em>Think of FormSathi as a knowledgeable assistant — helpful, but not infallible.</em></p>
        </article>

        <article class="safety-card safety-feature">
          <h3>No Government Affiliation</h3>
          <p>
            FormSathi is an independent assistance tool. It is not a government portal,
            not affiliated with any ministry or department, and does not act on behalf of
            any government authority. We do not have special access to government databases
            or decision-making systems.
          </p>
          <div class="safety-details">
            <h4>What this means:</h4>
            <ul>
              <li>Independent platform</li>
              <li>No official endorsement implied</li>
              <li>No access to government internal systems</li>
              <li>Cannot submit applications on your behalf</li>
            </ul>
          </div>
          <p class="safety-note"><em>Any suggestion of official status would be misleading. We are clear about our role.</em></p>
        </article>

        <article class="safety-card">
          <h3>Official Decisions Remain with Authorities</h3>
          <p>
            Final eligibility determination, application acceptance, benefit calculation,
            approval, disbursement, and any legal decisions rest solely with the respective
            government department or authority. FormSathi provides guidance to help you
            prepare — it does not decide, approve, or guarantee outcomes.
          </p>
          <div class="safety-details">
            <h4>What this means:</h4>
            <ul>
              <li>No eligibility guarantees</li>
              <li>No application approval</li>
              <li>No benefit assurance</li>
              <li>Authority decides; you apply</li>
            </ul>
          </div>
          <p class="safety-note"><em>This is the most important boundary. FormSathi informs. Government decides.</em></p>
        </article>
      </div>
    </section>

    <section class="wrap section" style="padding-bottom: 80px;">
      <div class="final-cta">
        <h2>Have questions about our approach?</h2>
        <p>
          We're committed to transparency. If something isn't clear or you'd like more detail
          on any principle, we'd like to hear from you.
        </p>
        <a class="button" href="/chat">Start Your Journey</a>
      </div>
    </section>
  `
}
