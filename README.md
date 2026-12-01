# MangeFlix — Backend (Aplicações Web)

Backend da atividade somativa **MangeFlix** da disciplina de Aplicações Web,
desenvolvido em **Django REST Framework**. Fornece a API que o frontend em
Vue.js (repositório [`mangeflix-web-frontend`](https://github.com/LANDOSOUZA/mangeflix-web-frontend))
consome.

## Funcionalidades

- Cadastro e login de usuários (autenticação via JWT)
- Catálogo de filmes consumido do JSON do professor: https://raw.githubusercontent.com/danielvieira95/DESM-2/master/filmes.json (nome, imagem, duração, ano de lançamento e nota)
- Lista de favoritos por usuário (adicionar, listar e remover)

## Rotas da API

| Método | Endpoint | Descrição | Autenticação |
|---|---|---|---|
| POST | `/api/cadastro/` | Cria um novo usuário | Não |
| POST | `/api/login/` | Autentica e retorna tokens JWT (`access`/`refresh`) | Não |
| POST | `/api/login/refresh/` | Renova o `access` token | Não |
| GET | `/api/filmes/` | Lista o catálogo de filmes | Sim |
| GET | `/api/filmes/{id}/` | Detalhe de um filme | Sim |
| GET | `/api/favoritos/` | Lista os favoritos do usuário autenticado | Sim |
| POST | `/api/favoritos/` | Adiciona um filme aos favoritos (`{"filme": <id>}`) | Sim |
| DELETE | `/api/favoritos/{id}/` | Remove um favorito do próprio usuário | Sim |

Autenticação: enviar o header `Authorization: Bearer <access_token>` obtido
no login.

## Como rodar localmente

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py importar_filmes   # baixa os filmes do JSON do professor
python manage.py createsuperuser   # opcional, para usar o /admin/

python manage.py runserver
```

A API sobe em `http://127.0.0.1:8000/api/`.

## Testes automatizados

```bash
python manage.py test
```

## Variáveis de ambiente (produção)

| Variável | Para quê serve |
|---|---|
| `DJANGO_SECRET_KEY` | Chave secreta do Django (nunca deixar a chave padrão em produção) |
| `DJANGO_DEBUG` | `False` em produção |
| `DJANGO_ALLOWED_HOSTS` | Lista de hosts/IPs permitidos, separados por vírgula |
| `FILMES_URL` | Endereço do JSON de filmes (padrão: o JSON do professor) |

## Catálogo de filmes

O `GET /api/filmes/` sincroniza o banco com o JSON do professor (no máximo a
cada 5 minutos): cria e atualiza os filmes pelo nome e remove os que saíram da
lista. Os filmes ficam no banco porque os favoritos apontam para o id do
filme. Se o endereço estiver fora do ar, a API continua servindo o que já está
no banco. Para importar na hora: `python manage.py importar_filmes`.

## Estrutura do projeto

```
mangeflixweb/   # configurações (settings, urls)
usuarios/       # cadastro de usuários
filmes/         # catálogo de filmes e favoritos
```

## Publicação (AWS Lightsail)

API publicada em **http://54.232.145.168/api/** (gunicorn na porta 8000 atrás do
nginx), junto com o frontend: https://github.com/LANDOSOUZA/mangeflix-web-frontend.
Segredos por variável de ambiente (`DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`,
`DJANGO_ALLOWED_HOSTS`), fora do repositório.
