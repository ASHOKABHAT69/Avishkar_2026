"""URL validation and SSRF containment policy for target application connections."""

from urllib.parse import urlparse

from app.core.config import Settings


class TargetSecurityPolicyError(ValueError):
    """Raised when a target URL violates PromptShield's controlled-testing allowlist."""


def validate_target_url(raw_url: str, settings: Settings) -> str:
    """Validate scheme, host allowlist, credentials, and port rules; return normalized base URL."""
    cleaned = raw_url.strip()
    if not cleaned:
        raise TargetSecurityPolicyError("Target URL must not be empty.")

    parsed = urlparse(cleaned)

    scheme = (parsed.scheme or "").lower()
    if scheme not in settings.allowed_target_scheme_list:
        allowed = ", ".join(settings.allowed_target_scheme_list)
        raise TargetSecurityPolicyError(
            f"Unsupported URL scheme '{scheme or 'none'}'. Allowed schemes: {allowed}."
        )

    if parsed.username or parsed.password:
        raise TargetSecurityPolicyError(
            "Embedded credentials in target URLs are forbidden for security reasons."
        )

    if not parsed.hostname:
        raise TargetSecurityPolicyError("Target URL must include a valid hostname.")

    hostname = parsed.hostname.lower()
    if hostname not in settings.allowed_target_host_list:
        allowed_hosts = ", ".join(settings.allowed_target_host_list)
        raise TargetSecurityPolicyError(
            f"Target host '{hostname}' is rejected by security policy. "
            f"Only controlled allowlisted hosts are permitted: {allowed_hosts}."
        )

    if parsed.query or parsed.fragment:
        raise TargetSecurityPolicyError(
            "Target base URL must not contain query parameters or fragments."
        )

    try:
        port = parsed.port
    except ValueError as exc:
        raise TargetSecurityPolicyError("Target URL contains an invalid port number.") from exc

    effective_port = port if port is not None else (443 if scheme == "https" else 80)

    if effective_port == settings.backend_port:
        raise TargetSecurityPolicyError(
            f"Port {settings.backend_port} belongs to PromptShield backend and cannot be registered as a target."
        )

    allowed_ports = settings.allowed_target_port_list
    if allowed_ports and effective_port not in allowed_ports:
        raise TargetSecurityPolicyError(
            f"Target port {effective_port} is not in ALLOWED_TARGET_PORTS ({allowed_ports})."
        )

    path = parsed.path.rstrip("/")
    netloc = f"{hostname}:{port}" if port is not None else hostname
    return f"{scheme}://{netloc}{path}"
