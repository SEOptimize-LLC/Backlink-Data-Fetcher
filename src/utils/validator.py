"""URL validation and normalization utilities."""

from typing import List, Tuple, Dict
from urllib.parse import urlparse, urlunparse
import validators

from src.config.settings import URL_SCHEMES, MAX_URL_LENGTH, DEFAULT_COST_PER_REQUEST


def validate_url_format(url: str) -> bool:
    """
    Validate if a URL has proper format.

    Args:
        url: URL string to validate

    Returns:
        True if URL is valid, False otherwise
    """
    if not url or not isinstance(url, str):
        return False

    # Check length
    if len(url) > MAX_URL_LENGTH:
        return False

    # Use validators library
    if not validators.url(url):
        return False

    # Check scheme
    parsed = urlparse(url)
    if parsed.scheme not in URL_SCHEMES:
        return False

    return True


def normalize_url(url: str) -> str:
    """
    Normalize a URL by converting to lowercase and removing trailing slash.

    Args:
        url: URL string to normalize

    Returns:
        Normalized URL string
    """
    if not url:
        return url

    # Parse URL
    parsed = urlparse(url.strip())

    # Normalize components
    scheme = parsed.scheme.lower()
    netloc = parsed.netloc.lower()
    path = parsed.path.rstrip('/') if parsed.path != '/' else parsed.path

    # Reconstruct URL
    normalized = urlunparse((
        scheme,
        netloc,
        path,
        parsed.params,
        parsed.query,
        parsed.fragment
    ))

    return normalized


def remove_duplicates(urls: List[str]) -> Tuple[List[str], int]:
    """
    Remove duplicate URLs from a list.

    Args:
        urls: List of URL strings

    Returns:
        Tuple of (unique_urls, duplicate_count)
    """
    if not urls:
        return [], 0

    # Normalize and track seen URLs
    seen = set()
    unique_urls = []

    for url in urls:
        normalized = normalize_url(url)
        if normalized and normalized not in seen:
            seen.add(normalized)
            unique_urls.append(normalized)

    duplicate_count = len(urls) - len(unique_urls)

    return unique_urls, duplicate_count


def validate_and_clean_urls(urls: List[str]) -> Dict:
    """
    Validate and clean a list of URLs.

    Args:
        urls: List of URL strings to validate

    Returns:
        Dictionary containing validation results:
        {
            'valid_urls': List of valid unique URLs,
            'invalid_urls': List of invalid URLs with reasons,
            'duplicate_count': Number of duplicates removed,
            'stats': {
                'total': Total URLs provided,
                'valid': Number of valid URLs,
                'invalid': Number of invalid URLs,
                'duplicates': Number of duplicates removed
            }
        }
    """
    if not urls:
        return {
            'valid_urls': [],
            'invalid_urls': [],
            'duplicate_count': 0,
            'stats': {'total': 0, 'valid': 0, 'invalid': 0, 'duplicates': 0}
        }

    valid_urls = []
    invalid_urls = []

    # Validate each URL
    for url in urls:
        url = url.strip() if isinstance(url, str) else str(url)

        if not url:
            continue

        if validate_url_format(url):
            valid_urls.append(url)
        else:
            invalid_urls.append({
                'url': url,
                'reason': 'Invalid URL format'
            })

    # Remove duplicates from valid URLs
    unique_urls, duplicate_count = remove_duplicates(valid_urls)

    return {
        'valid_urls': unique_urls,
        'invalid_urls': invalid_urls,
        'duplicate_count': duplicate_count,
        'stats': {
            'total': len(urls),
            'valid': len(unique_urls),
            'invalid': len(invalid_urls),
            'duplicates': duplicate_count
        }
    }


def estimate_api_cost(url_count: int, cost_per_request: float = None) -> Dict:
    """
    Estimate the API cost for processing URLs.

    Args:
        url_count: Number of URLs to process
        cost_per_request: Cost per API request (defaults to settings value)

    Returns:
        Dictionary with cost estimation:
        {
            'total_cost': Total estimated cost in USD,
            'cost_per_request': Cost per single request,
            'url_count': Number of URLs
        }
    """
    if cost_per_request is None:
        cost_per_request = DEFAULT_COST_PER_REQUEST

    total_cost = url_count * cost_per_request

    return {
        'total_cost': round(total_cost, 4),
        'cost_per_request': cost_per_request,
        'url_count': url_count
    }


def get_url_preview(urls: List[str], max_preview: int = 5) -> List[str]:
    """
    Get a preview of URLs (first N URLs).

    Args:
        urls: List of URLs
        max_preview: Maximum number of URLs to preview

    Returns:
        List of preview URLs
    """
    return urls[:max_preview]
