const API_URL = 'http://localhost:8000/api';

function switchTab(tabId) {
                document.querySelectorAll('.tab-content').forEach(tab => tab.classList.remove('active'));
                document.getElementById(tabId).classList.add('active');
                if(tabId === 'lista') carregarUsuarios();
        }

async function carregarUsuarios() {
        const lista = document.getElementById('user-list');
        lista.innerHTML = '<p class="lista-info">Carregando...</p>'

        try {
                const response = await fetch(`${API_URL}/lista_usuarios`);
                if (!response.ok) throw new Error('Falha na comunicação com a API');

                const usuarios = await response.json();
                console.log('Usuários carregados:', usuarios);

                if (usuarios.length === 0) {
                        lista.innerHTML = '<h2 class="lista-info">Nenhum usuário encontrado.</h2>'
                }
                lista.innerHTML = usuarios.map(user => {
                        return `
                                <div class="usuario">
                                        <div class="usuario-title">
                                                <h3>ID: ${user.id_usuario}</h3>
                                                <h3>User: ${user.nome_usuario}</h3>
                                        </div>
                                        <div class="usuario-info">
                                                <p>E-mail: ${user.email}</p>
                                                <p>Número: ${user.numero_celular}</p>
                                                <p>Senha: ${user.senha}</p>
                                        </div>
                                        <button class="delete-btn" onclick="deletarUsuario(${user.id_usuario})">Deletar</button>
                                </div>
                        `
                }).join('');

        } catch (error) {
        lista.innerHTML = `<div class="lista-info">Erro ao carregar dados. Verifique se o servidor Python (api.py) está rodando.</div>`;
        console.error(error);
        }
}

function arquivoParaBase64(file) {
        return new Promise((resolve, reject) => {
                const reader = new FileReader();
                reader.readAsDataURL(file);
                reader.onload = () => resolve(reader.result);
                reader.onerror = error => reject(error);
        });
}

async function cadastrarUsuario(event) {
        event.preventDefault();

        const dados = {
                nome_usuario: document.getElementsByName('nome_usuario')[0].value,
                email: document.getElementsByName('email')[0].value,
                numero_celular: document.getElementsByName('numero_celular')[0].value,
                senha: document.getElementsByName('senha')[0].value
        }
        
        try {
                const response = await fetch(`${API_URL}/usuarios`, {
                        method: 'POST',
                        headers: { 'content-type': 'application/json' },
                        body: JSON.stringify(dados)
                });
                
                if (response.ok) {
                        document.getElementById('form-adicionar').reset();
                        carregarUsuarios();
                        alert('Usuário cadastrado com sucesso!');
                } else {
                        const errorData = await response.json();
                        alert(`Erro: ${errorData.erro || 'Falha ao cadastrar'}`, false);
                }
        } catch (error) {
                alert('Erro de conexão. A API está rodando?', false);
        }
}

async function deletarUsuario(id_usuario) {

        if (!confirm('Tem certeza que deseja deletar este usuário?')) return;

        try {
                const response = await fetch(`${API_URL}/usuarios/${id_usuario}`, {
                        method: 'DELETE'
                });

                if (response.ok) {
                        carregarUsuarios();
                        alert('Usuário deletado com sucesso!');
                } else {
                        const errorData = await response.json();
                        alert(`Erro: ${errorData.erro || 'Falha ao deletar'}`);
                }
        } catch (error) {
                alert('Erro de conexão. A API está rodando?');
        }
}

carregarUsuarios();

