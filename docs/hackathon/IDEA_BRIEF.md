# FormSathi — Idea Brief
## Campus to Cloud Hackathon, Techfest 2026–27

### The problem
Government benefit and scholarship information is often spread across long PDFs, official notices and application instructions. Citizens may struggle to understand eligibility conditions, required documents, application steps and deadlines—especially when the source uses formal or technical language. Missing one condition or misunderstanding a requirement can lead to wasted time or an incomplete application.

### Who it is for
- Students and families exploring scholarships and education assistance.
- First-time applicants who need help interpreting official scheme documents.
- Citizens who prefer a plain-language explanation before starting an application.

### The solution
FormSathi is a document-first, evidence-aware government-benefits navigator. A user uploads a scheme notification or application PDF. FormSathi extracts readable text page-by-page, identifies useful information, and presents:
1. Scheme identification and a short explanation.
2. Eligibility conditions found in the uploaded source.
3. Required documents and application method.
4. Deadlines or benefits only when the source contains them.
5. Page-linked evidence and warnings where information is ambiguous, conflicting, incomplete or requires manual verification.
6. A conversational interface for asking follow-up questions about the available source context.

### How it works
1. **Upload:** Accept a PDF or supported image after validating file type, signature, size and readability.
2. **Extract:** Extract PDF text page-by-page; use OCR for image/scanned content when configured.
3. **Analyze:** On explicit user request, split extracted text into bounded page-aware chunks and send it to the configured AI provider.
4. **Verify:** Validate the structured response and check that quoted evidence exists in the source document.
5. **Explain:** Show structured results, source page references, uncertainty and next steps. FormSathi does not submit applications or make eligibility decisions on behalf of a government authority.

### Bharat impact and measurement
The prototype is designed to reduce the effort required to understand a scheme document. During a real pilot, measure:
- Time taken by a participant to locate eligibility and document requirements, before and after using FormSathi.
- Percentage of extracted facts with page-linked supporting evidence.
- Number of ambiguous/conflicting facts correctly flagged for manual review.
- Task completion rate for finding the application method and deadline when present.

No impact numbers are claimed until measured with real participants. The demo should use a public/sample scheme document and must not imply official government affiliation.

### Safety and trust
- Evidence is displayed with source page numbers.
- Unsupported or conflicting facts are not presented as confirmed rules.
- Missing deadlines are shown as unavailable rather than invented.
- Users are warned not to upload sensitive identity or financial documents to a public prototype.
- FormSathi is an information assistant, not a government portal, legal advisor or guarantee of scheme eligibility.

### Prototype links
- Source repository: https://github.com/DevAyushTech/FormSathi
- Existing web prototype: https://form-sathi-khaki.vercel.app/
- Existing API: https://formsathi-api.onrender.com/
- AWS-hosted URL: **To be added only after deployment and verification.**
