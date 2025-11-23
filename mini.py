import os
import json
from datetime import datetime
import hashlib

class MiniGit:
    def __init__(self):
        self.minigit_dir = ".minigit"
        self.commits_dir = os.path.join(self.minigit_dir, "commits")
        self.objects_dir = os.path.join(self.minigit_dir, "objects")
        self.staging_file = os.path.join(self.minigit_dir, "staging.json")
    
    def init(self):
        if os.path.exists(self.minigit_dir):
            print("Error: El repositorio ya está inicializado")
            return
        os.makedirs(self.commits_dir)
        os.makedirs(self.objects_dir)
        with open(self.staging_file, 'w') as f:
            json.dump([], f)
        print("Repositorio MiniGit inicializado")
    
    def add(self, archivo):
        if not os.path.exists(self.minigit_dir):
            print("Error: Repositorio no inicializado")
            return
        if not os.path.exists(archivo):
            print(f"Error: El archivo '{archivo}' no existe")
            return
        
        with open(self.staging_file, 'r') as f:
            staging = json.load(f)
        if archivo not in staging:
            staging.append(archivo)
        with open(self.staging_file, 'w') as f:
            json.dump(staging, f)
        print(f"Archivo '{archivo}' agregado")
    
    def commit(self, mensaje):
        if not os.path.exists(self.minigit_dir):
            print("Error: Repositorio no inicializado")
            return
        
        with open(self.staging_file, 'r') as f:
            staging = json.load(f)
        
        if not staging:
            print("Error: No hay archivos para commit")
            return
        
        commit_id = hashlib.md5(datetime.now().isoformat().encode()).hexdigest()[:8]
        commit_data = {
            "id": commit_id,
            "mensaje": mensaje,
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "archivos": {}
        }
        
        for archivo in staging:
            if os.path.exists(archivo):
                with open(archivo, 'r', encoding='utf-8') as f:
                    contenido = f.read()
                nombre_objeto = f"{os.path.basename(archivo)}_{commit_id}.txt"
                with open(os.path.join(self.objects_dir, nombre_objeto), 'w', encoding='utf-8') as f:
                    f.write(contenido)
                commit_data["archivos"][archivo] = nombre_objeto
        
        with open(os.path.join(self.commits_dir, f"{commit_id}.json"), 'w', encoding='utf-8') as f:
            json.dump(commit_data, f, indent=2, ensure_ascii=False)
        
        with open(self.staging_file, 'w') as f:
            json.dump([], f)
        
        print(f"Commit {commit_id} creado: {mensaje}")
    
    def restore(self, commit_id):
        if not os.path.exists(self.minigit_dir):
            print("Error: Repositorio no inicializado")
            return
        
        commit_file = os.path.join(self.commits_dir, f"{commit_id}.json")
        if not os.path.exists(commit_file):
            print(f"Error: Commit '{commit_id}' no existe")
            return
        
        with open(commit_file, 'r', encoding='utf-8') as f:
            commit_data = json.load(f)
        
        for archivo_original, nombre_objeto in commit_data['archivos'].items():
            ruta_objeto = os.path.join(self.objects_dir, nombre_objeto)
            if os.path.exists(ruta_objeto):
                with open(ruta_objeto, 'r', encoding='utf-8') as f:
                    contenido = f.read()
                with open(archivo_original, 'w', encoding='utf-8') as f:
                    f.write(contenido)
        
        print(f"Restaurado a commit {commit_id}")


if __name__ == "__main__":
    import sys
    mg = MiniGit()
    
    if len(sys.argv) < 2:
        print("Uso: python mini.py [init|add|commit|restore]")
    elif sys.argv[1] == "init":
        mg.init()
    elif sys.argv[1] == "add" and len(sys.argv) > 2:
        mg.add(sys.argv[2])
    elif sys.argv[1] == "commit" and len(sys.argv) > 2:
        mg.commit(" ".join(sys.argv[2:]))
    elif sys.argv[1] == "restore" and len(sys.argv) > 2:
        mg.restore(sys.argv[2])
    else:
        print("Error: Comando inválido o faltan argumentos")