import sqlite3
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

NOME_BANCO = 'reliquias_vt.db'

def configurar_banco():
        conexao = sqlite3.connect(NOME_BANCO)
        cursor = conexao.cursor()
        
        cursor.executescript('''
                PRAGMA foreign_keys = ON;

                CREATE TABLE IF NOT EXISTS "tenis" (
                "id_tenis" INTEGER PRIMARY KEY AUTOINCREMENT,
                "nome" TEXT NOT NULL,
                "preco" DECIMAL NOT NULL,
                "marca" TEXT NOT NULL,
                "tamanho" INTEGER NOT NULL,
                "cor_dominante" TEXT NOT NULL
                );

                CREATE UNIQUE INDEX IF NOT EXISTS "nome_tenis_UNIQUE" ON "tenis" ("nome" ASC);

                CREATE TABLE IF NOT EXISTS "usuario" (
                "id_usuario" INTEGER PRIMARY KEY AUTOINCREMENT,
                "nome_usuario" TEXT NOT NULL,
                "email" TEXT NOT NULL,
                "numero_celular" INTEGER,
                "senha" TEXT NOT NULL
                );

                CREATE UNIQUE INDEX IF NOT EXISTS "nome_usuario_UNIQUE" ON "usuario" ("nome_usuario" ASC);

                CREATE UNIQUE INDEX IF NOT EXISTS "email_UNIQUE" ON "usuario" ("email" ASC);

                CREATE UNIQUE INDEX IF NOT EXISTS "numero_celular_UNIQUE" ON "usuario" ("numero_celular" ASC);

                CREATE TABLE IF NOT EXISTS "carrinho" (
                "id_carrinho" INTEGER PRIMARY KEY AUTOINCREMENT,
                "id_usuario" INTEGER NOT NULL,
                "preco_total" DECIMAL NOT NULL,
                "endereco" TEXT NOT NULL,
                "metodo_pagamento" TEXT NOT NULL,
                CONSTRAINT "fk_id_usuario"
                FOREIGN KEY ("id_usuario")
                REFERENCES "usuario" ("id_usuario")
                ON DELETE CASCADE
                ON UPDATE CASCADE
                );

                CREATE INDEX IF NOT EXISTS "id_usuario_idx" ON "carrinho" ("id_usuario" ASC);

                CREATE TABLE IF NOT EXISTS "produtos_carrinho" (
                "id_produtos_carrinho" INTEGER PRIMARY KEY AUTOINCREMENT,
                "id_carrinho" INTEGER NOT NULL,
                "id_tenis" INTEGER NOT NULL,
                "quantidade" INTEGER NOT NULL,
                CONSTRAINT "fk_id_carrinho"
                FOREIGN KEY ("id_carrinho")
                REFERENCES "carrinho" ("id_carrinho")
                ON DELETE CASCADE
                ON UPDATE CASCADE,
                CONSTRAINT "fk_id_tenis"
                FOREIGN KEY ("id_tenis")
                REFERENCES "tenis" ("id_tenis")
                ON DELETE CASCADE
                ON UPDATE CASCADE
                );

                CREATE INDEX IF NOT EXISTS "id_tenis1_idx" ON "produtos_carrinho" ("id_tenis" ASC);
                CREATE INDEX IF NOT EXISTS "id_carrinho1_idx" ON "produtos_carrinho" ("id_carrinho" ASC);
                
        ''')

        conexao.commit()
        print('Banco de dados criado e populado com sucesso.')

        conexao.close()

class ReliquiasVtAPI(BaseHTTPRequestHandler):
        def do_GET(self):
                if self.path == '/api/lista_usuarios':
                        self.send_response(200)
                        self.send_header('Content-Type', 'application/json')
                        self.send_header('Access-Control-Allow-Origin', '*')
                        self.end_headers()

                        conexao = sqlite3.connect("reliquias_vt.db")
                        conexao.row_factory = sqlite3.Row
                        cursor = conexao.cursor()
                        cursor.execute('SELECT * FROM usuario')

                        usuarios = [dict(linha) for linha in cursor.fetchall()]

                        conexao.close()
                        self.wfile.write(json.dumps(usuarios).encode('utf-8'))

                else:
                        self.send_response(404)
                        self.send_header('Content-Type', 'application/json')
                        self.end_headers()
                        self.wfile.write(json.dumps({"erro": "Rota não encontrada"}).encode('utf-8'))

        def do_POST(self):
                if self.path == '/api/usuarios':
                        content_length = int(self.headers['Content-Length'])
                        post_data = self.rfile.read(content_length)
                        dados = json.loads(post_data.decode('utf-8'))

                        conexao = sqlite3.connect(NOME_BANCO)
                        cursor = conexao.cursor()
                        try:
                                cursor.execute('''
                                        INSERT INTO usuario (nome_usuario, email, numero_celular, senha)
                                        VALUES (?, ?, ?, ?)
                                ''', (dados['nome_usuario'], dados['email'], dados['numero_celular'], dados['senha']))
                                conexao.commit()

                                self.send_response(201)
                                self.send_header('Content-type', 'application/json')
                                self.send_header('Access-Control-Allow-Origin', '*')
                                self.end_headers()
                                self.wfile.write(json.dumps({"mensagem": "Usuário cadastrado"}).encode('utf-8'))
                        except sqlite3.IntegrityError:
                                self.send_response(400)
                                self.send_header('Content-type', 'application/json')
                                self.send_header('Access-Control-Allow-Origin', '*')
                                self.end_headers()
                                self.wfile.write(json.dumps({"erro": "E-mail já cadastrado"}).encode('utf-8'))
                        finally:
                                conexao.close()

        def do_DELETE(self):
                if self.path.startswith('/api/usuarios/'):

                        try:
                                id_usuario = int(self.path.split('/')[-1])

                                conexao = sqlite3.connect(NOME_BANCO)
                                cursor = conexao.cursor()

                                cursor.execute(
                                        'DELETE FROM usuario WHERE id_usuario = ?',
                                        (id_usuario,)
                                )

                                conexao.commit()

                                if cursor.rowcount == 0:
                                        self.send_response(404)
                                        resposta = {"erro": "Usuário não encontrado"}
                                else:
                                        self.send_response(200)
                                        resposta = {"mensagem": "Usuário deletado"}

                                self.send_header('Content-Type', 'application/json')
                                self.send_header('Access-Control-Allow-Origin', '*')
                                self.end_headers()

                                self.wfile.write(
                                        json.dumps(resposta).encode('utf-8')
                                )

                        except Exception as e:

                                self.send_response(500)
                                self.send_header('Content-Type', 'application/json')
                                self.send_header('Access-Control-Allow-Origin', '*')
                                self.end_headers()

                                self.wfile.write(
                                        json.dumps({"erro": str(e)}).encode('utf-8')
                                )

                        finally:
                                conexao.close()

        def do_OPTIONS(self):
                self.send_response(200)
                self.send_header('Access-Control-Allow-Origin', '*')
                self.send_header('Access-Control-Allow-Methods', 'GET, POST, DELETE, OPTIONS')
                self.send_header('Access-Control-Allow-Headers', 'Content-Type')
                self.end_headers()

def iniciar_servidor(porta=8000):
        configurar_banco()
        endereco = ('', porta)
        servidor = HTTPServer(endereco, ReliquiasVtAPI)
        print(f'Servidor rodando na porta {porta} com SQLite.')
        print(f'Teste os dados em: http://localhost:{porta}/api/lista_usuarios')

        try:
                servidor.serve_forever()
        except KeyboardInterrupt:
                pass

        servidor.server_close()
        print('\nServidor encerrado.')

if __name__ == '__main__':
        iniciar_servidor()