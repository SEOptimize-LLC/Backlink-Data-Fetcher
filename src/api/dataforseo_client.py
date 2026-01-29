"""DataForSEO API client with rate limiting and retry logic."""

import time
import asyncio
from typing import List, Dict, Optional, Callable
from datetime import datetime
import requests
import aiohttp
from requests.auth import HTTPBasicAuth

from src.config.settings import (
    DATAFORSEO_API_ENDPOINT,
    DATAFORSEO_API_TIMEOUT,
    MAX_RETRIES,
    RETRY_DELAY,
    REQUEST_DELAY,
    MAX_CONCURRENT_REQUESTS,
    RATE_LIMIT_PER_MINUTE
)


class DataForSEOClient:
    """Client for DataForSEO Backlinks API with rate limiting."""

    def __init__(self, username: str, password: str):
        """
        Initialize the DataForSEO client.

        Args:
            username: DataForSEO API username
            password: DataForSEO API password
        """
        self.username = username
        self.password = password
        self.auth = HTTPBasicAuth(username, password)

    def get_backlinks_summary(self, url: str) -> Optional[Dict]:
        """
        Fetch backlinks summary for a single URL with retry logic.

        Args:
            url: Target URL to analyze

        Returns:
            Dictionary with backlink data, or None if request fails
        """
        payload = [{
            "target": url,
            "include_subdomains": False
        }]

        for attempt in range(MAX_RETRIES):
            try:
                response = requests.post(
                    DATAFORSEO_API_ENDPOINT,
                    json=payload,
                    auth=self.auth,
                    timeout=DATAFORSEO_API_TIMEOUT
                )

                # Check if request was successful
                if response.status_code == 200:
                    data = response.json()

                    # DataForSEO response structure
                    if data.get('status_code') == 20000:
                        tasks = data.get('tasks', [])
                        if tasks and len(tasks) > 0:
                            result = tasks[0].get('result', [])
                            if result and len(result) > 0:
                                return result[0]

                    # API returned error
                    error_msg = data.get('status_message', 'Unknown API error')
                    print(f"API Error for {url}: {error_msg}")
                    return None

                elif response.status_code == 429:
                    # Rate limit exceeded - wait and retry
                    wait_time = RETRY_DELAY * (2 ** attempt)
                    print(f"Rate limit hit for {url}. Waiting {wait_time}s...")
                    time.sleep(wait_time)
                    continue

                else:
                    # Other HTTP errors
                    print(f"HTTP {response.status_code} for {url}: {response.text}")
                    return None

            except requests.exceptions.Timeout:
                print(f"Timeout for {url} (attempt {attempt + 1}/{MAX_RETRIES})")
                if attempt < MAX_RETRIES - 1:
                    time.sleep(RETRY_DELAY * (attempt + 1))
                    continue
                return None

            except Exception as e:
                print(f"Error fetching {url}: {str(e)}")
                return None

        return None

    async def _fetch_url_async(
        self,
        session: aiohttp.ClientSession,
        url: str,
        semaphore: asyncio.Semaphore
    ) -> Dict:
        """
        Fetch backlinks for a single URL asynchronously.

        Args:
            session: aiohttp client session
            url: Target URL
            semaphore: Semaphore for concurrency control

        Returns:
            Dictionary with url and result/error
        """
        async with semaphore:
            payload = [{
                "target": url,
                "include_subdomains": False
            }]

            for attempt in range(MAX_RETRIES):
                try:
                    async with session.post(
                        DATAFORSEO_API_ENDPOINT,
                        json=payload,
                        auth=aiohttp.BasicAuth(self.username, self.password),
                        timeout=aiohttp.ClientTimeout(total=DATAFORSEO_API_TIMEOUT)
                    ) as response:
                        if response.status == 200:
                            data = await response.json()

                            if data.get('status_code') == 20000:
                                tasks = data.get('tasks', [])
                                if tasks and len(tasks) > 0:
                                    result = tasks[0].get('result', [])
                                    if result and len(result) > 0:
                                        return {
                                            'url': url,
                                            'result': result[0],
                                            'error': None
                                        }

                            error_msg = data.get('status_message', 'Unknown API error')
                            return {
                                'url': url,
                                'result': None,
                                'error': error_msg
                            }

                        elif response.status == 429:
                            wait_time = RETRY_DELAY * (2 ** attempt)
                            await asyncio.sleep(wait_time)
                            continue

                        else:
                            text = await response.text()
                            return {
                                'url': url,
                                'result': None,
                                'error': f"HTTP {response.status}: {text[:100]}"
                            }

                except asyncio.TimeoutError:
                    if attempt < MAX_RETRIES - 1:
                        await asyncio.sleep(RETRY_DELAY * (attempt + 1))
                        continue
                    return {
                        'url': url,
                        'result': None,
                        'error': 'Request timeout'
                    }

                except Exception as e:
                    return {
                        'url': url,
                        'result': None,
                        'error': str(e)
                    }

            return {
                'url': url,
                'result': None,
                'error': f'Failed after {MAX_RETRIES} retries'
            }

    async def batch_get_backlinks(
        self,
        urls: List[str],
        progress_callback: Optional[Callable] = None
    ) -> tuple:
        """
        Fetch backlinks for multiple URLs with rate limiting and concurrency control.

        Args:
            urls: List of URLs to process
            progress_callback: Optional callback function(current, total, message)

        Returns:
            Tuple of (results, errors)
        """
        results = []
        errors = []

        # Create semaphore for max concurrent requests
        semaphore = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)

        # Create rate limiter (simple token bucket)
        # Allow RATE_LIMIT_PER_MINUTE requests per minute
        rate_limiter_delay = 60.0 / RATE_LIMIT_PER_MINUTE

        async with aiohttp.ClientSession() as session:
            tasks = []

            for i, url in enumerate(urls):
                # Create task
                task = self._fetch_url_async(session, url, semaphore)
                tasks.append(task)

                # Add rate limiting delay
                if (i + 1) % MAX_CONCURRENT_REQUESTS == 0:
                    await asyncio.sleep(rate_limiter_delay * MAX_CONCURRENT_REQUESTS)

            # Process tasks and collect results
            completed = 0
            total = len(tasks)

            for coro in asyncio.as_completed(tasks):
                result_dict = await coro
                completed += 1

                if result_dict['result']:
                    results.append(result_dict['result'])
                else:
                    errors.append({
                        'url': result_dict['url'],
                        'error': result_dict['error'],
                        'timestamp': datetime.now().isoformat()
                    })

                # Update progress
                if progress_callback and completed % 10 == 0:
                    progress_callback(completed, total, f"Processed {completed}/{total} URLs")

            # Final progress update
            if progress_callback:
                progress_callback(total, total, f"Completed: {len(results)} successful, {len(errors)} failed")

        return results, errors
