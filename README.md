# CloudSOC · Détection des menaces sur AWS

**Raoui Abdelkamel et Mohammed Yasser Cheddad** · EMSI · Sécurité cloud · 2026–2027

[Lire le rapport de 27 pages](rapport/Rapport-CloudSOC.pdf) · [Consulter les 17 captures commentées](rapport/Annexe-CloudSOC.pdf)

Ce laboratoire étudie comment retrouver une opération AWS dans Wazuh, puis déterminer les vérifications à effectuer avant de conclure à un incident. Deux instances Ubuntu à Paris transmettent les événements à un gestionnaire Wazuh local.

## Architecture

- [Terraform](terraform) décrit le réseau, les instances EC2, les rôles IAM, le stockage S3, CloudTrail et VPC Flow Logs.
- [Collecte et détection](siem) regroupe les scripts des agents, la configuration de Falco et les [17 règles Wazuh](siem/rules/cloud_rules.xml).
- [Triage](soar/triage.py) produit des fiches locales sans modifier les ressources AWS. Les notifications Telegram sont facultatives et nécessitent une configuration locale exclue du dépôt.

## Résultats du laboratoire

| Vérification | Résultat observé |
| --- | --- |
| Collecte du 23 décembre 2026 | 381 documents CloudTrail et 6 659 documents réseau |
| Essais synthétiques | 9 identifiants de règles conformes aux attentes |
| Campagne du 24 décembre | 9 fiches de triage concernant 6 règles |

![Résultats des tests Wazuh](rapport/captures/11-detections.jpg)

Une fiche signale une opération à examiner. La campagne ne permet pas de mesurer le taux global de détection. La création de dossiers dans TheHive reste à valider.

## Utilisation

Pour consulter les résultats, ouvrir les deux PDF. Pour examiner les tests, commencer par [l’événement fictif](siem/tests/sample_createaccesskey.json) et [le script de validation](siem/test.py). Son exécution suppose un gestionnaire Wazuh local configuré avec les règles du projet.

Les identifiants, les clés SSH, les paramètres privés, les fiches brutes et l’état Terraform sont exclus. Avant tout déploiement, examiner les [variables](terraform/variables.tf), les droits IAM et le plan Terraform. Les ressources AWS peuvent être facturées. Le budget de 10 USD ne plafonne pas les dépenses.
