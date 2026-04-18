"""
Bot Assistente - Versão Standalone com http.server
Não requer instalação de Flask - usa apenas bibliotecas padrão Python!
"""

import http.server
import socketserver
import json
import os
import re
from datetime import datetime
from collections import defaultdict
import math
import random
import urllib.parse
from pathlib import Path

PORT = 8000

# ═══════════════════════════════════════════════════════════════
# CLASSE TFIDF
# ═══════════════════════════════════════════════════════════════

class TFIDF:
    """Implementação própria de TF-IDF sem dependências externas"""
    
    def __init__(self):
        self.idf_cache = {}
    
    def tokenizar(self, texto):
        """Divide texto em palavras e limpa"""
        texto = texto.lower()
        texto = re.sub(r'[^a-záéíóúàâêô\s]', '', texto)
        palavras = texto.split()
        return [p for p in palavras if len(p) > 2]
    
    def calcular_tf(self, palavras):
        """Calcula frequência de termos"""
        tf = defaultdict(int)
        total = len(palavras)
        for palavra in palavras:
            tf[palavra] += 1 / total if total > 0 else 0
        return dict(tf)
    
    def calcular_idf(self, documentos):
        """Calcula importância inversa"""
        n_docs = len(documentos)
        idf = defaultdict(float)
        
        todas_palavras = set()
        for doc in documentos:
            palavras = set(doc)
            todas_palavras.update(palavras)
        
        for palavra in todas_palavras:
            docs_com_palavra = sum(1 for doc in documentos if palavra in doc)
            idf[palavra] = math.log(n_docs / (1 + docs_com_palavra))
        
        return dict(idf)
    
    def calcular_tfidf(self, tf, idf):
        """Combina TF e IDF"""
        tfidf = {}
        for palavra, tf_val in tf.items():
            tfidf[palavra] = tf_val * idf.get(palavra, 0)
        return tfidf
    
    def similaridade_cosseno(self, vetor1, vetor2):
        """Calcula similaridade entre dois vetores"""
        todas_palavras = set(vetor1.keys()) | set(vetor2.keys())
        
        if not todas_palavras:
            return 0
        
        v1 = [vetor1.get(p, 0) for p in todas_palavras]
        v2 = [vetor2.get(p, 0) for p in todas_palavras]
        
        produto = sum(a * b for a, b in zip(v1, v2))
        norma1 = math.sqrt(sum(a * a for a in v1))
        norma2 = math.sqrt(sum(b * b for b in v2))
        
        if norma1 == 0 or norma2 == 0:
            return 0
        
        return produto / (norma1 * norma2)

# ═══════════════════════════════════════════════════════════════
# CLASSE IA
# ═══════════════════════════════════════════════════════════════

class IA:
    """Classe principal do Bot Assistente"""
    
    ABREVIACOES = {
        'vc': 'você', 'vcs': 'vocês', 'tb': 'também', 'tbm': 'também',
        'td': 'tudo', 'pra': 'para', 'pro': 'para', 'ne': 'né',
        'cmg': 'comigo', 'ctg': 'contigo', 'msg': 'mensagem',
        'blz': 'beleza', 'flw': 'falou', 'cê': 'você', 'oq': 'o que',
        'pq': 'porque', 'tá': 'está', 'tava': 'estava', 'até': 'até',
        'q': 'que', 'lgl': 'legal', 'top': 'top', 'vlw': 'valeu',
        'obg': 'obrigado', 'tmj': 'tamo junto', 'pfv': 'por favor',
    }
    
    DICIONARIO = {
        'ola': 'olá', 'hola': 'olá', 'e': 'é', 'nao': 'não',
        'quer': 'quer', 'ajuda': 'ajuda', 'como': 'como',
        'esta': 'está', 'estou': 'estou', 'sou': 'sou',
        'nome': 'nome', 'qual': 'qual'
    }
    
    def __init__(self):
        self.conhecimento = {}
        self.tfidf = TFIDF()
        self.carregar_dados()
    
    def carregar_dados(self):
        """Carrega conhecimento do arquivo JSON"""
        try:
            if os.path.exists('conhecimento_ia.json'):
                with open('conhecimento_ia.json', 'r', encoding='utf-8') as f:
                    self.conhecimento = json.load(f)
            else:
                self.conhecimento = self._criar_conhecimento_padrao()
                self.salvar_dados()
        except Exception as e:
            print(f"Erro ao carregar dados: {e}")
            self.conhecimento = self._criar_conhecimento_padrao()
    
    def _criar_conhecimento_padrao(self):
        """Cria conhecimento padrão"""
        return {
            "saudacoes": {
                "perguntas": ["oi", "ola", "olá", "e ai", "tudo bem", "opa", "e aí"],
                "respostas": ["Olá! Como posso ajudar?", "Oi! Bem-vindo!", "E aí! Tudo certo?"]
            },
            "nome": {
                "perguntas": ["qual seu nome", "como voce se chama", "quem e voce", "qual e seu nome"],
                "respostas": ["Meu nome é Bot Assistente!", "Sou Bot Assistente, seu assistente IA!"]
            },
            "ajuda": {
                "perguntas": ["pode me ajudar", "voce me ajuda", "tem alguma coisa"],
                "respostas": ["Claro! Estou aqui para ajudar!", "Sim, posso ajudar em várias coisas!"]
            },
            "despedida": {
                "perguntas": ["tchau", "ate logo", "adeus", "falou", "até"],
                "respostas": ["Até logo!", "Falou! Volte sempre!", "Tchau! Tenha um ótimo dia!"]
            }
        }
    
    def expandir_abreviacoes(self, texto):
        """Expande abreviações comuns"""
        palavras = texto.split()
        expandidas = []
        
        for palavra in palavras:
            palavra_limpa = palavra.lower().strip('.,!?;:')
            if palavra_limpa in self.ABREVIACOES:
                expandidas.append(self.ABREVIACOES[palavra_limpa])
            else:
                expandidas.append(palavra)
        
        return ' '.join(expandidas)
    
    def encontrar_resposta(self, pergunta):
        """Encontra melhor resposta usando TF-IDF"""
        pergunta_expandida = self.expandir_abreviacoes(pergunta)
        
        melhores = []
        
        for categoria, dados in self.conhecimento.items():
            perguntas = dados.get('perguntas', [])
            respostas = dados.get('respostas', [])
            
            if not perguntas or not respostas:
                continue
            
            # Processar perguntas da categoria
            perguntas_tokens = [self.tfidf.tokenizar(p) for p in perguntas]
            
            # Calcular IDF
            idf = self.tfidf.calcular_idf(perguntas_tokens)
            
            # Processar pergunta do usuário
            pergunta_tokens = self.tfidf.tokenizar(pergunta_expandida)
            tf_pergunta = self.tfidf.calcular_tf(pergunta_tokens)
            tfidf_pergunta = self.tfidf.calcular_tfidf(tf_pergunta, idf)
            
            # Comparar com cada pergunta da categoria
            for i, pergunta_cat in enumerate(perguntas_tokens):
                tf_cat = self.tfidf.calcular_tf(pergunta_cat)
                tfidf_cat = self.tfidf.calcular_tfidf(tf_cat, idf)
                
                similaridade = self.tfidf.similaridade_cosseno(tfidf_pergunta, tfidf_cat)
                
                if similaridade > 0:
                    melhores.append({
                        'categoria': categoria,
                        'similaridade': similaridade,
                        'resposta_idx': i
                    })
        
        if melhores:
            melhor = max(melhores, key=lambda x: x['similaridade'])
            categoria = melhor['categoria']
            idx_resposta = melhor['resposta_idx']
            confianca = min(melhor['similaridade'] * 100, 99)
            
            respostas = self.conhecimento[categoria]['respostas']
            resposta = random.choice(respostas)
            
            return resposta, confianca
        
        return "Desculpe, não entendi bem. Pode reformular?", 10.0
    
    def responder(self, pergunta):
        """Interface pública para responder"""
        resposta, confianca = self.encontrar_resposta(pergunta)
        return resposta, confianca
    
    def salvar_dados(self):
        """Salva conhecimento"""
        try:
            with open('conhecimento_ia.json', 'w', encoding='utf-8') as f:
                json.dump(self.conhecimento, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Erro ao salvar: {e}")

# ═══════════════════════════════════════════════════════════════
# INSTÂNCIA GLOBAL
# ═══════════════════════════════════════════════════════════════

bot = IA()

# ═══════════════════════════════════════════════════════════════
# SERVIDOR HTTP
# ═══════════════════════════════════════════════════════════════

class RequestHandler(http.server.SimpleHTTPRequestHandler):
    """Handler para requisições HTTP"""
    
    def do_GET(self):
        """Processa requisições GET"""
        if self.path == '/' or self.path == '/index.html':
            self.enviar_html()
        elif self.path == '/api/info':
            self.enviar_json({
                'nome': 'Bot Assistente v2.0',
                'versao': '2.0',
                'categorias': list(bot.conhecimento.keys())
            })
        elif self.path.startswith('/static/'):
            self.enviar_arquivo_estatico()
        else:
            self.enviar_404()
    
    def do_POST(self):
        """Processa requisições POST"""
        if self.path == '/api/chat':
            try:
                # Ler corpo da requisição
                content_length = int(self.headers.get('Content-Length', 0))
                body = self.rfile.read(content_length).decode('utf-8')
                data = json.loads(body)
                
                mensagem = data.get('mensagem', '').strip()
                
                if not mensagem:
                    self.enviar_json({'erro': 'Mensagem vazia'}, 400)
                    return
                
                # Obter resposta do bot
                resposta, confianca = bot.responder(mensagem)
                
                self.enviar_json({
                    'resposta': resposta,
                    'confianca': round(confianca, 1),
                    'timestamp': datetime.now().isoformat()
                })
            except Exception as e:
                self.enviar_json({'erro': str(e)}, 500)
        else:
            self.enviar_404()
    
    def enviar_html(self):
        """Envia arquivo HTML"""
        try:
            with open('templates/index.html', 'r', encoding='utf-8') as f:
                conteudo = f.read()
            
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(conteudo.encode('utf-8'))
        except FileNotFoundError:
            self.enviar_404()
    
    def enviar_arquivo_estatico(self):
        """Envia arquivos estáticos"""
        arquivo = self.path[1:]  # Remove a barra inicial
        
        try:
            with open(arquivo, 'rb') as f:
                conteudo = f.read()
            
            # Determinar tipo de arquivo
            if arquivo.endswith('.css'):
                content_type = 'text/css'
            elif arquivo.endswith('.js'):
                content_type = 'application/javascript'
            elif arquivo.endswith('.json'):
                content_type = 'application/json'
            else:
                content_type = 'text/plain'
            
            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.end_headers()
            self.wfile.write(conteudo)
        except FileNotFoundError:
            self.enviar_404()
    
    def enviar_json(self, dados, codigo=200):
        """Envia resposta JSON"""
        self.send_response(codigo)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        
        json_data = json.dumps(dados, ensure_ascii=False, indent=2)
        self.wfile.write(json_data.encode('utf-8'))
    
    def enviar_404(self):
        """Envia erro 404"""
        self.send_response(404)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(b'<h1>404 - Arquivo n\xc3\xa3o encontrado</h1>')
    
    def log_message(self, format, *args):
        """Customiza log de mensagens"""
        print(f"[{self.log_date_time_string()}] {format % args}")

# ═══════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════

if __name__ == '__main__':
    try:
        with socketserver.TCPServer(("", PORT), RequestHandler) as httpd:
            print("╔════════════════════════════════════════════════════╗")
            print("║      Bot Assistente v2.0 - Servidor Ativo          ║")
            print("╚════════════════════════════════════════════════════╝")
            print()
            print(f"🌐 Acesse em: http://localhost:{PORT}")
            print()
            print("Pressione Ctrl+C para parar")
            print()
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n\n⏹️  Servidor parado.")
    except Exception as e:
        print(f"❌ Erro: {e}")
# ═══════════════════════════════════════════════════════════════

class IA:
    """Classe principal do Bot Assistente"""
    
    ABREVIACOES = {
        'vc': 'você', 'vcs': 'vocês', 'tb': 'também', 'tbm': 'também',
        'td': 'tudo', 'pra': 'para', 'pro': 'para', 'ne': 'né',
        'cmg': 'comigo', 'ctg': 'contigo', 'msg': 'mensagem',
        'blz': 'beleza', 'flw': 'falou', 'cê': 'você', 'oq': 'o que',
        'pq': 'porque', 'tá': 'está', 'tava': 'estava', 'até': 'até',
        'q': 'que', 'lgl': 'legal', 'top': 'top', 'vlw': 'valeu',
        'obg': 'obrigado', 'tmj': 'tamo junto', 'pfv': 'por favor',
    }
    
    DICIONARIO = {
        'ola': 'olá', 'hola': 'olá', 'e': 'é', 'nao': 'não',
        'quer': 'quer', 'ajuda': 'ajuda', 'como': 'como',
        'esta': 'está', 'estou': 'estou', 'sou': 'sou',
        'nome': 'nome', 'qual': 'qual'
    }
    
    def __init__(self):
        self.conhecimento = {}
        self.tfidf = TFIDF()
        self.carregar_dados()
    
    def carregar_dados(self):
        """Carrega conhecimento do arquivo JSON"""
        try:
            if os.path.exists('conhecimento_ia.json'):
                with open('conhecimento_ia.json', 'r', encoding='utf-8') as f:
                    self.conhecimento = json.load(f)
            else:
                self.conhecimento = self._criar_conhecimento_padrao()
                self.salvar_dados()
        except Exception as e:
            print(f"Erro ao carregar dados: {e}")
            self.conhecimento = self._criar_conhecimento_padrao()
    
    def _criar_conhecimento_padrao(self):
        """Cria conhecimento padrão"""
        return {
            "saudacoes": {
                "perguntas": ["oi", "ola", "olá", "e ai", "tudo bem", "opa", "e aí"],
                "respostas": ["Olá! Como posso ajudar?", "Oi! Bem-vindo!", "E aí! Tudo certo?"]
            },
            "nome": {
                "perguntas": ["qual seu nome", "como voce se chama", "quem e voce", "qual e seu nome"],
                "respostas": ["Meu nome é Bot Assistente!", "Sou Bot Assistente, seu assistente IA!"]
            },
            "ajuda": {
                "perguntas": ["pode me ajudar", "voce me ajuda", "tem alguma coisa"],
                "respostas": ["Claro! Estou aqui para ajudar!", "Sim, posso ajudar em várias coisas!"]
            },
            "despedida": {
                "perguntas": ["tchau", "ate logo", "adeus", "falou", "até"],
                "respostas": ["Até logo!", "Falou! Volte sempre!", "Tchau! Tenha um ótimo dia!"]
            }
        }
    
    def expandir_abreviacoes(self, texto):
        """Expande abreviações comuns"""
        palavras = texto.split()
        expandidas = []
        
        for palavra in palavras:
            palavra_limpa = palavra.lower().strip('.,!?;:')
            if palavra_limpa in self.ABREVIACOES:
                expandidas.append(self.ABREVIACOES[palavra_limpa])
            else:
                expandidas.append(palavra)
        
        return ' '.join(expandidas)
    
    def encontrar_resposta(self, pergunta):
        """Encontra melhor resposta usando TF-IDF"""
        pergunta_expandida = self.expandir_abreviacoes(pergunta)
        
        melhores = []
        
        for categoria, dados in self.conhecimento.items():
            perguntas = dados.get('perguntas', [])
            respostas = dados.get('respostas', [])
            
            if not perguntas or not respostas:
                continue
            
            perguntas_tokens = [self.tfidf.tokenizar(p) for p in perguntas]
            idf = self.tfidf.calcular_idf(perguntas_tokens)
            
            pergunta_tokens = self.tfidf.tokenizar(pergunta_expandida)
            tf_pergunta = self.tfidf.calcular_tf(pergunta_tokens)
            tfidf_pergunta = self.tfidf.calcular_tfidf(tf_pergunta, idf)
            
            for i, pergunta_cat in enumerate(perguntas_tokens):
                tf_cat = self.tfidf.calcular_tf(pergunta_cat)
                tfidf_cat = self.tfidf.calcular_tfidf(tf_cat, idf)
                
                similaridade = self.tfidf.similaridade_cosseno(tfidf_pergunta, tfidf_cat)
                
                if similaridade > 0:
                    melhores.append({
                        'categoria': categoria,
                        'similaridade': similaridade,
                        'resposta_idx': i
                    })
        
        if melhores:
            melhor = max(melhores, key=lambda x: x['similaridade'])
            categoria = melhor['categoria']
            idx_resposta = melhor['resposta_idx']
            confianca = min(melhor['similaridade'] * 100, 99)
            
            respostas = self.conhecimento[categoria]['respostas']
            resposta = random.choice(respostas)
            
            return resposta, confianca
        
        return "Desculpe, não entendi bem. Pode reformular?", 10.0
    
    def responder(self, pergunta):
        """Interface pública para responder"""
        resposta, confianca = self.encontrar_resposta(pergunta)
        return resposta, confianca
    
    def salvar_dados(self):
        """Salva conhecimento"""
        try:
            with open('conhecimento_ia.json', 'w', encoding='utf-8') as f:
                json.dump(self.conhecimento, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Erro ao salvar: {e}")

bot = IA()

class RequestHandler(http.server.SimpleHTTPRequestHandler):
    """Handler para requisições HTTP"""
    
    def do_GET(self):
        """Processa requisições GET"""
        if self.path == '/' or self.path == '/index.html':
            self.enviar_html()
        elif self.path == '/api/info':
            self.enviar_json({
                'nome': 'Bot Assistente v2.0',
                'versao': '2.0',
                'categorias': list(bot.conhecimento.keys())
            })
        elif self.path.startswith('/static/'):
            self.enviar_arquivo_estatico()
        else:
            self.enviar_404()
    
    def do_POST(self):
        """Processa requisições POST"""
        if self.path == '/api/chat':
            try:
                content_length = int(self.headers.get('Content-Length', 0))
                body = self.rfile.read(content_length).decode('utf-8')
                data = json.loads(body)
                
                mensagem = data.get('mensagem', '').strip()
                
                if not mensagem:
                    self.enviar_json({'erro': 'Mensagem vazia'}, 400)
                    return
                
                resposta, confianca = bot.responder(mensagem)
                
                self.enviar_json({
                    'resposta': resposta,
                    'confianca': round(confianca, 1),
                    'timestamp': datetime.now().isoformat()
                })
            except Exception as e:
                self.enviar_json({'erro': str(e)}, 500)
        else:
            self.enviar_404()
    
    def enviar_html(self):
        """Envia arquivo HTML"""
        try:
            with open('templates/index.html', 'r', encoding='utf-8') as f:
                conteudo = f.read()
            
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(conteudo.encode('utf-8'))
        except FileNotFoundError:
            self.enviar_404()
    
    def enviar_arquivo_estatico(self):
        """Envia arquivos estáticos"""
        arquivo = self.path[1:]
        
        try:
            with open(arquivo, 'rb') as f:
                conteudo = f.read()
            
            if arquivo.endswith('.css'):
                content_type = 'text/css'
            elif arquivo.endswith('.js'):
                content_type = 'application/javascript'
            elif arquivo.endswith('.json'):
                content_type = 'application/json'
            else:
                content_type = 'text/plain'
            
            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.end_headers()
            self.wfile.write(conteudo)
        except FileNotFoundError:
            self.enviar_404()
    
    def enviar_json(self, dados, codigo=200):
        """Envia resposta JSON"""
        self.send_response(codigo)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        
        json_data = json.dumps(dados, ensure_ascii=False, indent=2)
        self.wfile.write(json_data.encode('utf-8'))
    
    def enviar_404(self):
        """Envia erro 404"""
        self.send_response(404)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(b'<h1>404 - Arquivo n\xc3\xa3o encontrado</h1>')
    
    def log_message(self, format, *args):
        """Customiza log de mensagens"""
        print(f"[{self.log_date_time_string()}] {format % args}")

if __name__ == '__main__':
    try:
        with socketserver.TCPServer(("", PORT), RequestHandler) as httpd:
            print("╔════════════════════════════════════════════════════╗")
            print("║      Bot Assistente v2.0 - Servidor Ativo          ║")
            print("╚════════════════════════════════════════════════════╝")
            print()
            print(f"🌐 Acesse em: http://localhost:{PORT}")
            print()
            print("Pressione Ctrl+C para parar")
            print()
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n\n⏹️  Servidor parado.")
    except Exception as e:
        print(f"❌ Erro: {e}")
