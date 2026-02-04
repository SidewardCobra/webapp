# Analyse : Écart entre le projet actuel et le document de scénarisation FYC

## Ce qui est conforme

| Élément scénarisation | État actuel |
|----------------------|-------------|
| Symbolisation empreinte → alphabet Σ | ✅ Minuties → E (terminaison), B (bifurcation) |
| Mot w sur Σ, tri gauche-droite | ✅ Tri par abscisse x |
| DFA sur séquence de symboles | ✅ DFA avec états S0, S1, S2, ACCEPT, REJECT |
| Seuil d'acceptation ajustable | ✅ Slider seuil pour décision biométrique |
| Chaîne Image → Symboles → Automate → Décision | ✅ Affiché sur la page Vérification |
| Extraction réelle de minuties (Karanraj06) | ✅ Pas de données mockées |

---

## Ce qui ne va pas ou est peu logique

### 1. **~~Pas de~~ distance d'édition (Séance 6) — ✅ Corrigé**

**Scénarisation :**  
> TP Python : simulateur avec **distance d'édition**, pondération, **score d'acceptation**, tolérance + ajustement d'un seuil

**Actuel :** Module `edit_distance.py` : distance de Levenshtein sur les mots sonde/référence. Score = 1 − (distance / max(|w₁|, |w₂|)). Affiché dans la carte 1 (Alphabet & Mot).

---

### 2. **DFA arbitraire, peu justifié**

**Scénarisation :**  
> TP Python : **reconnaître des séquences valides d'empreinte** (DFA codé)

**Actuel :** Le DFA accepte un pattern fixe (ex. E → S1, B → S2, E → ACCEPT). Aucun lien explicite avec une structure « valide » d’empreinte.

**Problème :** Le DFA n’est pas présenté comme une modélisation de motifs d’empreintes valides. Il ressemble à un exemple générique.

---

### 3. **Pas d’automate pondéré**

**Scénarisation :**  
> Du scan d’empreinte à l’**automate pondéré**  
> Matching flou avec **pondération**, score d’acceptation, tolérance

**Actuel :** DFA classique (acceptation binaire), pas de poids sur les transitions.

**Problème :** Les automates pondérés correspondent mieux à un « matching flou » et à un score d’acceptation graduel, comme dans la scénarisation.

---

### 4. **Deux chaînes de décision peu reliées**

**Actuel :**
- Décision 1 : DFA sur le mot (ACCEPTÉ / REJETÉ)
- Décision 2 : Matching sur coordonnées de minuties (CORRESPONDANCE / NON_CORRESPONDANCE)

**Problème :** Le matching flou du document devrait plutôt s’appliquer aux **mots** (distance d’édition) pour rester cohérent avec les langages formels, et non aux coordonnées brutes.

---

### 5. **Absence d’expression régulière (Séance 4)**

**Scénarisation :**  
> Faire le lien **regex ↔ automates**

**Actuel :** Pas de lien affiché entre le langage reconnu et une expression régulière.

**Problème :** Le lien regex ↔ automate n’est pas illustré dans l’appli.

---

### 6. **Ressources pédagogiques prévues mais absentes**

| Ressource scénarisation | Actuel |
|-------------------------|--------|
| JFLAP (simulateur) | ❌ Non intégré |
| Regex101 | ❌ Non intégré |
| Quiz Moodle / QCM | ❌ Hors périmètre de l’app |
| Glossaire interactif | ❌ Absent |
| Jupyter Notebooks / Colab | ❌ Non fourni |

---

### 7. **Évaluation projet final**

**Scénarisation :**
- Automate **ou** matching flou
- Justification du modèle
- Pertinence des choix (alphabet, transitions, seuils)

**Actuel :** L’app ne propose pas d’espace pour déposer ou justifier le modèle, ni d’expliciter les choix (alphabet, transitions, seuils).

---

## Recommandations pour se rapprocher de la scénarisation

1. **Ajouter un matching par distance d’édition** sur les mots (sonde vs référence) et l’afficher à côté du matching par coordonnées.
2. **Justifier le DFA** : expliquer en quoi le pattern modélise des empreintes « valides » (ex. motif minimal de crêtes).
3. **Introduire les automates pondérés** : transitions avec poids, score d’acceptation dérivé des poids.
4. **Afficher l’expression régulière** équivalente au DFA (ex. `E B* E`).
5. **Relier les notions** : chaîne cohérente depuis le scan jusqu’à l’automate pondéré et au matching flou sur les mots.

---

## Synthèse

| Critère | Statut |
|---------|--------|
| Conformité symbolisation | ✅ Bon |
| Conformité DFA de base | ⚠️ Formellement correct, peu justifié |
| Conformité matching flou | ❌ Basé sur coordonnées, pas sur distance d’édition |
| Conformité automates pondérés | ❌ Absent |
| Conformité lien regex | ❌ Absent |
| Conformité ressources (JFLAP, etc.) | ❌ Hors périmètre actuel |
