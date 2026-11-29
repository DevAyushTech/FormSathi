from app.core.exceptions import ApplicationError


class ConfigurationError(ApplicationError):
    status = 503
    code = "ai_configuration"
    public_message = (
        "Configure AI_PROVIDER, AI_MODEL, a trusted AI_BASE_URL and AI_API_KEY."
    )


class ProviderError(ApplicationError):
    status = 502
    code = "ai_provider_error"
    public_message = "AI provider request failed."


class ProviderTimeout(ProviderError):
    status = 504
    code = "ai_timeout"
    public_message = "AI provider timed out."


class ProviderBusy(ProviderError):
    status = 429
    code = "ai_rate_limit"
    public_message = "AI provider rate limit reached. Retry later."


class ProviderQuotaExceeded(ProviderError):
    status = 429
    code = "ai_quota_exceeded"
    public_message = (
        "AI provider quota is unavailable. Check provider billing or quota."
    )


class ProviderInvalidRequest(ProviderError):
    status = 502
    code = "ai_provider_error"
    public_message = "AI provider rejected the request."


class InvalidOutput(ProviderError):
    def __init__(self, reason: str = "invalid_output", detail: str = ""):
        super().__init__()
        self.reason = reason
        self.detail = detail

    code = "ai_invalid_output"
    public_message = (
        "AI output was incomplete, invalid, or unsupported by its citation."
    )


class SourceUnavailable(ApplicationError):
    status = 409
    code = "source_unavailable"
    public_message = "Analysis requires completed extraction with readable text."


class AnalysisLimit(ApplicationError):
    status = 413
    code = "analysis_limit"
    public_message = "Source exceeds AI_MAX_INPUT_CHARS. No text was sent."


class AnalysisMissing(ApplicationError):
    status = 404
    code = "analysis_not_found"
    public_message = "No analysis exists for this document."
