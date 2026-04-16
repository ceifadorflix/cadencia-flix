import os

from flask import Flask, request, redirect, make_response

app = Flask(__name__)

usuarios = {}

filmes = [
    {
        "id": 1,
        "titulo": "Vingadores: Ultimato",
        "capa_url": "https://image.tmdb.org/t/p/w500/or06FN3Dka5tukK1e9sl16pB3iy.jpg",
        "desc": "Os heróis se reúnem pra desfazer o estalo do Thanos",
        "video": "https://www.youtube.com/embed/TcMBFSGVi1c",
        "tipo": "filme",
        "categoria": "Ação"
    },
    {
        "id": 2,
        "titulo": "Homem-Aranha: Sem Volta",
        "capa_url": "https://image.tmdb.org/t/p/w500/1g0dhYtq4irTY1GPXvft6k4YLjm.jpg",
        "desc": "Peter Parker abre o multiverso sem querer",
        "video": "https://www.youtube.com/embed/JfVOs4VSpmA",
        "tipo": "filme",
        "categoria": "Ação"
    },
    {
        "id": 3,
        "titulo": "Top Gun: Maverick",
        "capa_url": "https://image.tmdb.org/t/p/w500/62HCnUTziyW8LjLgiqnrXusVKQX.jpg",
        "desc": "Maverick volta pra treinar a nova geração de pilotos",
        "video": "https://www.youtube.com/embed/qSqVVswa420",
        "tipo": "filme",
        "categoria": "Ação"
    },
    {
        "id": 4,
        "titulo": "Avatar 2: O Caminho da Água",
        "capa_url": "https://image.tmdb.org/t/p/w500/t6HIqrRAclMCA60NsSmeqe9RmNV.jpg",
        "desc": "Jake Sully protege sua família em Pandora",
        "video": "https://www.youtube.com/embed/d9MyW72ELq0",
        "tipo": "filme",
        "categoria": "Ficção"
    },
    {
        "id": 5,
        "titulo": "Pantera Negra: Wakanda",
        "capa_url": "https://image.tmdb.org/t/p/w500/sv1xJUazGX9O8JYxdKDV4tK5OzH.jpg",
        "desc": "Wakanda luta pra proteger seu legado",
        "video": "https://www.youtube.com/embed/_Z3QKkl1WyM",
        "tipo": "filme",
        "categoria": "Ação"
    },
    {
        "id": 6,
        "titulo": "Batman",
        "capa_url": "https://image.tmdb.org/t/p/w500/74xTEgt7R36Fpooo50r9T25onhq.jpg",
        "desc": "Batman caça o Charada em Gotham",
        "video": "https://www.youtube.com/embed/mqqft2x_Aa4",
        "tipo": "filme",
        "categoria": "Suspense"
    }
]

subcategorias = {
    "filme": ["Ação", "Comédia", "Terror", "Ficção"],
    "serie": ["Drama", "Comédia", "Suspense", "Documentário"],
    "anime": ["Shounen", "Isekai", "Slice of Life", "Mecha"],
    "infantil": ["Musical", "Aventura", "Educativo", "Desenho"]
}

def get_usuario():
    nome = request.cookies.get('usuario')
    if nome and nome not in usuarios:
        usuarios[nome] = {"favoritos": []}
    return nome

@app.route("/")
def home():
    usuario_logado = get_usuario()
    busca = request.args.get('busca', '').lower()
    tipo_ativo = request.args.get('tipo', 'home')
    cat_ativa = request.args.get('cat', '')

    filmes_filtrados = filmes

    if tipo_ativo == 'favoritos':
        if usuario_logado:
            ids_fav = usuarios[usuario_logado]["favoritos"]
            filmes_filtrados = [f for f in filmes if f['id'] in ids_fav]
        else:
            filmes_filtrados = []
    elif tipo_ativo!= 'home':
        filmes_filtrados = [f for f in filmes_filtrados if f['tipo'] == tipo_ativo]
        if cat_ativa:
            filmes_filtrados = [f for f in filmes_filtrados if f['categoria'] == cat_ativa]

    if busca:
        filmes_filtrados = [f for f in filmes_filtrados if busca in f['titulo'].lower()]

    html_filmes = ""
    for filme in filmes_filtrados:
        cor_borda = "#00BFFF" if filme['tipo'] == 'infantil' else "#e50914"
        eh_favorito = usuario_logado and filme['id'] in usuarios[usuario_logado]["favoritos"]
        icone_fav = "❤️" if eh_favorito else "🤍"
        acao_fav = "remover" if eh_favorito else "add"

        botao_fav = ""
        if usuario_logado:
            botao_fav = f'''<a href="/favoritar/{filme['id']}/{acao_fav}" style='position:absolute; top:5px; right:5px; font-size:20px; text-decoration:none; background:rgba(0,0,0,0.5); border-radius:50%; padding:5px;'>{icone_fav}</a>'''

        html_filmes += f'''
        <div style='position:relative; background:#222; width:150px; height:260px; margin:10px; display:inline-block; border:2px solid {cor_borda}; border-radius:4px; overflow:hidden;'>
            {botao_fav}
            <a href="/filme/{filme['id']}" style='text-decoration:none; color:white;'>
                <img src="{filme['capa_url']}" style='width:100%; height:200px; object-fit:cover;'>
                <p style='font-size:13px; padding:5px; margin:0; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;'>{filme['titulo']}</p>
                <p style='font-size:10px; color:#888; margin:0; padding-bottom:5px;'>{filme['categoria']}</p>
            </a>
        </div>
        '''

    if not filmes_filtrados:
        msg = "Faça login e adicione favoritos ❤️" if tipo_ativo == 'favoritos' else "Nenhum resultado encontrado 😕"
        html_filmes = f"<p style='color:#888; margin-top:50px;'>{msg}</p>"

    def botao_tipo(nome, valor, cor="#e50914"):
        ativo = f"background:{cor}; font-weight:bold;" if tipo_ativo == valor else "background:#333;"
        return f'''<a href="/?tipo={valor}" style='text-decoration:none;'>
            <button style='{ativo} color:#fff; border:none; padding:10px 15px; margin:3px; border-radius:4px; font-size:14px;'>{nome}</button>
        </a>'''

    menu_principal = (
        botao_tipo("🏠 INÍCIO", "home") +
        botao_tipo("🎬 FILMES", "filme") +
        botao_tipo("📺 SÉRIES", "serie") +
        botao_tipo("⛩️ ANIMES", "anime") +
        botao_tipo("🧒 INFANTIL", "infantil", "#00BFFF") +
        botao_tipo("❤️ FAVORITOS", "favoritos", "#FF1493")
    )

    login_html = ""
    if usuario_logado:
        login_html = f'''
        <div style='padding:15px; border-bottom:1px solid #333;'>
            <p style='color:#fff; margin:0;'>👤 Olá, <b>{usuario_logado}</b>!</p>
            <a href="/logout" style='color:#e50914; font-size:12px;'>Sair</a>
        </div>
        '''
    else:
        login_html = '''
        <div style='padding:15px; border-bottom:1px solid #333;'>
            <form method="POST" action="/login">
                <input name="nome" placeholder="Digite seu nome" style='width:90%; padding:8px; margin-bottom:5px; background:#222; color:#fff; border:1px solid #333; border-radius:4px;'>
                <button type="submit" style='width:95%; padding:8px; background:#e50914; color:#fff; border:none; border-radius:4px;'>👤 ENTRAR</button>
            </form>
        </div>
        '''

    menu_generos = ""
    emoji = {"filme":"🎬", "serie":"📺", "anime":"⛩️", "infantil":"🧒"}
    for tipo, cats in subcategorias.items():
        links_cat = ""
        for cat in cats:
            links_cat += f'''<a href="/?tipo={tipo}&cat={cat}" style='display:block; color:#aaa; padding:8px 10px 8px 30px; text-decoration:none; font-size:14px;'>{cat}</a>'''

        menu_generos += f'''
        <div>
            <div onclick="toggleSubmenu('{tipo}')" style='color:#fff; padding:12px 10px; cursor:pointer; font-weight:bold; border-bottom:1px solid #333; display:flex; justify-content:space-between; align-items:center;'>
                <span>{emoji[tipo]} {tipo.upper()}</span>
                <span id="seta-{tipo}">▶</span>
            </div>
            <div id="submenu-{tipo}" style='display:none; background:#1a1a1a;'>
                {links_cat}
            </div>
        </div>
        '''

    return f'''
    <html>
    <head>
        <title>CadênciaFlix</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            #menu-lateral {{ height: 100%; width: 0; position: fixed; z-index: 10; top: 0; right: 0; background-color: #111; overflow-x: hidden; transition: 0.3s; padding-top: 60px; }}
            #menu-lateral a:hover {{ background: #e50914; color:#fff!important; }}
        .fechar-btn {{ position: absolute; top: 0; right: 15px; font-size: 36px; color: #818181; text-decoration:none; }}
        </style>
    </head>
    <body style='background:#141414; color:#fff; font-family:Arial; text-align:center; margin:0;'>

        <div id="menu-lateral">
            <a href="javascript:void(0)" class="fechar-btn" onclick="fecharMenu()">&times;</a>
            {login_html}
            <p style='color:#e50914; font-weight:bold; margin:10px 0 5px; text-align:left; padding-left:10px; font-size:18px;'>GÊNEROS</p>
            {menu_generos}
            <a href="/suporte" style='display:block; color:#fff; padding:12px 10px; text-decoration:none; font-weight:bold; border-top:1px solid #333; margin-top:10px;'>🆘 SUPORTE</a>
        </div>

        <div style='display:flex; justify-content:space-between; align-items:center; padding:20px 15px 10px;'>
            <h1 style='color:#e50914; font-size:32px; margin:0;'>💀 CADÊNCIAFLIX</h1>
            <span style='font-size:30px; cursor:pointer;' onclick="abrirMenu()">&#8942;</span>
        </div>

        <div style='margin-bottom:10px; overflow-x:auto; white-space:nowrap; padding-bottom:5px;'>{menu_principal}</div>

        <form method="GET" action="/" style='margin:10px;'>
            <input type="hidden" name="tipo" value="{tipo_ativo}">
            <input type="text" name="busca" placeholder="🔍 Buscar título..." value="{request.args.get('busca', '')}"
                   style='padding:12px; width:70%; max-width:300px; border-radius:20px; border:2px solid #e50914; background:#222; color:#fff; font-size:16px;'>
            <button type="submit" style='padding:12px 20px; border-radius:20px; border:none; background:#e50914; color:#fff; font-size:16px; margin-left:5px;'>Buscar</button>
        </form>

        <p style='color:#888; font-size:14px; margin-top:10px;'>FASE 13: CAPAS DO TMDB | {len(filmes_filtrados)} títulos</p>
        <div>{html_filmes}</div>

        <script>
            function abrirMenu() {{ document.getElementById("menu-lateral").style.width = "280px"; }}
            function fecharMenu() {{ document.getElementById("menu-lateral").style.width = "0"; }}
            function toggleSubmenu(tipo) {{
                var submenu = document.getElementById("submenu-" + tipo);
                var seta = document.getElementById("seta-" + tipo);
                if (submenu.style.display === "block") {{
                    submenu.style.display = "none"; seta.innerHTML = "▶";
                }} else {{
                    submenu.style.display = "block"; seta.innerHTML = "▼";
                }}
            }}
        </script>
    </body>
    </html>
    '''

@app.route("/filme/<int:id>")
def ver_filme(id):
    filme = filmes[id-1]
    cor_titulo = "#00BFFF" if filme['tipo'] == 'infantil' else "#e50914"
    return f'''
    <html>
    <head><title>{filme['titulo']}</title><meta name="viewport" content="width=device-width, initial-scale=1"></head>
    <body style='background:#000; color:#fff; font-family:Arial; text-align:center; padding:10px;'>
        <a href="/" style='color:{cor_titulo}; text-decoration:none; font-size:18px; position:absolute; left:10px; top:15px;'>< Voltar</a>
        <h1 style='color:{cor_titulo}; margin-top:40px; font-size:24px;'>{filme['titulo']}</h1>
        <p style='color:#888; font-size:14px; margin-top:-10px; margin-bottom:10px;'>{filme['tipo'].upper()} | {filme['categoria']}</p>
        <iframe width="100%" height="400" src="{filme['video']}" frameborder="0" allow="autoplay; encrypted-media" allowfullscreen style='margin:15px 0; border:2px solid {cor_titulo}; border-radius:8px;'></iframe>
        <p style='padding:0 20px; color:#888; margin-top:20px;'>{filme['desc']}</p>
    </body>
    </html>
    '''

@app.route("/login", methods=['POST'])
def login():
    nome = request.form.get('nome')
    if nome:
        resp = make_response(redirect('/'))
        resp.set_cookie('usuario', nome)
        return resp
    return redirect('/')

@app.route("/logout")
def logout():
    resp = make_response(redirect('/'))
    resp.delete_cookie('usuario')
    return resp

@app.route("/favoritar/<int:id>/<acao>")
def favoritar(id, acao):
    usuario = get_usuario()
    if usuario:
        if acao == 'add':
            if id not in usuarios[usuario]["favoritos"]:
                usuarios[usuario]["favoritos"].append(id)
        elif acao == 'remover':
            if id in usuarios[usuario]["favoritos"]:
                usuarios[usuario]["favoritos"].remove(id)
    return redirect(request.referrer or '/')

@app.route("/suporte")
def suporte():
    return '''
    <html>
    <head><title>Suporte - CadênciaFlix</title><meta name="viewport" content="width=device-width, initial-scale=1"></head>
    <body style='background:#141414; color:#fff; font-family:Arial; padding:20px; text-align:center;'>
        <a href="/" style='color:#e50914; text-decoration:none; font-size:18px; position:absolute; left:10px; top:15px;'>< Voltar</a>
        <h1 style='color:#e50914; margin-top:40px;'>🆘 CENTRAL DE SUPORTE</h1>
        <div style='max-width:500px; margin:30px auto; text-align:left; background:#222; padding:20px; border-radius:8px;'>
            <h3 style='color:#e50914;'>Fale com o Faraó</h3>
            <p style='color:#888; font-size:14px;'>Encontrou um bug? Quer sugerir um filme? Manda a mensagem:</p>
            <form>
                <input type="text" placeholder="Seu nome" style='width:100%; padding:10px; margin:10px 0; background:#111; color:#fff; border:1px solid #333; border-radius:4px;'>
                <textarea placeholder="Descreva o problema ou sugestão..." rows="5" style='width:100%; padding:10px; margin:10px 0; background:#111; color:#fff; border:1px solid #333; border-radius:4px;'></textarea>
                <button type="submit" style='width:100%; padding:12px; background:#e50914; color:#fff; border:none; border-radius:4px; font-size:16px;'>ENVIAR TICKET</button>
            </form>
            <p style='color:#666; font-size:12px; margin-top:20px; text-align:center;'>*Formulário fake por enquanto. O Ceifador ainda não contratou equipe de suporte 😂</p>
        </div>
        <h3 style='color:#e50914; margin-top:40px;'>Perguntas Frequentes</h3>
        <div style='max-width:500px; margin:0 auto; text-align:left;'>
            <p><b>P:</b> Por que o áudio não funciona?<br><b>R:</b> Vê se o vídeo do Drive tá "Qualquer pessoa com link".</p>
            <p><b>P:</b> Como adiciono meus filmes?<br><b>R:</b> Edita a lista 'filmes' no código Python.</p>
            <p><b>P:</b> Cadê o botão de download?<br><b>R:</b> Faraó não apoia pirataria. Só streaming 😂</p>
        </div>
    </body>
    </html>
    '''

if __name__ == "__main__":
    port = int(os.environ.get("PORT") or os.environ.get("PYTHON_PORT") or 8080)
    app.run(host="0.0.0.0", port=port)