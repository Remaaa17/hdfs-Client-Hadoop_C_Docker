import requests

class HDFSClient:
    def __init__(self, host, port=9870, user='root'):
        self.host = host
        self.port = port
        self.user = user
        self.base_url = f"http://{host}:{port}/webhdfs/v1"
    
    def list_directory(self, path):
        url = f"{self.base_url}{path}"
        params = {'op': 'LISTSTATUS', 'user.name': self.user}
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        return data.get('FileStatuses', {}).get('FileStatus', [])
    
    def get_file_info(self, path):
        url = f"{self.base_url}{path}"
        params = {'op': 'GETFILESTATUS', 'user.name': self.user}
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        return response.json().get('FileStatus', {})
    
    def create_directory(self, path):
        url = f"{self.base_url}{path}"
        params = {'op': 'MKDIRS', 'user.name': self.user}
        response = requests.put(url, params=params, timeout=10)
        response.raise_for_status()
        return response.json().get('boolean', False)
    
    def upload_file(self, local_path, hdfs_path, overwrite=True):
        url = f"{self.base_url}{hdfs_path}"
        params = {'op': 'CREATE', 'user.name': self.user, 'overwrite': str(overwrite).lower()}
        response = requests.put(url, params=params, allow_redirects=False, timeout=10)
        if response.status_code == 307:
            redirect_url = response.headers['Location']
            with open(local_path, 'rb') as file:
                upload_response = requests.put(redirect_url, data=file, timeout=300)
            upload_response.raise_for_status()
            return True
        else:
            response.raise_for_status()
            return False
    
    def download_file(self, hdfs_path, local_path):
        url = f"{self.base_url}{hdfs_path}"
        params = {'op': 'OPEN', 'user.name': self.user}
        response = requests.get(url, params=params, stream=True, timeout=10)
        response.raise_for_status()
        with open(local_path, 'wb') as file:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    file.write(chunk)
        return True
    
    def delete(self, path, recursive=False):
        url = f"{self.base_url}{path}"
        params = {'op': 'DELETE', 'user.name': self.user, 'recursive': str(recursive).lower()}
        response = requests.delete(url, params=params, timeout=10)
        response.raise_for_status()
        return response.json().get('boolean', False)
    
    def rename(self, source, destination):
        url = f"{self.base_url}{source}"
        params = {'op': 'RENAME', 'destination': destination, 'user.name': self.user}
        response = requests.put(url, params=params, timeout=10)
        response.raise_for_status()
        return response.json().get('boolean', False)
    
    def read_file(self, path, max_bytes=5000):
        url = f"{self.base_url}{path}"
        params = {'op': 'OPEN', 'user.name': self.user}
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        content = response.text
        if len(content) > max_bytes:
            content = content[:max_bytes]
        return content
