from fastapi import FastAPI , HTTPException , Depends
from fastapi.security import HTTPBasic , HTTPBasicCredentials
from pydantic import BaseModel
from typing import Optional
import os
import secrets


class Tarefa(BaseModel):
    nome:str
    descricao:str

app= FastAPI()

meu_usuario = "user"
minha_senha ="senha"
security = HTTPBasic()

tarefas=[]


def autenticar(credentials:HTTPBasicCredentials=Depends(security)):
    is_user_correct  = secrets.compare_digest(credentials.username,meu_usuario)
    is_password_correct = secrets.compare_digest(credentials.password,minha_senha)
    if not (is_user_correct and is_password_correct):
        raise HTTPException(status_code=401,detail="user ou senha invalido",headers={"WWW-Authenticate":"BASIC"})


@app.get("/listar")
def listar(page:int=1,limit:int=1,nome_opcao:str="nome",credentials:HTTPBasicCredentials=Depends(autenticar)):
    if page<1 or limit<1:
        raise HTTPException(status_code=400,detail="Erro na quantidade de paginas ou limite de items")
    
    if not tarefas:
        raise HTTPException(status_code=400,detail="Nao ha tarefas cadastradas")
    
    if nome_opcao not in["nome","descricao"]:
        raise HTTPException(status_code=400,detail="Erro ao escolher tipo de ordenacao")
    
    if nome_opcao =="nome":
        tarefas_ordenas = sorted(tarefas,key=lambda x:x.nome)
    elif nome_opcao == "descricao":
        tarefas_ordenas = sorted(tarefas,key=lambda x:x.descricao)
    
    start = (page-1)*limit
    end = start+limit

    paginas_ordendas = [{"nome":tarefa.nome,"descricao":tarefa.descricao}for tarefa in tarefas_ordenas[start:end]]
    return{"page":page,"limit":limit,"total":len(tarefas),"tarefas":paginas_ordendas}


@app.post("/adicionar")
def adicionar_terafa(tarefa:Tarefa,credentials:HTTPBasicCredentials=Depends(autenticar)):
    for t in tarefas:
        if t.nome == tarefa.nome:
            raise HTTPException(status_code=400,detail="Erro tarefa ja cadastrada")
    
    tarefas.append(tarefa)
    return {"message":"Tarefa adicionada com sucesso"}


@app.delete("/deletar/{nome}")
def deletar(nome:str,credentials:HTTPBasicCredentials=Depends(autenticar)):
    for i, t in enumerate(tarefas):
        if t.nome == nome:
            del tarefas[i]
            return{"messge":"tarefa excluida com sucesso"}
    raise HTTPException(status_code=400,detail="Erro tarefa nao encontrada")
