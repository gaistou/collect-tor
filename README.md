# collector

Collecte et formatage des données collector : https://metrics.torproject.org/collector.html

Le script :
* télécharge les consensus, server descriptors, extra-infos ;
* lit les fichiers téléchargés pour formater les champs intéressants dans un fichier csv ;
* convertit les fichiers csv en format 'json onionoo-like'

Toutes les données arriveront dans le dossier spécifié en paramètre "output_dir".

Les fichiers json seront crées dans <output_dir>/results

/!\ Le résultat prendra environ 35 Go de données par mois téléchargé 

## usage

```
python3 main.py download --output_dir=<dossier d'output> --year=<année> --month=<mois> --day=<jour>
```

Pour télécharger une année entière, laisser month et day à 0. Pour télécharger un mois entier, laisser day à 0.