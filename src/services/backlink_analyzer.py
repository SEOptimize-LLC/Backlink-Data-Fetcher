"""Business logic for backlink analysis and processing."""

import time
import asyncio
from typing import List, Dict, Tuple, Optional, Callable
from datetime import datetime

from src.api.dataforseo_client import DataForSEOClient
from src.config.settings import BATCH_THRESHOLD, REQUEST_DELAY


class BacklinkAnalyzer:
    """Service for analyzing backlinks from URLs."""

    def __init__(self, api_client: DataForSEOClient):
        """
        Initialize the backlink analyzer.

        Args:
            api_client: Configured DataForSEO API client
        """
        self.api_client = api_client

    def _extract_metrics(self, url: str, api_response: Dict) -> Dict:
        """
        Extract relevant metrics from API response.

        Args:
            url: Target URL
            api_response: Raw API response dictionary

        Returns:
            Dictionary with extracted metrics
        """
        # DataForSEO Backlinks Summary response structure
        # Reference: https://docs.dataforseo.com/v3/backlinks/summary/live/

        metrics = {
            'url': url,
            'timestamp': datetime.now().isoformat()
        }

        # Core metrics
        metrics['referring_domains'] = api_response.get('referring_domains', 0)
        metrics['total_backlinks'] = api_response.get('backlinks', 0)

        # Dofollow/Nofollow split
        metrics['dofollow_backlinks'] = api_response.get('dofollow', 0)
        metrics['nofollow_backlinks'] = api_response.get('nofollow', 0)

        # Referring pages
        metrics['referring_pages'] = api_response.get('referring_pages', 0)

        # Domain authority metrics
        metrics['domain_rank'] = api_response.get('rank', 'N/A')

        # Additional metrics if available
        if 'referring_ips' in api_response:
            metrics['referring_ips'] = api_response['referring_ips']

        if 'referring_subnets' in api_response:
            metrics['referring_subnets'] = api_response['referring_subnets']

        # Trust/authority scores (if available)
        info = api_response.get('info', {})
        if info:
            metrics['spam_score'] = info.get('spam_score', 'N/A')
            metrics['domain_trust'] = info.get('trust', 'N/A')

        return metrics

    def process_urls_sequential(
        self,
        urls: List[str],
        progress_callback: Optional[Callable] = None
    ) -> Tuple[List[Dict], List[Dict]]:
        """
        Process URLs sequentially (for <2000 URLs).

        Args:
            urls: List of URLs to process
            progress_callback: Optional callback function(current, total, message)

        Returns:
            Tuple of (results, errors)
        """
        results = []
        errors = []
        total = len(urls)

        for i, url in enumerate(urls):
            try:
                # Fetch data from API
                api_response = self.api_client.get_backlinks_summary(url)

                if api_response:
                    # Extract metrics
                    metrics = self._extract_metrics(url, api_response)
                    results.append(metrics)
                else:
                    # API returned no data
                    errors.append({
                        'url': url,
                        'error': 'API returned no data',
                        'timestamp': datetime.now().isoformat()
                    })

            except Exception as e:
                # Unexpected error
                errors.append({
                    'url': url,
                    'error': str(e),
                    'timestamp': datetime.now().isoformat()
                })

            # Update progress
            current = i + 1
            if progress_callback:
                progress_callback(
                    current,
                    total,
                    f"Processing {current}/{total} URLs..."
                )

            # Rate limiting delay (except for last request)
            if i < total - 1:
                time.sleep(REQUEST_DELAY)

        return results, errors

    def process_urls_batch(
        self,
        urls: List[str],
        progress_callback: Optional[Callable] = None
    ) -> Tuple[List[Dict], List[Dict]]:
        """
        Process URLs in batch mode (for ≥2000 URLs).

        Args:
            urls: List of URLs to process
            progress_callback: Optional callback function(current, total, message)

        Returns:
            Tuple of (results, errors)
        """
        # Run async batch processing
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        try:
            api_results, api_errors = loop.run_until_complete(
                self.api_client.batch_get_backlinks(urls, progress_callback)
            )
        finally:
            loop.close()

        # Extract metrics from API results
        results = []
        for api_response in api_results:
            try:
                url = api_response.get('target', 'unknown')
                metrics = self._extract_metrics(url, api_response)
                results.append(metrics)
            except Exception as e:
                api_errors.append({
                    'url': api_response.get('target', 'unknown'),
                    'error': f"Error extracting metrics: {str(e)}",
                    'timestamp': datetime.now().isoformat()
                })

        return results, api_errors

    def process_urls(
        self,
        urls: List[str],
        progress_callback: Optional[Callable] = None
    ) -> Tuple[List[Dict], List[Dict]]:
        """
        Process URLs with automatic mode selection (sequential or batch).

        Args:
            urls: List of URLs to process
            progress_callback: Optional callback function(current, total, message)

        Returns:
            Tuple of (results, errors)
        """
        if not urls:
            return [], []

        # Choose processing mode based on URL count
        if len(urls) < BATCH_THRESHOLD:
            # Sequential mode for small batches
            return self.process_urls_sequential(urls, progress_callback)
        else:
            # Batch mode for large batches
            return self.process_urls_batch(urls, progress_callback)

    def get_processing_mode(self, url_count: int) -> str:
        """
        Determine which processing mode will be used.

        Args:
            url_count: Number of URLs to process

        Returns:
            Processing mode: 'sequential' or 'batch'
        """
        if url_count < BATCH_THRESHOLD:
            return 'sequential'
        else:
            return 'batch'

    def estimate_processing_time(self, url_count: int) -> Dict:
        """
        Estimate processing time based on URL count.

        Args:
            url_count: Number of URLs to process

        Returns:
            Dictionary with time estimates
        """
        mode = self.get_processing_mode(url_count)

        if mode == 'sequential':
            # Sequential: ~0.03s per request + API time (~1s)
            estimated_seconds = url_count * 1.03
        else:
            # Batch: Process 30 concurrent, ~1s per batch
            batches = (url_count // 30) + 1
            estimated_seconds = batches * 1.5

        minutes = int(estimated_seconds // 60)
        seconds = int(estimated_seconds % 60)

        return {
            'mode': mode,
            'estimated_seconds': estimated_seconds,
            'estimated_time': f"{minutes}m {seconds}s" if minutes > 0 else f"{seconds}s"
        }
