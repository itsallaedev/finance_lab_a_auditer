import logging

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr, Field, constr
from starlette.exceptions import HTTPException as StarletteHTTPException
from html import escape

import depot
from auth import creer_jeton, verifier_mot_de_passe, exiger_role

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("finance_lab")

app = FastAPI(title="Finance Lab API", debug=False)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.exception_handler(Exception)
async def erreur_globale(request, exc: Exception):
    logger.exception("Erreur interne")
    return JSONResponse(status_code=500, content={"message": "Erreur interne du serveur"})


@app.exception_handler(StarletteHTTPException)
async def erreur_http(request, exc: StarletteHTTPException):
    return JSONResponse(status_code=exc.status_code, content={"message": exc.detail})


@app.exception_handler(RequestValidationError)
async def erreur_validation(request, exc: RequestValidationError):
    return JSONResponse(status_code=422, content={"message": "Données invalides"})


# ---------- Schémas ----------
class Connexion(BaseModel):
    login: constr(min_length=3, max_length=50)
    mot_de_passe: constr(min_length=3, max_length=100)


class Inscription(BaseModel):
    login: constr(min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_.-]+$")
    mot_de_passe: constr(min_length=8, max_length=100)


class ClientEntree(BaseModel):
    nom: constr(min_length=1, max_length=80)
    prenom: constr(min_length=1, max_length=80)
    email: EmailStr
    telephone: constr(max_length=20) = ""


class VirementEntree(BaseModel):
    source: int = Field(gt=0)
    destination: int = Field(gt=0)
    montant: float = Field(gt=0)


# ---------- Authentification ----------
@app.post("/login")
def login(donnees: Connexion):
    utilisateur = depot.trouver_utilisateur_par_login(donnees.login)
    if not utilisateur or not verifier_mot_de_passe(donnees.mot_de_passe, utilisateur["mot_de_passe"]):
        return JSONResponse(status_code=401, content={"message": "Identifiants incorrects"})
    jeton = creer_jeton(utilisateur["login"], utilisateur["role"])
    return {"jeton": jeton, "type": "bearer"}


@app.post("/inscription", status_code=201)
def inscription(donnees: Inscription):
    id_user = depot.creer_utilisateur(donnees.login, donnees.mot_de_passe, "lecteur")
    return {"id": id_user}


@app.get("/utilisateurs")
def utilisateurs(utilisateur=Depends(exiger_role("admin"))):
    return depot.lister_utilisateurs()


@app.get("/clients")
def clients(nom: str = None, utilisateur=Depends(exiger_role("lecteur"))):
    return depot.lister_clients(nom)


@app.get("/clients/{id_client}")
def un_client(id_client: int, utilisateur=Depends(exiger_role("lecteur"))):
    client = depot.trouver_client(id_client)
    if not client:
        return JSONResponse(status_code=404, content={"message": "Client introuvable"})
    return client


@app.get("/clients/{id_client}/fiche")
def fiche_client(id_client: int, utilisateur=Depends(exiger_role("lecteur"))):
    client = depot.trouver_client(id_client)
    if not client:
        return JSONResponse(status_code=404, content={"message": "Client introuvable"})
    return {
        "nom": escape(client["nom"]),
        "prenom": escape(client["prenom"]),
        "email": escape(client["email"]),
        "telephone": escape(client["telephone"] or ""),
    }


@app.post("/clients", status_code=201)
def creer_client(donnees: ClientEntree, utilisateur=Depends(exiger_role("gestionnaire"))):
    id_client = depot.creer_client(donnees.nom, donnees.prenom, donnees.email, donnees.telephone)
    return {"id": id_client}


@app.put("/clients/{id_client}")
def modifier_client(id_client: int, donnees: ClientEntree, utilisateur=Depends(exiger_role("gestionnaire"))):
    depot.modifier_client(id_client, donnees.nom, donnees.prenom, donnees.email, donnees.telephone)
    return {"message": "Client modifié"}


@app.delete("/clients/{id_client}", status_code=204)
def supprimer_client(id_client: int, utilisateur=Depends(exiger_role("admin"))):
    depot.supprimer_client(id_client)


@app.get("/comptes")
def comptes(utilisateur=Depends(exiger_role("lecteur"))):
    return depot.lister_comptes()


@app.get("/comptes/{id_compte}")
def un_compte(id_compte: int, utilisateur=Depends(exiger_role("lecteur"))):
    compte = depot.trouver_compte(id_compte)
    if not compte:
        return JSONResponse(status_code=404, content={"message": "Compte introuvable"})
    return compte


@app.get("/transactions")
def transactions(compte_id: int = None, utilisateur=Depends(exiger_role("lecteur"))):
    return depot.lister_transactions(compte_id)


@app.post("/virements", status_code=201)
def faire_virement(donnees: VirementEntree, utilisateur=Depends(exiger_role("gestionnaire"))):
    depot.virement(donnees.source, donnees.destination, donnees.montant)
    return {"message": "Virement effectué"}
