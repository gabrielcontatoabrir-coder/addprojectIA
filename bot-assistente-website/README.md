# Bot Assistente v2.0 - Website

Uma inteligência artificial conversacional com interface web moderna, criada em Python com sistema de processamento de linguagem natural (TF-IDF).

## 🚀 Início Rápido

### Executar o servidor:

```bash
python app_standalone.py
```

Acesse em seu navegador: **http://localhost:5000**

## 📁 Estrutura do Projeto

```
bot-assistente-website/
├── app_standalone.py       # Servidor HTTP (sem dependências externas)
├── conhecimento_ia.json    # Base de conhecimento do bot
├── templates/
│   └── index.html          # Interface web
├── static/
│   ├── style.css           # Estilos
│   └── script.js           # Interatividade
├── docs/                   # Documentação
└── README.md               # Este arquivo
```

## ✨ Características

- 🤖 **IA Inteligente**: Sistema TF-IDF para entender perguntas em português
- 🎨 **Interface Moderna**: Design responsivo com HTML5/CSS3
- ⚡ **Zero Dependências**: Usa apenas biblioteca padrão do Python 3
- 📱 **Mobile-Friendly**: Funciona perfeitamente em celulares e tablets
- 💬 **Chat em Tempo Real**: Comunicação instantânea via API JSON
- 📊 **Índice de Confiança**: Mostra o nível de certeza das respostas

## 🛠️ Tecnologias

- **Backend**: Python 3.x (http.server, json)
- **Frontend**: HTML5, CSS3, JavaScript (Fetch API)
- **NLP**: TF-IDF personalizado em Python puro
- **Banco de Dados**: JSON (conhecimento_ia.json)

## 📖 Como Usar

1. **Inicie o servidor**:
   ```bash
   python app_standalone.py
   ```

2. **Abra seu navegador**: http://localhost:5000

3. **Comece a conversar** com o bot ou clique nos botões de exemplo

4. **Customize o bot**: Edite `conhecimento_ia.json` para adicionar novas respostas

## 🔧 Adicionar Novas Respostas

Edite `conhecimento_ia.json` e adicione novas categorias:

```json
{
  "nova_categoria": {
    "perguntas": ["pergunta 1", "pergunta 2"],
    "respostas": ["resposta 1", "resposta 2"]
  }
}
```

## 🔌 Endpoints da API

### POST /api/chat
Envia uma mensagem e recebe uma resposta do bot.

**Request:**
```json
{
  "mensagem": "Olá!"
}
```

**Response:**
```json
{
  "resposta": "Olá!",
  "confianca": 95.5
}
```

### GET /api/info
Obtém informações sobre o bot.

## ⚙️ Alternativa: Flask

Se preferir usar Flask para melhor performance em produção:

```bash
pip install flask
python app.py
```

## 📝 Detalhes Técnicos

### Sistema TF-IDF
- Tokenização de texto em português
- Cálculo de frequência de termos (TF)
- Cálculo de frequência inversa de documentos (IDF)
- Similaridade de cosseno para matching

### Expansão de Abreviaturas
Suporta 30+ abreviaturas português: "vc" → "você", "tb" → "também", etc.

### Correção Ortográfica
Usa distância de Levenshtein para sugerir termos similares

## 🎯 Versões

- **v1.0**: Chatbot básico com Tkinter
- **v2.0** (atual): Website profissional com TF-IDF e interface moderna

## 📄 Licença

Criado para fins educacionais e comerciais.

## 🤝 Contribuições

Sinta-se livre para expandir a base de conhecimento (`conhecimento_ia.json`) e melhorar a interface.

---

**Desenvolvido com ❤️ em Python**
