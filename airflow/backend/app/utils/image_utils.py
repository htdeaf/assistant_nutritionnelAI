import os
import requests
import hashlib
from urllib.parse import urlparse
import logging

logger = logging.getLogger(__name__)

def download_image(image_url: str, static_images_dir: str, api_id: str = None) -> str:
    """
    Download an image from a URL and save it locally.
    Returns the local path relative to static/images directory.

    Args:
        image_url: The URL of the image to download
        static_images_dir: The directory to save images to
        api_id: Optional API ID to include in filename for better identification

    Returns:
        str: Local path relative to static/images (e.g., 'recipe_api123.jpg' or 'recipe_hash123.jpg')
    """
    if not image_url:
        return None

    try:
        # Create a filename - use api_id if provided, otherwise URL hash
        if api_id:
            # Clean api_id to be filesystem-safe
            safe_api_id = "".join(c for c in api_id if c.isalnum() or c in ('_', '-')).rstrip()
            if len(safe_api_id) > 20:  # Limit length
                safe_api_id = safe_api_id[:20]
            base_name = f"recipe_{safe_api_id}"
        else:
            # Fallback to URL hash
            url_hash = hashlib.md5(image_url.encode()).hexdigest()[:8]
            base_name = f"recipe_{url_hash}"

        # Get file extension from URL
        parsed_url = urlparse(image_url)
        path = parsed_url.path
        ext = os.path.splitext(path)[1].lower()
        if not ext:
            ext = '.jpg'  # default extension

        filename = f"{base_name}{ext}"
        local_path = os.path.join(static_images_dir, filename)

        # Download the image
        response = requests.get(image_url, timeout=15, stream=True)
        response.raise_for_status()

        # Save the image
        with open(local_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)

        # Verify file was created and has content
        if os.path.exists(local_path) and os.path.getsize(local_path) > 0:
            logger.info(f"✅ Successfully downloaded image: {filename} ({os.path.getsize(local_path)} bytes)")
            return filename  # Return relative path
        else:
            logger.error(f"❌ File not created or empty: {local_path}")
            return None

    except requests.exceptions.HTTPError as e:
        if response.status_code == 403:
            logger.error(f"❌ Access forbidden (token expired) for: {image_url}")
        else:
            logger.error(f"❌ HTTP error {response.status_code} for: {image_url}")
        return None
    except Exception as e:
        logger.error(f"❌ Failed to download image {image_url}: {e}")
        return None
    except Exception as e:
        print(f"Erreur téléchargement image {image_url}: {e}")  # Ajouté pour debug
        logger.error(f"Failed to download image {image_url}: {e}")
        return None

