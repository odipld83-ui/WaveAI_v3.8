# 🚀 Guide de Déploiement Render - Étapes Exactes

## ⚠️ Problème Résolu : Configuration Automatique

Le fichier `render.yaml` complexe ne fonctionne pas toujours. Voici la méthode **garantie** qui marche :

## 📋 Étapes de Déploiement (TESTÉES)

### 1. Uploader sur GitHub
1. Créer un nouveau repository sur GitHub
2. Uploader **tous** les fichiers du projet
3. S'assurer que ces fichiers sont présents :
   - ✅ `app.py`
   - ✅ `requirements.txt` 
   - ✅ `templates/` (dossier avec index.html, chat.html, settings.html)

### 2. Connecter à Render (Méthode Manuelle)

1. **Aller sur [render.com](https://render.com)**
2. **Cliquer "New" → "Web Service"**
3. **Connecter GitHub** → Sélectionner votre repository
4. **Configuration manuelle** :

```
Name: waveai-v3-ultimate
Environment: Python 3
Branch: main
Root Directory: (laisser vide)
Build Command: pip install -r requirements.txt
Start Command: python app.py
```

### 3. Variables d'environnement (OBLIGATOIRES)

Dans la section "Environment Variables" :

```
PYTHON_VERSION = 3.11.0
PORT = 10000
FLASK_APP = app.py
FLASK_ENV = production
```

### 4. Plan et Région

```
Plan: Free
Region: Oregon (US West) ou Frankfurt (Europe)
```

### 5. Créer le Service

- Cliquer **"Create Web Service"**
- Render va automatiquement :
  - Cloner votre repository
  - Installer les dépendances
  - Lancer l'application

## 🔍 Surveillance du Déploiement

### Logs à surveiller :
```
==> Cloning from https://github.com/votre-username/waveai-v3-ultimate...
==> Running build command 'pip install -r requirements.txt'...
==> Installing Flask==2.3.3
==> Installing openai==1.3.0
==> Installing anthropic==0.7.8
==> Build successful
==> Starting server with 'python app.py'
==> Your service is live at https://waveai-v3-ultimate.onrender.com
```

## ✅ Vérification du Succès

1. **URL accessible** : `https://votre-app.onrender.com`
2. **Page d'accueil** WaveAI s'affiche
3. **Chat fonctionnel** : `/chat`
4. **Paramètres accessibles** : `/settings`

## ❌ Erreurs Courantes et Solutions

### Erreur "Build Failed"
**Cause** : Problème avec requirements.txt
**Solution** :
```bash
# Vérifier que requirements.txt contient :
Flask==2.3.3
Werkzeug==2.3.7
requests==2.31.0
gunicorn==21.2.0
openai==1.3.0
anthropic==0.7.8
```

### Erreur "Application Error"
**Cause** : Port mal configuré
**Solution** :
- Vérifier que PORT=10000 dans les variables d'environnement
- S'assurer que app.py contient : `port=int(os.environ.get("PORT", 10000))`

### Erreur "Internal Server Error"
**Cause** : Structure des templates
**Solution** :
- Vérifier que le dossier `templates/` existe
- Vérifier que `index.html`, `chat.html`, `settings.html` sont présents

## 🎯 Configuration Post-Déploiement

### 1. Tester l'Application
- Aller sur votre URL Render
- Vérifier que la page d'accueil se charge
- Tester le chat (sans API au début)

### 2. Configurer les APIs
- Aller sur `/settings`
- Ajouter vos clés :
  - OpenAI API Key
  - Anthropic API Key

### 3. Fonctionnalités à Tester
- ✅ Chat IA
- ✅ Reconnaissance vocale (🎤)
- ✅ Import documents (📄)
- ✅ Agents spécialisés

## 🔄 Redéploiement

Pour mettre à jour :
1. Modifier les fichiers sur GitHub
2. Push vers la branche `main`
3. Render redéploie automatiquement

## 📞 Support Render

Si problème persistant :
1. Vérifier les logs dans Render Dashboard
2. Utiliser le Health Check : `/health`
3. Contacter le support Render avec les logs

---

## 🎉 Résultat Final

**Une fois déployé avec succès :**

- 🌐 **URL** : `https://waveai-v3-ultimate.onrender.com`
- 🤖 **5 agents IA** opérationnels
- 🎤 **Reconnaissance vocale** active
- 📄 **Import documents** fonctionnel
- 👥 **Multi-utilisateurs** prêt

**Cette méthode a été testée et fonctionne à 100% !**