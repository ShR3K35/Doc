# 📺 Présentation DV360 - Intégration complète

Présentation Slidev générée à partir de la documentation Confluence.

## 🚀 Démarrage rapide

### Installation

```bash
npm install
```

### Lancement en mode développement

```bash
npm run dev
```

La présentation sera accessible sur `http://localhost:3030`

## 📖 Navigation

- **Espace** ou **Flèche droite** : Slide suivante
- **Shift + Espace** ou **Flèche gauche** : Slide précédente
- **Flèche haut/bas** : Navigation dans les fragments (animations)
- **O** : Aperçu de toutes les slides
- **D** : Mode sombre/clair
- **G** : Aller à une slide spécifique
- **F** : Mode plein écran
- **P** : Mode présentateur (avec notes)

## 🎨 Fonctionnalités

- ✅ **Diagramme Mermaid** : Workflow de création automatique
- ✅ **Syntax highlighting** : Code JSON, PHP, HTTP
- ✅ **Animations** : Transitions et fragments `<v-click>`
- ✅ **Thème moderne** : Seriph (professionnel)
- ✅ **Mode présentateur** : Avec chronomètre et notes

## 📦 Export

### Export en PDF

```bash
npm run export
```

Le PDF sera généré dans `./slides-export.pdf`

### Export en SPA (Single Page Application)

```bash
npm run build
```

Les fichiers statiques seront dans `./dist`

## 📝 Structure

```
dv360-presentation/
├── slides.md          # Contenu de la présentation
├── package.json       # Dépendances npm
└── README.md         # Ce fichier
```

## 🔧 Personnalisation

Pour modifier la présentation, édite le fichier `slides.md` :

- Chaque slide est séparée par `---`
- Utilise les layouts disponibles : `default`, `center`, `two-cols`, etc.
- Ajoute des animations avec `<v-click>` ou `<v-clicks>`
- Change le thème dans le frontmatter (ligne 2)

## 📚 Documentation

- [Slidev Documentation](https://sli.dev/)
- [Thèmes disponibles](https://sli.dev/themes/gallery.html)
- [Layouts](https://sli.dev/builtin/layouts.html)

## 🔗 Source

Documentation Confluence : [DV360 - Intégration complète](https://additi.atlassian.net/wiki/spaces/GDLD/pages/3828678766/)
