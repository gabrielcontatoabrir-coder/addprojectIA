// ═══════════════════════════════════════════════════════════════
// BOT ASSISTENTE v2.0 - JAVASCRIPT
// ═══════════════════════════════════════════════════════════════

const userInput = document.getElementById('userInput');
const sendBtn = document.getElementById('sendBtn');
const chatMessages = document.getElementById('chatMessages');
const contactForm = document.getElementById('contactForm');

userInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        enviarMensagem();
    }
});

sendBtn.addEventListener('click', enviarMensagem);

if (contactForm) {
    contactForm.addEventListener('submit', enviarContato);
}

async function enviarMensagem() {
    const mensagem = userInput.value.trim();
    
    if (!mensagem) return;
    
    adicionarMensagem(mensagem, 'user');
    userInput.value = '';
    userInput.focus();
    sendBtn.disabled = true;
    
    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ mensagem })
        });
        
        if (!response.ok) throw new Error('Erro na resposta do servidor');
        
        const data = await response.json();
        adicionarMensagem(data.resposta, 'bot', data.confianca);
        
    } catch (erro) {
        console.error('Erro:', erro);
        adicionarMensagem('Desculpe, houve um erro ao processar sua mensagem. Tente novamente.', 'bot', 0);
    } finally {
        sendBtn.disabled = false;
        userInput.focus();
    }
}

function enviarPergunta(pergunta) {
    userInput.value = pergunta;
    userInput.focus();
    enviarMensagem();
}

function adicionarMensagem(texto, tipo = 'bot', confianca = null) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${tipo === 'user' ? 'user-message' : 'bot-message'}`;
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    
    const paragrafo = document.createElement('p');
    paragrafo.textContent = texto;
    contentDiv.appendChild(paragrafo);
    
    if (tipo === 'bot' && confianca !== null) {
        const confiancaSpan = document.createElement('small');
        confiancaSpan.className = 'confidence';
        
        if (confianca >= 80) {
            confiancaSpan.innerHTML = `<i class="fas fa-check-circle" style="color: #10b981;"></i> (Confiança: ${confianca.toFixed(1)}%)`;
        } else if (confianca >= 50) {
            confiancaSpan.innerHTML = `<i class="fas fa-exclamation-circle" style="color: #f59e0b;"></i> (Confiança: ${confianca.toFixed(1)}%)`;
        } else {
            confiancaSpan.innerHTML = `<i class="fas fa-question-circle" style="color: #ef4444;"></i> (Confiança: ${confianca.toFixed(1)}%)`;
        }
        
        contentDiv.appendChild(confiancaSpan);
    }
    
    messageDiv.appendChild(contentDiv);
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

async function enviarContato(e) {
    e.preventDefault();
    
    const name = document.getElementById('name').value;
    const email = document.getElementById('email').value;
    const subject = document.getElementById('subject').value;
    const message = document.getElementById('message').value;
    
    console.log('Contato recebido:', {
        name, email, subject, message,
        timestamp: new Date().toISOString()
    });
    
    alert('Obrigado por entrar em contato! Sua mensagem foi recebida.');
    contactForm.reset();
}

document.addEventListener('DOMContentLoaded', () => {
    console.log('Bot Assistente v2.0 - Interface carregada');
    userInput.focus();
    carregarInfoBot();
});

async function carregarInfoBot() {
    try {
        const response = await fetch('/api/info');
        const data = await response.json();
        console.log('Bot Info:', data);
    } catch (erro) {
        console.error('Erro ao carregar info do bot:', erro);
    }
}

function exportarHistorico() {
    const mensagens = [];
    const elementos = document.querySelectorAll('.message');
    
    elementos.forEach((el) => {
        const eh_usuario = el.classList.contains('user-message');
        const texto = el.querySelector('p').textContent;
        
        mensagens.push({
            tipo: eh_usuario ? 'usuário' : 'bot',
            texto: texto,
            timestamp: new Date().toISOString()
        });
    });
    
    const json = JSON.stringify(mensagens, null, 2);
    const blob = new Blob([json], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    
    const a = document.createElement('a');
    a.href = url;
    a.download = `historico_chat_${new Date().toISOString().slice(0, 10)}.json`;
    a.click();
    
    URL.revokeObjectURL(url);
}

document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        const href = this.getAttribute('href');
        if (href !== '#') {
            e.preventDefault();
            const target = document.querySelector(href);
            if (target) {
                target.scrollIntoView({ behavior: 'smooth' });
            }
        }
    });
});

console.log('🤖 Bot Assistente v2.0 - Sistema Pronto');
console.log('📱 User Agent:', navigator.userAgent);
console.log('⚙️ JavaScript Habilitado');
