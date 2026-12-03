# API de Tutores e Pets

API desenvolvida em FastAPI com MySQL, seguindo a estrutura e o padrão didático da API de produtos fornecida como referência.

## Modelagem

- `tutores`: id, nome, telefone e email.
- `pets`: id, nome, especie, raca, idade e tutor_id.
- Um tutor pode estar relacionado a vários pets. Cada pet pertence a um tutor.
- Ao excluir um tutor, os pets vinculados também são excluídos (`ON DELETE CASCADE`).

## Instalação e execução

1. Instale as dependências: `pip install -r requirements.txt`.
2. Copie `.env.example` para `.env` e informe os dados de acesso ao MySQL.
3. Execute o arquivo `schema.sql` no MySQL para criar o banco e as tabelas.
4. Inicie a API na pasta do projeto: `uvicorn main:app --reload`.
5. Abra `http://127.0.0.1:8000/docs` para testar os endpoints.

## Endpoints

| Método | Caminho | Operação |
|---|---|---|
| GET | `/listartutores` | Lista tutores |
| GET | `/listarpets` | Lista pets |
| GET | `/consultartutor/{id}` | Consulta tutor por ID |
| GET | `/consultarpet/{id}` | Consulta pet por ID |
| POST | `/criartutor` | Cadastra tutor |
| POST | `/criarpet` | Cadastra pet |
| PUT | `/atualizatutor/{id}` | Atualiza tutor |
| PUT | `/atualizapet/{id}` | Atualiza pet |
| DELETE | `/excluitutor/{id}` | Exclui tutor e seus pets vinculados |
| DELETE | `/excluipet/{id}` | Exclui pet |

As consultas, atualizações e exclusões retornam HTTP 404 quando o registro não existe. Para cadastrar ou atualizar um pet, o `tutor_id` informado precisa existir.

## Exemplos de dados enviados

Tutor:

```json
{
  "nome": "Carlos Silva",
  "telefone": "47999999999",
  "email": "carlos@email.com"
}
```

Pet:

```json
{
  "nome": "Rex",
  "especie": "Cachorro",
  "raca": "Labrador",
  "idade": 3,
  "tutor_id": 1
}
```

Na atualização (`PUT`), envie todos os campos do respectivo cadastro, assim como no exemplo de criação.
