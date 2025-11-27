from fastapi import FastAPI 
import firebase_admin
from firebase_admin import credentials,firestore
from pydantic import BaseModel

cred = credentials.Certificate("config.json")
firebase_admin.initialize_app(cred)
db = firestore.client()

app = FastAPI()

@app.get("/usuarios")
def obtener_usuarios():
    usuarios_ref = db.collection("usuarios")
    documentos = usuarios_ref.stream()

    usuarios = []
    for doc in documentos:
        usuarios.append({
            "id": doc.id,
            **doc.to_dict()
        })

    return {"usuarios": usuarios}

@app.get("/cursos")
def obtener_cursos():
    cursos_ref = db.collection("cursos")
    documentos = cursos_ref.stream()

    cursos = []
    for doc in documentos:
        cursos.append({
            "id": doc.id,
            **doc.to_dict()
        })

    return {"cursos": cursos}

@app.get("/")
def root():
    return {"mensaje": "API funcionando correctamente"}

class Usuario(BaseModel):
    nombre:str
    apellido:str
    edad:int
    contraseña:str
    email:str

@app.post("/usuarios")
def subir_usuario(usuario:Usuario):
    db.collection("usuarios").add(usuario.dict())
    return "el usuario se subio con exito"

class Curso(BaseModel):
    nombre:str
    autor:str
    cantidad_de_horas:int
    
@app.post("/cursos")
def subir_curso(curso:Curso):
    db.collection("cursos").add(curso.dict())
    return "el curso se subio con exito"

class Register(BaseModel):
    email:str
    contraseña:str
    nombre:str
@app.post("/register")
def registro(register:Register):
    db.collection("usuarios").add(register.dict())
    return "Usuario Registrado"

class Login(BaseModel):
    email:str
    contraseña:str
    
@app.post("/login")
def ingresar(login:Login):
    usuario = db.collection("usuarios").where(filter=firestore.FieldFilter("email", "==", login.email)).limit(1)

    for u in usuario.stream():

        if login.contraseña != u.to_dict()["contraseña"]:
            return "La contraseña es incorrecta"
        
        return "Usuario logueado"
    
    return "No se encontro el usuario"