# 🌊 WaveAI v3 Ultimate

## 🚀 Déploiement Rapide sur Render

### Configuration GitHub Required

⚠️ **Important** : Remplacez `VOTRE-USERNAME` par votre nom d'utilisateur GitHub réel dans les liens ci-dessous.

### Option 1 : Déploiement Manuel Render (RECOMMANDÉ)

1. **Créer le Web Service**
   - Aller sur [render.com](https://render.com)
   - Cliquer "New" → "Web Service"
   - Connecter votre repository GitHub
   - Sélectionner votre repository `waveai-v3-ultimate`

2. **Configuration Render**
   ```
   Name: waveai-v3-ultimate
   Environment: Python 3
   Build Command: pip install -r requirements.txt
   Start Command: python app.py
   ```

3. **Variables d'environnement**
   ```
   PYTHON_VERSION = 3.11.0
   PORT = 10000
   FLASK_APP = app.py
   FLASK_ENV = production
   ```

4. **Déployer**
   - Cliquer "Create Web Service"
   - Render installera automatiquement les dépendances
   - L'application sera disponible à votre URL Render

## ✨ Fonctionnalités

- 🤖 **5 Agents IA Spécialisés** : Alex, Lina, Marco, Sofia, Kai
- 🎤 **Reconnaissance Vocale** intégrée
- 📄 **Import Documents** avancé
- 🔄 **IA Hors Ligne** avec Hugging Face
- 👥 **Multi-utilisateurs** avec authentification
- 🌐 **APIs Multiples** : OpenAI + Anthropic + Llama

## 🔧 Configuration Post-Déploiement

1. Aller sur votre URL Render
2. Cliquer "Paramètres"
3. Ajouter vos clés API :
   - OpenAI API Key
   - Anthropic API Key

## 📋 Structure

```
waveai-v3-ultimate/
├── app.py              # Application principale
├── requirements.txt    # Dépendances Python
├── templates/          # Interface utilisateur
│   ├── index.html     # Page d'accueil
│   ├── chat.html      # Interface de chat
│   └── settings.html  # Configuration
├── render.yaml        # Configuration Render
└── README.md          # Ce fichier
```

## 🛠️ Développement Local

```bash
# Cloner le repository (remplacez VOTRE-USERNAME)
git clone https://github.com/VOTRE-USERNAME/waveai-v3-ultimate.git
cd waveai-v3-ultimate

# Installer les dépendances
pip install -r requirements.txt

# Lancer l'application
python app.py
```

## 📞 Support

En cas de problème :
1. Vérifier les logs Render
2. S'assurer que toutes les dépendances sont installées
3. Vérifier que le port 10000 est configuré

---

**Développé avec ❤️ pour une expérience IA optimale**