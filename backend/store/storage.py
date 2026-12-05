"""
Saves uploaded product photos on Cloudinary instead of the server's disk.

The free Render server has no permanent disk: files saved on it disappear
when it restarts. Cloudinary keeps the photos safe, and gives each one a
web address that works from anywhere.

This is used only on the live server (when CLOUDINARY_URL is set).
On your own computer, photos still go to the backend/media folder.
"""

import os

import cloudinary
import cloudinary.uploader
from django.core.files.storage import Storage
from django.utils.crypto import get_random_string
from django.utils.deconstruct import deconstructible


@deconstructible
class CloudinaryMediaStorage(Storage):

    def get_available_name(self, name, max_length=None):
        # Add a short random text so two photos never share a name
        base, ext = os.path.splitext(name)
        return f'{base}-{get_random_string(7)}{ext}'

    def _save(self, name, content):
        content.seek(0)
        public_id = os.path.splitext(name)[0]
        cloudinary.uploader.upload(
            content,
            public_id=public_id,
            overwrite=True,
            resource_type='image',
        )
        return name

    def exists(self, name):
        return False

    def delete(self, name):
        cloudinary.uploader.destroy(os.path.splitext(name)[0])

    def url(self, name):
        cloud_name = cloudinary.config().cloud_name
        return f'https://res.cloudinary.com/{cloud_name}/image/upload/{name}'

    def _open(self, name, mode='rb'):
        raise NotImplementedError('Photos live on Cloudinary and are not opened from disk.')