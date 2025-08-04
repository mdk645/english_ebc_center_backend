# import cloudinary.uploader

# def upload_to_cloudinary(file, folder='default_folder'):
#     try:
#         result = cloudinary.uploader.upload(file, folder=folder)
#         # result['secure_url'] contient l’URL HTTPS de l’image uploadée
#         print(f"Image uploaded to Cloudinary: {result.get('secure_url')}")
#         # Retourne l’URL sécurisée de l’image
#         return result.get('secure_url')
#     except Exception as e:
#         # Log l’erreur ici si tu veux
#         print(f"Error uploading to Cloudinary: {e}")
#         return None


# utils/file_handling.py


import logging
import os
import cloudinary.uploader
from django.core.exceptions import ValidationError

logger = logging.getLogger(__name__)

def validate_file_extension(file, allowed_extensions):
    if not file.name.lower().endswith(tuple(allowed_extensions)):
        raise ValidationError(f"Type de fichier non supporté. Formats acceptés: {', '.join(allowed_extensions)}")

def upload_to_cloudinary(file, folder='uploads', allowed_extensions=None, resource_type='auto'):

    try:
        if allowed_extensions:
            validate_file_extension(file, allowed_extensions)

        # Détection automatique du type de fichier
        extension = file.name.split('.')[-1].lower()
        resource_type = 'raw' if extension in ['pdf', 'docx', 'doc'] else 'image'

        result = cloudinary.uploader.upload(
            file,
            folder=folder,
            resource_type=resource_type,
            quality="auto",
            secure=True
        )
        logger.info(f"Fichier {file.name} uploadé avec succès vers {result.get('secure_url')}")
        return result.get('secure_url')
    except ValidationError as ve:
        logger.warning(f"Validation fichier échouée: {str(ve)}")
        raise
    except Exception as e:
        logger.error(f"Erreur d'upload vers Cloudinary: {str(e)}")
        raise



# import requests

# def upload_to_bunnycdn(file_obj, folder=''):
#     api_key ='44ea609c-6e31-4582-96fb-2e69145a2c1a0b5d73ca-cc0a-4dd5-854d-6eff6e44d99a'  # Remplacez par votre clé API BunnyCD
#     storage_zone = 'ebcfilesimages'

#     filename = file_obj
#     if folder:
#         filename = f"{folder}/{filename}"

#     upload_url = f"https://storage.bunnycdn.com/{storage_zone}/{filename}"

#     headers = {
#         "AccessKey": api_key,
#         "Content-Type": "application/octet-stream"
#     }

#     response = requests.put(upload_url, data=file_obj.read(), headers=headers)
#     print(f"Upload status: {response.status_code}")
#     print(f"Response content: {response.text}")

#     if response.status_code == 201:
#         cdn_url = f"https://{storage_zone}.b-cdn.net/{filename}"
#         return cdn_url
#     else:
#         raise Exception(f"Failed to upload file to BunnyCDN: {response.text}")



# from django.core.files.uploadedfile import InMemoryUploadedFile
# import requests

# def upload_to_bunnycdn(file_obj, folder=""):
#     # Configuration (à sécuriser via variables d'environnement)
#     API_KEY = '43d7fc77-cd73-4193-a6cf81aa53b1-8012-47a6'
#     STORAGE_ZONE = "ebcfilesimages"  # Nom exact de la Storage Zone

#     # 1. Gestion du fichier uploadé
#     if isinstance(file_obj, InMemoryUploadedFile):  # Cas Django
#         filename = file_obj.name  # Récupère le nom original du fichier
#         file_content = file_obj.read()  # Lit le contenu binaire
#     else:
#         raise ValueError("Type de fichier non supporté")

#     # 2. Upload vers BunnyCDN
#     upload_url = f"https://storage.bunnycdn.com/{STORAGE_ZONE}/{folder}/{filename}" if folder else f"https://storage.bunnycdn.com/{STORAGE_ZONE}/{filename}"
    
#     headers = {
#         "AccessKey": API_KEY,
#         "Content-Type": "application/octet-stream"  # Important pour les binaires
#     }

#     response = requests.put(upload_url, data=file_content, headers=headers)
    
#     if response.status_code == 201:
#         return f"https://{STORAGE_ZONE}.b-cdn.net/{filename}"
#     else:
#         raise Exception(f"Erreur {response.status_code}: {response.text}")




import os
import uuid
import re
import requests
from urllib.parse import quote
from django.core.files.uploadedfile import InMemoryUploadedFile

def sanitize_filename(filename):
    # Supprimer les caractères non alphanumériques sauf _.- et espaces
    name = re.sub(r'[^\w\s.-]', '', filename)
    # Remplacer les espaces par des underscores
    name = name.replace(' ', '_')
    # Ajouter un identifiant unique
    base, ext = os.path.splitext(name)
    unique_name = f"{base}_{uuid.uuid4().hex}{ext}"
    return quote(unique_name)

def upload_to_bunnycdn(file_obj, folder=""):
    API_KEY = '43d7fc77-cd73-4193-a6cf81aa53b1-8012-47a6'
    STORAGE_ZONE = "ebcfilesimages"
    PULL_ZONE_HOSTNAME = "ebcpull.b-cdn.net"

    if not isinstance(file_obj, InMemoryUploadedFile):
        raise ValueError("Type de fichier non supporté")

    sanitized_name = sanitize_filename(file_obj.name)
    upload_path = f"{folder}/{sanitized_name}" if folder else sanitized_name
    upload_url = f"https://storage.bunnycdn.com/{STORAGE_ZONE}/{upload_path}"

    file_content = file_obj.read()

    headers = {
        "AccessKey": API_KEY,
        "Content-Type": "application/octet-stream"
    }

    response = requests.put(upload_url, data=file_content, headers=headers)

    if response.status_code == 201:
        return f"https://{PULL_ZONE_HOSTNAME}/{upload_path}"
    else:
        raise Exception(f"Erreur {response.status_code} lors de l'upload: {response.text}")

    
# def delete_from_bunnycdn(file_url):
#     try:
#         API_KEY = '43d7fc77-cd73-4193-a6cf81aa53b1-8012-47a6' 
#         STORAGE_ZONE = "ebcfilesimages"
#         PULL_ZONE_HOSTNAME = "ebcpull.b-cdn.net"

#         # Nettoyage de l’URL
#         file_url = file_url.strip().replace(';', '')

#         if PULL_ZONE_HOSTNAME not in file_url:
#             raise ValueError("URL BunnyCDN invalide")

#         # Extraction du chemin à supprimer
#         file_path = file_url.split(f"{PULL_ZONE_HOSTNAME}/")[1]
#         delete_url = f"https://storage.bunnycdn.com/{STORAGE_ZONE}/{file_path}"

#         headers = {"AccessKey": API_KEY}
#         response = requests.delete(delete_url, headers=headers)

#         if response.status_code != 200:
#             raise Exception(f"Échec suppression: {response.status_code} → {response.text}")

#     except Exception as e:
#         raise Exception(f"Erreur suppression fichier: {str(e)}")
