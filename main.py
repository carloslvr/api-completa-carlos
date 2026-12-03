import logging

from fastapi import FastAPI, HTTPException, Path, Request, Response
from fastapi.responses import JSONResponse
from mysql.connector import Error as MySQLError

from database import executar_sql
from schemas import PetEntrada, TutorEntrada

app = FastAPI(title="API de Tutores e Pets")


@app.exception_handler(MySQLError)
def erro_de_banco(request: Request, exc: MySQLError):
    logging.getLogger("uvicorn.error").error("Erro no MySQL: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Não foi possível acessar o banco de dados."},
    )


def representar_tutor(tutor):
    return {
        "id": tutor["id"],
        "nome": tutor["nome"],
        "telefone": tutor["telefone"],
        "email": tutor["email"],
    }


def representar_pet(pet):
    return {
        "id": pet["id"],
        "nome": pet["nome"],
        "especie": pet["especie"],
        "raca": pet["raca"],
        "idade": pet["idade"],
        "tutor_id": pet["tutor_id"],
    }


@app.get("/listartutores")
def listar_tutores():
    sql = "SELECT id, nome, telefone, email FROM tutores ORDER BY id"
    tutores = executar_sql(sql)
    return {
        "dados": [representar_tutor(tutor) for tutor in tutores],
        "sintaxesql": {"sql": sql, "parametros": []},
    }


@app.get("/listarpets")
def listar_pets():
    sql = "SELECT id, nome, especie, raca, idade, tutor_id FROM pets ORDER BY id"
    pets = executar_sql(sql)
    return {
        "dados": [representar_pet(pet) for pet in pets],
        "sintaxesql": {"sql": sql, "parametros": []},
    }


@app.get("/consultartutor/{id}")
def consultar_tutor(id: int = Path(gt=0)):
    sql = "SELECT id, nome, telefone, email FROM tutores WHERE id = %s"
    parametros = (id,)
    tutores = executar_sql(sql, parametros)
    if not tutores:
        raise HTTPException(status_code=404, detail="Tutor não encontrado")
    return {
        "dados": representar_tutor(tutores[0]),
        "sintaxesql": {"sql": sql, "parametros": list(parametros)},
    }


@app.get("/consultarpet/{id}")
def consultar_pet(id: int = Path(gt=0)):
    sql = "SELECT id, nome, especie, raca, idade, tutor_id FROM pets WHERE id = %s"
    parametros = (id,)
    pets = executar_sql(sql, parametros)
    if not pets:
        raise HTTPException(status_code=404, detail="Pet não encontrado")
    return {
        "dados": representar_pet(pets[0]),
        "sintaxesql": {"sql": sql, "parametros": list(parametros)},
    }


@app.post("/criartutor", status_code=201)
def criar_tutor(tutor: TutorEntrada, response: Response):
    sql = "INSERT INTO tutores (nome, telefone, email) VALUES (%s, %s, %s)"
    parametros = (tutor.nome, tutor.telefone, tutor.email)
    resultado = executar_sql(sql, parametros, escrita=True)
    tutor_id = resultado["id_gerado"]
    response.headers["Location"] = f"/consultartutor/{tutor_id}"
    return {
        "dados": {
            "id": tutor_id,
            "nome": tutor.nome,
            "telefone": tutor.telefone,
            "email": tutor.email,
        },
        "didatica": {"sql": sql, "parametros": list(parametros)},
    }


@app.post("/criarpet", status_code=201)
def criar_pet(pet: PetEntrada, response: Response):
    sql_tutor = "SELECT id FROM tutores WHERE id = %s"
    parametros_tutor = (pet.tutor_id,)
    tutores = executar_sql(sql_tutor, parametros_tutor)
    if not tutores:
        raise HTTPException(status_code=404, detail="Tutor não encontrado")

    sql = """INSERT INTO pets (nome, especie, raca, idade, tutor_id)
             VALUES (%s, %s, %s, %s, %s)""".strip()
    parametros = (pet.nome, pet.especie, pet.raca, pet.idade, pet.tutor_id)
    resultado = executar_sql(sql, parametros, escrita=True)
    pet_id = resultado["id_gerado"]
    response.headers["Location"] = f"/consultarpet/{pet_id}"
    return {
        "dados": {
            "id": pet_id,
            "nome": pet.nome,
            "especie": pet.especie,
            "raca": pet.raca,
            "idade": pet.idade,
            "tutor_id": pet.tutor_id,
        },
        "didatica": {
            "operacoes": [
                {"sql": sql_tutor, "parametros": list(parametros_tutor)},
                {"sql": sql, "parametros": list(parametros)},
            ]
        },
    }


@app.put("/atualizatutor/{id}")
def atualiza_tutor(tutor: TutorEntrada, id: int = Path(gt=0)):
    sql_select = "SELECT id, nome, telefone, email FROM tutores WHERE id = %s"
    parametros_select = (id,)
    existentes = executar_sql(sql_select, parametros_select)
    if not existentes:
        raise HTTPException(status_code=404, detail="Tutor não encontrado")

    sql = "UPDATE tutores SET nome = %s, telefone = %s, email = %s WHERE id = %s"
    parametros = (tutor.nome, tutor.telefone, tutor.email, id)
    executar_sql(sql, parametros, escrita=True)
    atualizados = executar_sql(sql_select, parametros_select)
    return {
        "dados": representar_tutor(atualizados[0]),
        "didatica": {
            "operacoes": [
                {"sql": sql_select, "parametros": list(parametros_select)},
                {"sql": sql, "parametros": list(parametros)},
                {"sql": sql_select, "parametros": list(parametros_select)},
            ]
        },
    }


@app.put("/atualizapet/{id}")
def atualiza_pet(pet: PetEntrada, id: int = Path(gt=0)):
    sql_select = "SELECT id, nome, especie, raca, idade, tutor_id FROM pets WHERE id = %s"
    parametros_select = (id,)
    existentes = executar_sql(sql_select, parametros_select)
    if not existentes:
        raise HTTPException(status_code=404, detail="Pet não encontrado")

    sql_tutor = "SELECT id FROM tutores WHERE id = %s"
    parametros_tutor = (pet.tutor_id,)
    tutores = executar_sql(sql_tutor, parametros_tutor)
    if not tutores:
        raise HTTPException(status_code=404, detail="Tutor não encontrado")

    sql = """UPDATE pets
             SET nome = %s, especie = %s, raca = %s, idade = %s, tutor_id = %s
             WHERE id = %s""".strip()
    parametros = (pet.nome, pet.especie, pet.raca, pet.idade, pet.tutor_id, id)
    executar_sql(sql, parametros, escrita=True)
    atualizados = executar_sql(sql_select, parametros_select)
    return {
        "dados": representar_pet(atualizados[0]),
        "didatica": {
            "operacoes": [
                {"sql": sql_select, "parametros": list(parametros_select)},
                {"sql": sql_tutor, "parametros": list(parametros_tutor)},
                {"sql": sql, "parametros": list(parametros)},
                {"sql": sql_select, "parametros": list(parametros_select)},
            ]
        },
    }


@app.delete("/excluitutor/{id}")
def exclui_tutor(id: int = Path(gt=0)):
    sql = "DELETE FROM tutores WHERE id = %s"
    parametros = (id,)
    resultado = executar_sql(sql, parametros, escrita=True)
    if resultado["linhas_afetadas"] == 0:
        raise HTTPException(status_code=404, detail="Tutor não encontrado")
    return {
        "dados": {"id": id, "mensagem": "Tutor excluído"},
        "didatica": {"sql": sql, "parametros": list(parametros)},
    }


@app.delete("/excluipet/{id}")
def exclui_pet(id: int = Path(gt=0)):
    sql = "DELETE FROM pets WHERE id = %s"
    parametros = (id,)
    resultado = executar_sql(sql, parametros, escrita=True)
    if resultado["linhas_afetadas"] == 0:
        raise HTTPException(status_code=404, detail="Pet não encontrado")
    return {
        "dados": {"id": id, "mensagem": "Pet excluído"},
        "didatica": {"sql": sql, "parametros": list(parametros)},
    }
