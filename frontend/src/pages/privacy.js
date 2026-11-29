export async function render() {
  const main = document.getElementById('main')
  main.innerHTML = `
    <section class="wrap page-hero">
      <div class="eyebrow">INFORMATION</div>
      <h1>Privacy<br>Policy.</h1>
      <p>
        How FormSathi handles your information — principles, practices, and commitments.
        <strong>This policy is a draft and subject to confirmation before launch.</strong>
      </p>
    </section>

    <section class="wrap section">
      <article class="content-card privacy-content">
        <div style="background: var(--warm); padding: 20px; border-radius: 8px; margin-bottom: 32px; border: 1px solid var(--rule);">
          <div>
            <strong style="color: var(--coffee);">Notice:</strong>
            <span style="color: var(--brown-mid);">This privacy policy describes intended principles and practices.
            Specific technical implementations (encryption standards, data retention periods,
            third-party processors, audit reports) will be finalized and independently verified
            before public launch. The final policy may differ from this draft.</span>
          </div>
        </div>

        <h2>Information We Collect</h2>
        <p style="color: var(--brown-mid); margin-top: 12px;">
          FormSathi collects only information you choose to provide:
        </p>
        <ul style="margin-top: 16px; padding-left: 20px; color: var(--brown-mid);">
          <li><strong style="color: var(--coffee);">Conversation data:</strong> Messages you send to the chat assistant.</li>
          <li><strong style="color: var(--coffee);">Uploaded documents:</strong> Files you upload for analysis (Aadhaar, certificates, etc.).</li>
          <li><strong style="color: var(--coffee);">Profile information:</strong> Details you share about your circumstances (location, income category, education, etc.).</li>
          <li><strong style="color: var(--coffee);">Technical data:</strong> Standard web analytics (page views, errors, performance) — no personal identifiers.</li>
        </ul>

        <h2>How We Use Your Information</h2>
        <p style="color: var(--brown-mid); margin-top: 12px;">
          Your information is used solely to provide the FormSathi service:
        </p>
        <ul style="margin-top: 16px; padding-left: 20px; color: var(--brown-mid);">
          <li>Analyzing documents you upload to extract relevant information</li>
          <li>Matching your profile to potentially relevant government schemes</li>
          <li>Providing conversational guidance on eligibility and applications</li>
          <li>Improving the service through anonymized, aggregated usage patterns</li>
        </ul>

        <h2>Document Privacy</h2>
        <p style="color: var(--brown-mid); margin-top: 12px;">
          Uploaded documents contain sensitive personal information. Our commitments:
        </p>
        <ul style="margin-top: 16px; padding-left: 20px; color: var(--brown-mid);">
          <li><strong style="color: var(--coffee);">Purpose-limited processing:</strong> Documents are analyzed only for the scheme guidance you requested.</li>
          <li><strong style="color: var(--coffee);">No training use:</strong> Your documents are not used to train or improve AI models.</li>
          <li><strong style="color: var(--coffee);">Session-based by default:</strong> Documents are processed for your active session and deleted afterward unless you explicitly save them.</li>
          <li><strong style="color: var(--coffee);">Your control:</strong> You can delete uploaded documents at any time.</li>
        </ul>

        <h2>Data Retention</h2>
        <p style="color: var(--brown-mid); margin-top: 12px;">
          <strong style="color: var(--coffee);">Intended principles (subject to confirmation):</strong>
        </p>
        <ul style="margin-top: 16px; padding-left: 20px; color: var(--brown-mid);">
          <li>Conversation history: Retained for your convenience across sessions (you can delete).</li>
          <li>Uploaded documents: Deleted after processing unless explicitly saved by you.</li>
          <li>Saved documents: Retained until you delete them.</li>
          <li>Analytics data: Aggregated and anonymized; raw logs retained for 30 days.</li>
        </ul>

        <h2>Data Sharing</h2>
        <p style="color: var(--brown-mid); margin-top: 12px;">
          We do not sell your data. Sharing is limited to:
        </p>
        <ul style="margin-top: 16px; padding-left: 20px; color: var(--brown-mid);">
          <li><strong style="color: var(--coffee);">Service providers:</strong> Cloud hosting, AI inference APIs (under strict data processing agreements).</li>
          <li><strong style="color: var(--coffee);">Legal requirements:</strong> Only when compelled by valid legal process.</li>
          <li><strong style="color: var(--coffee);">No government sharing:</strong> We do not share your data with government agencies.</li>
          <li><strong style="color: var(--coffee);">No advertising:</strong> Your data is not used for advertising or profiling.</li>
        </ul>

        <h2>Your Rights</h2>
        <p style="color: var(--brown-mid); margin-top: 12px;">
          You have the right to:
        </p>
        <ul style="margin-top: 16px; padding-left: 20px; color: var(--brown-mid);">
          <li>Access your data — request a copy of what we hold</li>
          <li>Delete your data — remove conversations, documents, and profile at any time</li>
          <li>Export your data — receive your information in a portable format</li>
          <li>Object to processing — opt out of analytics or specific features</li>
        </ul>

        <h2>Security</h2>
        <p style="color: var(--brown-mid); margin-top: 12px;">
          <strong style="color: var(--coffee);">Intended measures (subject to implementation verification):</strong>
        </p>
        <ul style="margin-top: 16px; padding-left: 20px; color: var(--brown-mid);">
          <li>Encryption in transit (TLS 1.3) and at rest (AES-256)</li>
          <li>Access controls and audit logging for internal systems</li>
          <li>Regular security assessments and penetration testing</li>
          <li>Incident response plan with notification procedures</li>
        </ul>

        <h2>Children's Privacy</h2>
        <p style="color: var(--brown-mid); margin-top: 12px;">
          FormSathi is not directed at children under 13. We do not knowingly collect
          information from children. If you believe a child has provided data, contact us
          and we will delete it.
        </p>

        <h2>Changes to This Policy</h2>
        <p style="color: var(--brown-mid); margin-top: 12px;">
          We may update this policy as the service evolves. Material changes will be
          communicated via the website and, where feasible, direct notification. The
          effective date is noted at the top of this page.
        </p>

        <h2>Contact</h2>
        <p style="color: var(--brown-mid); margin-top: 12px;">
          Questions about this policy or your data:
        </p>
        <p style="color: var(--brown-mid); margin-top: 8px;">
          Email: <a href="mailto:privacy@formsathi.example" style="text-decoration: underline; text-underline-offset: 4px;">privacy@formsathi.example</a>
          (placeholder — final contact to be confirmed)
        </p>

        <p style="margin-top: 32px; padding-top: 24px; border-top: 1px solid var(--rule); font-size: 14px; color: var(--tan);">
          <em>Last updated: November 2026 (draft) — Subject to confirmation before launch.</em>
        </p>
      </article>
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
