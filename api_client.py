"""
Base client for making HTTP requests with retries and error handling.

This module provides:
- APIClient class with exponential backoff retry logic
- Standardized error handling for HTTP requests
- Configurable timeouts and retry attempts
- Support for various HTTP methods and data formats
"""

import time
import logging
from typing import Dict, Optional
import requests
try:
    from .config import REQUEST_TIMEOUT, MAX_RETRIES, RETRY_DELAY
except ImportError:
    from config import REQUEST_TIMEOUT, MAX_RETRIES, RETRY_DELAY

logger = logging.getLogger(__name__)


class APIClient:
    """Base API client with retry logic and error handling"""
    
    @staticmethod
    def make_request(
        method: str,
        url: str,
        headers: Optional[Dict] = None,
        data: Optional[Dict] = None,
        json_data: Optional[Dict] = None,
        params: Optional[Dict] = None,
        timeout: int = REQUEST_TIMEOUT,
        max_retries: int = MAX_RETRIES
    ) -> requests.Response:
        """
        Make HTTP request with retry logic and exponential backoff
        
        Args:
            method: HTTP method (GET, POST, etc.)
            url: Target URL
            headers: Optional request headers
            data: Optional form data
            json_data: Optional JSON data
            params: Optional URL parameters
            timeout: Request timeout in seconds
            max_retries: Maximum number of retry attempts
            
        Returns:
            requests.Response object
            
        Raises:
            requests.exceptions.RequestException: If all retries fail
        """
        
        for attempt in range(max_retries):
            try:
                response = requests.request(
                    method=method,
                    url=url,
                    headers=headers,
                    data=data,
                    json=json_data,
                    params=params,
                    timeout=timeout
                )
                
                # Don't retry on client errors (4xx), only server errors (5xx)
                if response.status_code < 500:
                    return response
                    
                logger.warning(
                    f"Server error {response.status_code} on attempt {attempt + 1}/{max_retries}"
                )
                
            except requests.exceptions.RequestException as e:
                logger.warning(f"Request failed on attempt {attempt + 1}/{max_retries}: {e}")
                
                if attempt == max_retries - 1:
                    raise
            
            # Exponential backoff before retry
            if attempt < max_retries - 1:
                sleep_time = RETRY_DELAY * (2 ** attempt)
                logger.info(f"Retrying in {sleep_time} seconds...")
                time.sleep(sleep_time)
        
        raise requests.exceptions.RequestException("Max retries exceeded")