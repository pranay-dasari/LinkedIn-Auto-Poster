"""
Client for LinkedIn API operations like posting, token refresh, and media handling.

This module provides:
- LinkedInClient class for all LinkedIn API interactions
- Token refresh and management
- Media asset upload functionality
- Post creation and publishing
- Comprehensive error handling and retry logic
"""

import json
import logging
from typing import Dict, Optional
try:
    from .api_client import APIClient
    from .config import (
        LinkedInConfig, LINKEDIN_TOKEN_URL, LINKEDIN_UGC_URL, 
        LINKEDIN_ASSETS_URL, UPLOAD_TIMEOUT
    )
    from .exceptions import LinkedInAPIError
    from .formats import format_bold_italic_text
except ImportError:
    from api_client import APIClient
    from config import (
        LinkedInConfig, LINKEDIN_TOKEN_URL, LINKEDIN_UGC_URL, 
        LINKEDIN_ASSETS_URL, UPLOAD_TIMEOUT
    )
    from exceptions import LinkedInAPIError
    from formats import format_bold_italic_text

logger = logging.getLogger(__name__)


class LinkedInClient(APIClient):
    """LinkedIn API client with token management"""
    
    def __init__(self, config: LinkedInConfig):
        self.config = config
    
    def refresh_access_token(self) -> bool:
        """
        Refresh LinkedIn access token using refresh token
        
        Returns:
            True if refresh successful, False otherwise
        """
        if not self.config.refresh_token:
            logger.error("No refresh token available for token refresh")
            return False
        
        token_data = {
            'grant_type': 'refresh_token',
            'refresh_token': self.config.refresh_token,
            'client_id': self.config.client_id,
            'client_secret': self.config.client_secret
        }
        
        try:
            response = self.make_request('POST', LINKEDIN_TOKEN_URL, data=token_data)
            
            if response.status_code == 200:
                tokens = response.json()
                new_access_token = tokens.get('access_token')
                new_refresh_token = tokens.get('refresh_token', self.config.refresh_token)
                
                self.config.update_tokens(new_access_token, new_refresh_token)
                logger.info("Access token refreshed successfully")
                return True
            else:
                logger.error(f"Token refresh failed: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Token refresh error: {e}")
            return False
    
    def upload_media_asset(self, image_path: str) -> Optional[str]:
        """
        Upload media asset to LinkedIn from local file
        
        Args:
            image_path: Local path to image file
            
        Returns:
            Media URN if successful, None otherwise
        """
        if not image_path:
            return None
        
        try:
            # Import image utilities
            try:
                from .image_utils import validate_image_file
            except ImportError:
                from image_utils import validate_image_file
            
            # Validate image file
            if not validate_image_file(image_path):
                logger.error(f"Invalid image file: {image_path}")
                return None
            
            # Read local image file
            with open(image_path, 'rb') as img_file:
                image_data = img_file.read()
            
            logger.info(f"📁 Reading local image: {image_path} ({len(image_data)} bytes)")
            
            # Register upload
            register_data = {
                'registerUploadRequest': {
                    'recipes': ['urn:li:digitalmediaRecipe:feedshare-image'],
                    'owner': self.config.person_id,
                    'serviceRelationships': [{
                        'relationshipType': 'OWNER',
                        'identifier': 'urn:li:userGeneratedContent'
                    }]
                }
            }
            
            headers = {
                'Authorization': f'Bearer {self.config.access_token}',
                'X-Restli-Protocol-Version': '2.0.0',
                'Content-Type': 'application/json'
            }
            
            register_response = self.make_request(
                'POST', LINKEDIN_ASSETS_URL, headers=headers, json_data=register_data
            )
            register_response.raise_for_status()
            
            upload_data = register_response.json()
            upload_info = upload_data.get('value', {}).get('uploadMechanism', {}).get(
                'com.linkedin.digitalmedia.uploading.MediaUploadHttpRequest'
            )
            asset_urn = upload_data.get('value', {}).get('asset')
            
            if not upload_info or not asset_urn:
                logger.error("Failed to get upload URL or asset URN")
                return None
            
            # Upload image
            upload_url = upload_info.get('uploadUrl')
            upload_headers = upload_info.get('headers', {})
            
            upload_response = self.make_request(
                'POST', upload_url, headers=upload_headers, data=image_data
            )
            upload_response.raise_for_status()
            
            logger.info(f"🖼️ Media uploaded successfully: {asset_urn}")
            return asset_urn
            
        except Exception as e:
            logger.error(f"Media upload failed: {e}")
            return None
    
    def post_content(self, post_data: Dict, max_retries: int = 2) -> Optional[str]:
        """
        Post content to LinkedIn with retry logic
        
        Args:
            post_data: Post data dictionary
            max_retries: Maximum retry attempts
            
        Returns:
            Post URN if successful, None otherwise
        """
        
        for attempt in range(max_retries):
            try:
                result = self._attempt_post(post_data)
                if result:
                    return result
                    
            except LinkedInAPIError as e:
                if "401" in str(e) and attempt == 0 and self.config.refresh_token:
                    logger.info("Access token expired, attempting refresh...")
                    if self.refresh_access_token():
                        logger.info("Token refreshed, retrying post...")
                        continue
                    else:
                        logger.error("Token refresh failed")
                        break
                else:
                    logger.error(f"LinkedIn API error: {e}")
                    break
            
            except Exception as e:
                logger.error(f"Unexpected error during post attempt {attempt + 1}: {e}")
                if attempt < max_retries - 1:
                    import time
                    time.sleep(5)  # Brief delay before retry
        
        return None
    
    def _attempt_post(self, post_data: Dict) -> Optional[str]:
        """
        Single attempt to post to LinkedIn
        
        Args:
            post_data: Post data dictionary
            
        Returns:
            Post URN if successful, None otherwise
        """
        formatted_content = self._format_post_content(post_data)
        
        media_urn = None
        if post_data.get('image_path'):
            media_urn = self.upload_media_asset(post_data['image_path'])
        
        linkedin_post_data = {
            'author': self.config.person_id,
            'lifecycleState': 'PUBLISHED',
            'specificContent': {
                'com.linkedin.ugc.ShareContent': {
                    'shareCommentary': {'text': formatted_content},
                    'shareMediaCategory': 'IMAGE' if media_urn else 'NONE',
                    'media': []
                }
            },
            'visibility': {
                'com.linkedin.ugc.MemberNetworkVisibility': 'PUBLIC'
            }
        }
        
        if media_urn:
            linkedin_post_data['specificContent']['com.linkedin.ugc.ShareContent']['media'] = [{
                'status': 'READY',
                'description': {'text': post_data.get('heading', 'Image Post')},
                'media': media_urn,
                'title': {'text': post_data.get('heading', 'Image Post')}
            }]
        
        headers = {
            'Authorization': f'Bearer {self.config.access_token}',
            'X-Restli-Protocol-Version': '2.0.0',
            'Content-Type': 'application/json'
        }
        
        response = self.make_request(
            'POST', LINKEDIN_UGC_URL, headers=headers, json_data=linkedin_post_data
        )
        
        if response.status_code in [201]:  # UGC create returns 201
            post_urn = response.headers.get('x-restli-id', '')
            logger.info(f":::::::::::Post published successfully::::::::::")
            
            # Comment functionality removed for simplification
            
            return post_urn
        else:
            error_msg = f"Post failed: {response.status_code} - {response.text}"
            logger.error(error_msg)
            raise LinkedInAPIError(error_msg)
    
    def _format_post_content(self, post_data: Dict) -> str:
        """
        Format post content with styling and timestamp
        
        Args:
            post_data: Post data dictionary
            
        Returns:
            Formatted post content string
        """
        heading = post_data.get('heading', '') or ''
        raw_text = post_data.get('raw_text', '') or ''
        hashtags = post_data.get('hashtags', []) or []
        
        # Ensure heading is not None before formatting
        formatted_heading = f"💡 {format_bold_italic_text(heading)}" if heading else ''
        
        content_parts = [formatted_heading, raw_text]
        if hashtags:
            content_parts.append(' '.join(hashtags))
        
        return '\n\n'.join(filter(None, content_parts))
    
    # Comment functionality has been completely removed for simplification
    # Focus on core posting functionality only
    
