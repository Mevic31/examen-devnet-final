import subprocess
import socket
import time
import requests
from ping3 import ping
from urllib.parse import urlparse

class NetworkMonitor:
    """Classe pour effectuer les tests de monitoring réseau"""
    
    def __init__(self, timeout=5):
        self.timeout = timeout
    
    def ping_host(self, host):
        """
        Test de latence avec ping
        Retourne: (status, response_time_ms, error_message)
        """
        try:
            # Utiliser ping3 pour un test cross-platform
            response_time = ping(host, timeout=self.timeout)
            
            if response_time is not None:
                # Convertir en millisecondes
                response_time_ms = response_time * 1000
                return 'online', response_time_ms, None
            else:
                return 'offline', None, 'Host unreachable'
                
        except Exception as e:
            return 'error', None, str(e)
    
    def check_url(self, url):
        """
        Test de disponibilité d'une URL avec requête HTTP
        Retourne: (status, response_time_ms, error_message)
        """
        try:
            # S'assurer que l'URL a un schéma
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            
            start_time = time.time()
            response = requests.get(url, timeout=self.timeout)
            response_time = (time.time() - start_time) * 1000
            
            if response.status_code < 400:
                return 'online', response_time, None
            else:
                return 'offline', response_time, f'HTTP {response.status_code}'
                
        except requests.exceptions.Timeout:
            return 'offline', None, 'Request timeout'
        except requests.exceptions.ConnectionError:
            return 'offline', None, 'Connection error'
        except Exception as e:
            return 'error', None, str(e)
    
    def check_target(self, target):
        """
        Méthode principale pour vérifier une cible
        target: dictionnaire avec 'address' et 'target_type'
        """
        if target['target_type'] == 'ip':
            return self.ping_host(target['address'])
        elif target['target_type'] == 'url':
            return self.check_url(target['address'])
        else:
            return 'error', None, 'Invalid target type'
