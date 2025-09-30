#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import os
import sqlite3
from datetime import datetime, timedelta
import secrets
import requests
import logging
from werkzeug.utils import secure_filename
import traceback

# Configuration de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'waveai-ultimate-2024-secret-key-very-long')

# Configuration
DATABASE = 'waveai_users.db'
UPLOAD_FOLDER = 'uploads'
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB

# Créer le dossier uploads s'il n'existe pas
try:
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
    app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH
except Exception as e:
    logger.error(f"Erreur création dossier uploads: {e}")

class AISystemManager:
    """Gestionnaire central pour toutes les APIs d'IA avec fallback robuste"""
    
    def __init__(self):
        self.openai_api_key = None
        self.anthropic_api_key = None
        self.llama_api_key = None
        logger.info("AISystemManager initialisé")
        
    def configure_openai(self, api_key):
        """Configure et teste OpenAI API"""
        if not api_key or not api_key.strip():
            return False
            
        try:
            self.openai_api_key = api_key.strip()
            headers = {
                'Authorization': f'Bearer {self.openai_api_key}',
                'Content-Type': 'application/json'
            }
            
            response = requests.get(
                'https://api.openai.com/v1/models', 
                headers=headers, 
                timeout=10
            )
            
            if response.status_code == 200:
                logger.info("✅ OpenAI API connectée avec succès")
                return True
            else:
                logger.warning(f"❌ OpenAI API échoué: {response.status_code}")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.warning(f"❌ Erreur réseau OpenAI: {e}")
            return False
        except Exception as e:
            logger.error(f"❌ Erreur OpenAI: {e}")
            return False
    
    def configure_anthropic(self, api_key):
        """Configure et teste Anthropic API"""
        if not api_key or not api_key.strip():
            return False
            
        try:
            self.anthropic_api_key = api_key.strip()
            headers = {
                'x-api-key': self.anthropic_api_key,
                'Content-Type': 'application/json',
                'anthropic-version': '2023-06-01'
            }
            
            data = {
                'model': 'claude-3-haiku-20240307',
                'max_tokens': 5,
                'messages': [{'role': 'user', 'content': 'Hi'}]
            }
            
            response = requests.post(
                'https://api.anthropic.com/v1/messages',
                headers=headers,
                json=data,
                timeout=15
            )
            
            if response.status_code == 200:
                logger.info("✅ Anthropic API connectée avec succès")
                return True
            else:
                logger.warning(f"❌ Anthropic API échoué: {response.status_code}")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.warning(f"❌ Erreur réseau Anthropic: {e}")
            return False
        except Exception as e:
            logger.error(f"❌ Erreur Anthropic: {e}")
            return False
    
    def configure_llama(self, api_key):
        """Configure et teste Llama API via Hugging Face"""
        if not api_key or not api_key.strip():
            return False
            
        try:
            self.llama_api_key = api_key.strip()
            headers = {
                'Authorization': f'Bearer {self.llama_api_key}'
            }
            
            response = requests.get(
                'https://huggingface.co/api/whoami',
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                logger.info("✅ Llama API (Hugging Face) connectée avec succès")
                return True
            else:
                logger.warning(f"❌ Llama API échoué: {response.status_code}")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.warning(f"❌ Erreur réseau Llama: {e}")
            return False
        except Exception as e:
            logger.error(f"❌ Erreur Llama: {e}")
            return False
    
    def get_ai_response(self, message, agent_name="Kai", provider_preference="auto"):
        """
        Obtient une réponse IA avec système de fallback intelligent
        """
        if not message or not message.strip():
            return "Veuillez poser une question."
            
        logger.info(f"🤖 Requête pour {agent_name} via {provider_preference}")
        
        # Prompts spécialisés par agent
        agent_prompts = {
            "Alex": "Tu es Alex, assistant productivité expert en emails, tâches et organisation. Réponds de manière concise et pratique en français.",
            "Lina": "Tu es Lina, experte LinkedIn et networking professionnel. Aide avec les profils, posts et stratégies réseau. Réponds en français.",
            "Marco": "Tu es Marco, expert réseaux sociaux et marketing digital. Aide avec le contenu, stratégies social media. Réponds en français.",
            "Sofia": "Tu es Sofia, assistante calendrier et gestion du temps. Aide avec planning, rendez-vous, organisation. Réponds en français.",
            "Kai": "Tu es Kai, assistant conversationnel polyvalent et amical. Aide avec toutes sortes de questions. Réponds en français."
        }
        
        system_prompt = agent_prompts.get(agent_name, agent_prompts["Kai"])
        
        # Tentative avec le provider préféré
        response = None
        
        if provider_preference == "openai" and self.openai_api_key:
            response = self._try_openai(message, system_prompt)
            if response:
                return response
        
        elif provider_preference == "anthropic" and self.anthropic_api_key:
            response = self._try_anthropic(message, system_prompt)
            if response:
                return response
        
        elif provider_preference == "llama" and self.llama_api_key:
            response = self._try_llama(message, system_prompt)
            if response:
                return response
        
        # Système de fallback automatique
        logger.info("🔄 Fallback automatique activé...")
        
        # 1. Essayer OpenAI
        if self.openai_api_key:
            response = self._try_openai(message, system_prompt)
            if response:
                return response
        
        # 2. Essayer Anthropic
        if self.anthropic_api_key:
            response = self._try_anthropic(message, system_prompt)
            if response:
                return response
        
        # 3. Essayer Llama
        if self.llama_api_key:
            response = self._try_llama(message, system_prompt)
            if response:
                return response
        
        # 4. Fallback vers IA hors ligne
        return self._offline_response(message, agent_name)
    
    def _try_openai(self, message, system_prompt):
        """Tentative OpenAI API"""
        try:
            headers = {
                'Authorization': f'Bearer {self.openai_api_key}',
                'Content-Type': 'application/json'
            }
            
            data = {
                'model': 'gpt-3.5-turbo',
                'messages': [
                    {'role': 'system', 'content': system_prompt},
                    {'role': 'user', 'content': message}
                ],
                'max_tokens': 500,
                'temperature': 0.7
            }
            
            response = requests.post(
                'https://api.openai.com/v1/chat/completions',
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                content = result['choices'][0]['message']['content']
                logger.info("✅ Réponse OpenAI obtenue")
                return content.strip()
            else:
                logger.warning(f"❌ OpenAI error: {response.status_code}")
                return None
                
        except Exception as e:
            logger.warning(f"❌ OpenAI exception: {e}")
            return None
    
    def _try_anthropic(self, message, system_prompt):
        """Tentative Anthropic API"""
        try:
            headers = {
                'x-api-key': self.anthropic_api_key,
                'Content-Type': 'application/json',
                'anthropic-version': '2023-06-01'
            }
            
            data = {
                'model': 'claude-3-haiku-20240307',
                'max_tokens': 500,
                'messages': [
                    {'role': 'user', 'content': f"{system_prompt}\n\n{message}"}
                ]
            }
            
            response = requests.post(
                'https://api.anthropic.com/v1/messages',
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                content = result['content'][0]['text']
                logger.info("✅ Réponse Anthropic obtenue")
                return content.strip()
            else:
                logger.warning(f"❌ Anthropic error: {response.status_code}")
                return None
                
        except Exception as e:
            logger.warning(f"❌ Anthropic exception: {e}")
            return None
    
    def _try_llama(self, message, system_prompt):
        """Tentative Llama API via Hugging Face"""
        try:
            headers = {
                'Authorization': f'Bearer {self.llama_api_key}',
                'Content-Type': 'application/json'
            }
            
            # Utiliser un modèle de dialogue disponible
            full_prompt = f"{system_prompt}\n\nUtilisateur: {message}\nAssistant:"
            
            data = {
                'inputs': full_prompt,
                'parameters': {
                    'max_new_tokens': 300,
                    'temperature': 0.7,
                    'do_sample': True,
                    'return_full_text': False
                }
            }
            
            response = requests.post(
                'https://api-inference.huggingface.co/models/microsoft/DialoGPT-medium',
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    generated = result[0].get('generated_text', '').strip()
                    if generated:
                        logger.info("✅ Réponse Llama obtenue")
                        return generated
                return None
            else:
                logger.warning(f"❌ Llama error: {response.status_code}")
                return None
                
        except Exception as e:
            logger.warning(f"❌ Llama exception: {e}")
            return None
    
    def _offline_response(self, message, agent_name):
        """IA hors ligne avec réponses contextuelles intelligentes"""
        
        # Base de réponses par agent avec mots-clés
        responses_db = {
            "Alex": {
                "keywords": {
                    "email": "Pour optimiser vos emails, je recommande : 1) Utilisez des filtres automatiques 2) Créez des dossiers thématiques 3) Définissez des heures de consultation. Quel aspect vous intéresse le plus ?",
                    "gmail": "Gmail offre de puissants outils : libellés, filtres, programmation d'envoi. Voulez-vous que je vous aide à configurer des règles spécifiques ?",
                    "productivité": "La productivité repose sur 3 piliers : priorisation (matrice d'Eisenhower), planification (time-blocking) et exécution (technique Pomodoro). Par quoi commencer ?",
                    "tâche": "Pour la gestion des tâches, essayez la méthode GTD : 1) Capturer tout 2) Clarifier l'action suivante 3) Organiser par contexte. Quelles sont vos tâches actuelles ?",
                    "organisation": "Une bonne organisation commence par définir vos priorités. Utilisez la règle 80/20 : 20% des tâches génèrent 80% des résultats. Identifions vos tâches critiques !"
                },
                "default": "En tant qu'expert productivité, je vous aide à optimiser votre organisation, gérer vos emails et structurer vos tâches. Quel défi voulez-vous résoudre ?"
            },
            
            "Lina": {
                "keywords": {
                    "linkedin": "Pour un profil LinkedIn percutant : 1) Photo professionnelle de qualité 2) Titre accrocheur avec mots-clés 3) Résumé storytelling 4) Recommandations authentiques. Quel élément améliorer ?",
                    "profil": "Votre profil LinkedIn doit raconter votre histoire unique. Commencez par identifier vos 3 compétences principales et vos réalisations marquantes. Quels sont vos atouts ?",
                    "réseau": "Le networking efficace : donnez avant de recevoir, commentez intelligemment, partagez du contenu utile, participez aux groupes. Quelle est votre stratégie actuelle ?",
                    "carrière": "Pour accélérer votre carrière : définissez votre vision à 5 ans, identifiez les compétences manquantes, trouvez des mentors, créez de la visibilité. Où voulez-vous aller ?",
                    "networking": "Le bon networking = authenticité + valeur ajoutée. Participez aux conversations, aidez votre réseau, soyez généreux. Comment développez-vous votre réseau ?"
                },
                "default": "Je suis votre experte LinkedIn et networking professionnel. Je vous aide à développer votre présence digitale et élargir votre réseau stratégique. Quel objectif professionnel vous anime ?"
            },
            
            "Marco": {
                "keywords": {
                    "social": "Stratégie réseaux sociaux gagnante : 1) Définir votre audience cible 2) Créer un calendrier éditorial 3) Engager authentiquement 4) Analyser les performances. Quelle plateforme prioriser ?",
                    "contenu": "Le contenu viral suit la règle des 3E : Éduquer, Entertenir, Émouvoir. Quel message votre marque veut-elle transmettre ? Créons du contenu qui résonne !",
                    "instagram": "Instagram réussit avec : visuels cohérents, stories quotidiennes, reels créatifs, hashtags stratégiques, engagement constant. Quel est votre secteur d'activité ?",
                    "facebook": "Facebook privilégie les interactions : posez des questions, créez des sondages, partagez des stories personnelles, utilisez Facebook Groups. Quelle communauté voulez-vous créer ?",
                    "marketing": "Marketing digital efficace = comprendre votre audience + créer de la valeur + mesurer l'impact. Quel est votre objectif : notoriété, leads ou ventes ?"
                },
                "default": "Expert réseaux sociaux à votre service ! Je vous aide à créer du contenu engageant, développer votre communauté et optimiser votre stratégie digital. Quel réseau social développer ?"
            },
            
            "Sofia": {
                "keywords": {
                    "calendrier": "Optimisation calendrier : 1) Time-blocking pour tâches importantes 2) Buffers entre réunions 3) Plages focus sans interruption. Comment organisez-vous actuellement vos journées ?",
                    "planning": "Planning efficace = priorisation + réalisme + flexibilité. Appliquez la règle des 3 : max 3 priorités par jour. Quelles sont vos priorités cette semaine ?",
                    "temps": "Gestion du temps : identifiez vos heures de peak performance, éliminez les distractions, utilisez la technique Pomodoro. À quel moment êtes-vous le plus productif ?",
                    "agenda": "Votre agenda doit refléter vos priorités. Bloquez du temps pour le travail profond, groupez les réunions, gardez des créneaux libres. Montrez-moi votre semaine type ?",
                    "rendez-vous": "Optimisation RDV : préparation en amont, agenda partagé, objectifs clairs, suivi d'actions. Quel type de rendez-vous organisez-vous le plus ?"
                },
                "default": "Votre assistante planning personnelle ! Je vous aide à optimiser votre temps, organiser vos rendez-vous et créer l'équilibre parfait. Quel défi temporel relever ensemble ?"
            },
            
            "Kai": {
                "keywords": {
                    "bonjour": "Bonjour ! 😊 Ravi de vous retrouver ! Je suis Kai, votre assistant IA polyvalent. Comment puis-je vous aider aujourd'hui ?",
                    "aide": "Je suis là pour vous accompagner dans tous vos projets ! Que ce soit du conseil, de l'information, de la créativité ou de la résolution de problème. Dites-moi tout !",
                    "merci": "Avec grand plaisir ! 🌟 C'est un bonheur de pouvoir vous aider. N'hésitez jamais à revenir vers moi pour d'autres questions !",
                    "conseil": "Pour un bon conseil, analysons ensemble : votre situation actuelle, vos objectifs, les options possibles et leurs conséquences. Parlez-moi de votre contexte !"
                },
                "default": "Salut ! Je suis Kai, votre assistant IA bienveillant et polyvalent. Je peux vous aider sur une multitude de sujets : conseils, informations, créativité, organisation... Que puis-je faire pour vous ?"
            }
        }
        
        message_lower = message.lower()
        agent_data = responses_db.get(agent_name, responses_db["Kai"])
        
        # Recherche de mots-clés
        for keyword, response in agent_data["keywords"].items():
            if keyword in message_lower:
                logger.info(f"💡 Réponse hors ligne contextuelle pour {agent_name}")
                return response
        
        # Réponse par défaut
        logger.info(f"💭 Réponse hors ligne par défaut pour {agent_name}")
        return agent_data["default"]

# Instance globale
ai_manager = AISystemManager()

def init_database():
    """Initialise la base de données avec toutes les tables nécessaires"""
    try:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        # Table utilisateurs
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                name TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP,
                is_active BOOLEAN DEFAULT 1
            )
        ''')
        
        # Table sessions
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                session_token TEXT UNIQUE NOT NULL,
                expires_at TIMESTAMP NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Table configurations API
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_api_configs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                provider TEXT NOT NULL,
                api_key TEXT NOT NULL,
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id),
                UNIQUE(user_id, provider)
            )
        ''')
        
        # Table conversations
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                agent_name TEXT NOT NULL,
                message TEXT NOT NULL,
                response TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        conn.commit()
        conn.close()
        logger.info("✅ Base de données initialisée avec succès")
        return True
        
    except Exception as e:
        logger.error(f"❌ Erreur initialisation BDD: {e}")
        return False

def get_user_api_configs(user_id):
    """Récupère les configurations API d'un utilisateur"""
    try:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT provider, api_key FROM user_api_configs 
            WHERE user_id = ? AND is_active = 1
        ''', (user_id,))
        
        configs = {}
        for row in cursor.fetchall():
            configs[row[0]] = row[1]
        
        conn.close()
        return configs
        
    except Exception as e:
        logger.error(f"❌ Erreur lecture configs: {e}")
        return {}

def save_user_api_config(user_id, provider, api_key):
    """Sauvegarde une configuration API"""
    try:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO user_api_configs 
            (user_id, provider, api_key, updated_at)
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        ''', (user_id, provider, api_key))
        
        conn.commit()
        conn.close()
        logger.info(f"✅ Config {provider} sauvegardée pour user {user_id}")
        return True
        
    except Exception as e:
        logger.error(f"❌ Erreur sauvegarde config: {e}")
        return False

def configure_user_apis(user_id):
    """Configure les APIs pour un utilisateur"""
    try:
        configs = get_user_api_configs(user_id)
        
        if 'openai' in configs:
            ai_manager.configure_openai(configs['openai'])
        
        if 'anthropic' in configs:
            ai_manager.configure_anthropic(configs['anthropic'])
        
        if 'llama' in configs:
            ai_manager.configure_llama(configs['llama'])
            
        logger.info(f"🔧 APIs configurées pour user {user_id}: {list(configs.keys())}")
        
    except Exception as e:
        logger.error(f"❌ Erreur config APIs user: {e}")

@app.before_request
def before_request():
    """Configuration avant chaque requête"""
    if 'user_id' in session:
        configure_user_apis(session['user_id'])

@app.route('/')
def index():
    """Page d'accueil"""
    if 'user_id' in session:
        return redirect(url_for('chat'))
    return render_template('index.html')

@app.route('/chat')
def chat():
    """Interface de chat"""
    if 'user_id' not in session:
        return redirect(url_for('index'))
    
    try:
        # Charger l'historique
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT agent_name, message, response, timestamp 
            FROM conversations 
            WHERE user_id = ? 
            ORDER BY timestamp DESC 
            LIMIT 20
        ''', (session['user_id'],))
        
        history = cursor.fetchall()
        conn.close()
        
        return render_template('chat.html', history=history[::-1])
        
    except Exception as e:
        logger.error(f"❌ Erreur chargement chat: {e}")
        return render_template('chat.html', history=[], error="Erreur de chargement")

@app.route('/settings')
def settings():
    """Page de configuration"""
    if 'user_id' not in session:
        return redirect(url_for('index'))
    
    try:
        configs = get_user_api_configs(session['user_id'])
        return render_template('settings.html', configs=configs)
        
    except Exception as e:
        logger.error(f"❌ Erreur chargement settings: {e}")
        return render_template('settings.html', configs={}, error="Erreur de chargement")

@app.route('/api/login', methods=['POST'])
def api_login():
    """Endpoint de connexion"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'Données JSON manquantes'}), 400
            
        email = data.get('email', '').strip().lower()
        name = data.get('name', '').strip()
        
        if not email:
            return jsonify({'error': 'Email requis'}), 400
        
        # Validation email basique
        if '@' not in email or '.' not in email:
            return jsonify({'error': 'Format email invalide'}), 400
        
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        # Chercher ou créer utilisateur
        cursor.execute('SELECT id, name FROM users WHERE email = ?', (email,))
        user = cursor.fetchone()
        
        if not user:
            # Créer nouvel utilisateur
            cursor.execute('''
                INSERT INTO users (email, name) VALUES (?, ?)
            ''', (email, name or email.split('@')[0]))
            user_id = cursor.lastrowid
            logger.info(f"👤 Nouvel utilisateur créé: {email}")
        else:
            user_id = user[0]
            if name:
                cursor.execute('UPDATE users SET name = ? WHERE id = ?', (name, user_id))
        
        # Créer session
        session_token = secrets.token_urlsafe(32)
        expires_at = datetime.now() + timedelta(days=30)
        
        cursor.execute('''
            INSERT INTO user_sessions (user_id, session_token, expires_at)
            VALUES (?, ?, ?)
        ''', (user_id, session_token, expires_at))
        
        cursor.execute('UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?', (user_id,))
        
        conn.commit()
        conn.close()
        
        # Session Flask
        session['user_id'] = user_id
        session['email'] = email
        session['name'] = name or email.split('@')[0]
        
        logger.info(f"✅ Connexion réussie: {email}")
        
        return jsonify({
            'success': True,
            'message': 'Connexion réussie',
            'redirect': '/chat'
        })
        
    except Exception as e:
        logger.error(f"❌ Erreur login: {e}")
        logger.error(traceback.format_exc())
        return jsonify({'error': 'Erreur de connexion'}), 500

@app.route('/api/send_message', methods=['POST'])
def api_send_message():
    """Endpoint d'envoi de message"""
    if 'user_id' not in session:
        return jsonify({'error': 'Non authentifié'}), 401
    
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'Données JSON manquantes'}), 400
            
        message = data.get('message', '').strip()
        agent = data.get('agent', 'Kai')
        provider = data.get('provider', 'auto')
        
        if not message:
            return jsonify({'error': 'Message vide'}), 400
        
        if len(message) > 5000:
            return jsonify({'error': 'Message trop long (max 5000 caractères)'}), 400
        
        logger.info(f"💬 Message pour {agent} via {provider}: {message[:50]}...")
        
        # Configurer les APIs
        configure_user_apis(session['user_id'])
        
        # Obtenir réponse IA
        response = ai_manager.get_ai_response(message, agent, provider)
        
        if not response:
            response = f"Désolé, je rencontre des difficultés. En tant que {agent}, je reste à votre disposition !"
        
        # Sauvegarder conversation
        try:
            conn = sqlite3.connect(DATABASE)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO conversations (user_id, agent_name, message, response)
                VALUES (?, ?, ?, ?)
            ''', (session['user_id'], agent, message, response))
            conn.commit()
            conn.close()
        except Exception as e:
            logger.warning(f"⚠️ Erreur sauvegarde conversation: {e}")
        
        logger.info(f"✅ Réponse {agent}: {len(response)} caractères")
        
        return jsonify({
            'response': response,
            'agent': agent,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"❌ Erreur send_message: {e}")
        logger.error(traceback.format_exc())
        return jsonify({'error': 'Erreur serveur'}), 500

@app.route('/api/save_api_config', methods=['POST'])
def api_save_config():
    """Endpoint de sauvegarde configuration API"""
    if 'user_id' not in session:
        return jsonify({'error': 'Non authentifié'}), 401
    
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'Données JSON manquantes'}), 400
            
        provider = data.get('provider', '').strip()
        api_key = data.get('api_key', '').strip()
        
        if provider not in ['openai', 'anthropic', 'llama']:
            return jsonify({'error': 'Provider invalide'}), 400
        
        if not api_key:
            return jsonify({'error': 'Clé API requise'}), 400
        
        # Tester la clé
        is_valid = False
        if provider == 'openai':
            is_valid = ai_manager.configure_openai(api_key)
        elif provider == 'anthropic':
            is_valid = ai_manager.configure_anthropic(api_key)
        elif provider == 'llama':
            is_valid = ai_manager.configure_llama(api_key)
        
        if not is_valid:
            return jsonify({'error': f'Clé API {provider} invalide ou inaccessible'}), 400
        
        # Sauvegarder
        if save_user_api_config(session['user_id'], provider, api_key):
            return jsonify({
                'success': True, 
                'message': f'Configuration {provider} sauvegardée avec succès'
            })
        else:
            return jsonify({'error': 'Erreur de sauvegarde'}), 500
        
    except Exception as e:
        logger.error(f"❌ Erreur save config: {e}")
        logger.error(traceback.format_exc())
        return jsonify({'error': 'Erreur de sauvegarde'}), 500

@app.route('/api/test_api', methods=['POST'])
def api_test_config():
    """Endpoint de test configuration API"""
    if 'user_id' not in session:
        return jsonify({'error': 'Non authentifié'}), 401
    
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'Données JSON manquantes'}), 400
            
        provider = data.get('provider', '').strip()
        api_key = data.get('api_key', '').strip()
        
        if not provider or not api_key:
            return jsonify({'error': 'Provider et clé API requis'}), 400
        
        # Tester la configuration
        is_valid = False
        if provider == 'openai':
            is_valid = ai_manager.configure_openai(api_key)
        elif provider == 'anthropic':
            is_valid = ai_manager.configure_anthropic(api_key)
        elif provider == 'llama':
            is_valid = ai_manager.configure_llama(api_key)
        else:
            return jsonify({'error': 'Provider non supporté'}), 400
        
        return jsonify({
            'valid': is_valid,
            'message': f'API {provider} {"✅ valide" if is_valid else "❌ invalide"}'
        })
        
    except Exception as e:
        logger.error(f"❌ Erreur test API: {e}")
        return jsonify({'error': 'Erreur de test'}), 500

@app.route('/api/upload_document', methods=['POST'])
def api_upload_document():
    """Endpoint d'upload de document"""
    if 'user_id' not in session:
        return jsonify({'error': 'Non authentifié'}), 401
    
    try:
        if 'document' not in request.files:
            return jsonify({'error': 'Aucun fichier fourni'}), 400
        
        file = request.files['document']
        if file.filename == '':
            return jsonify({'error': 'Nom de fichier vide'}), 400
        
        # Vérifier extension
        allowed_extensions = {'txt', 'md'}
        if not ('.' in file.filename and 
                file.filename.rsplit('.', 1)[1].lower() in allowed_extensions):
            return jsonify({
                'error': 'Seuls les fichiers TXT et MD sont supportés'
            }), 400
        
        # Lire contenu
        try:
            content = file.read().decode('utf-8', errors='ignore')
            if len(content) > 10000:
                content = content[:10000] + "\n... (contenu tronqué)"
        except Exception as e:
            logger.error(f"❌ Erreur lecture fichier: {e}")
            return jsonify({'error': 'Impossible de lire le fichier'}), 400
        
        if not content.strip():
            return jsonify({'error': 'Fichier vide'}), 400
        
        logger.info(f"📄 Document uploadé: {file.filename} ({len(content)} chars)")
        
        return jsonify({
            'filename': file.filename,
            'content': content,
            'message': f'Document "{file.filename}" analysé avec succès'
        })
        
    except Exception as e:
        logger.error(f"❌ Erreur upload: {e}")
        logger.error(traceback.format_exc())
        return jsonify({'error': 'Erreur de traitement'}), 500

@app.route('/logout')
def logout():
    """Déconnexion"""
    session.clear()
    return redirect(url_for('index'))

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint non trouvé'}), 404

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"❌ Erreur serveur 500: {error}")
    return jsonify({'error': 'Erreur serveur interne'}), 500

# Point d'entrée principal
if __name__ == '__main__':
    # Initialiser la base de données
    if not init_database():
        logger.error("❌ Impossible d'initialiser la base de données")
        exit(1)
    
    logger.info("🌊 WaveAI v3 Ultimate démarré avec succès")
    
    # Démarrage serveur
    port = int(os.environ.get('PORT', 5000))
    debug_mode = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    
    app.run(
        host='0.0.0.0', 
        port=port, 
        debug=debug_mode,
        threaded=True
    )