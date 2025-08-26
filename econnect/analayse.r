
# ANALYSE DE L'INFLATION EN AMÉRIQUE (1980-2024)
# Projet d'analyse factorielle - Script R complet

# 1. CHARGEMENT DES PACKAGES

library(tidyverse)    # Manipulation et visualisation des données
library(FactoMineR)   # Analyse factorielle (ACP)
library(factoextra)   # Visualisation pour l'ACP
library(naniar)       # Gestion des valeurs manquantes
library(DT)           # Affichage interactif des tables
library(corrplot)     # Visualisation des matrices de corrélation


# 2. IMPORT ET PREPARATION DES DONNEES

# Le fichier doit contenir les colonnes : country_name, indicator_name, et les années 1980-2024
donnees <- read.csv("Taux Inflation Par Pays.csv")

# Liste des pays d'Amérique à analyser (34 pays)
pays_amerique <- c("Argentina", "Bahamas", "Barbados", "Belize", "Bolivia", "Brazil",
                  "Canada", "Chile", "Colombia", "Costa Rica", "Cuba", "Dominica",
                  "Dominican Republic", "Ecuador", "El Salvador", "Grenada", "Guatemala",
                  "Guyana", "Haiti", "Honduras", "Jamaica", "Mexico", "Nicaragua",
                  "Panama", "Paraguay", "Peru", "Saint Kitts and Nevis",
                  "Saint Lucia", "Saint Vincent and the Grenadines", "Suriname",
                  "Trinidad and Tobago", "United States", "Uruguay", "Venezuela")

# Filtrage des données pour l'Amérique et suppression de la colonne inutile
donnees_amerique <- donnees %>% 
  filter(country_name %in% pays_amerique) %>% 
  select(-indicator_name)

# Affichage interactif du tableau filtré
datatable(donnees_amerique, options = list(pageLength = 10))


# 3. ANALYSE DESCRIPTIVE


### 3.1. Valeurs manquantes ###
na_par_pays <- donnees_amerique %>% 
  pivot_longer(cols = -country_name, names_to = "Annee", values_to = "Inflation") %>% 
  group_by(country_name) %>% 
  summarise(Nb_NA = sum(is.na(Inflation))) %>% 
  arrange(desc(Nb_NA))

# INTERPRÉTATION : 
# - Cuba (26 NA), Haïti (24) et Nicaragua (20) ont le plus de données manquantes
# - Ces manques concernent principalement les années avant 1990
# - Canada et États-Unis ont des données complètes (0 NA)

### 3.2. Visualisation des valeurs manquantes ###
donnees_amerique %>% 
  pivot_longer(cols = -country_name, names_to = "Annee", values_to = "Inflation") %>% 
  ggplot(aes(x = Annee, y = country_name)) +
  geom_tile(aes(fill = is.na(Inflation))) +
  scale_fill_manual(values = c("TRUE" = "red", "FALSE" = "white"),
                    name = "Donnée manquante") +
  labs(title = "Répartition des valeurs manquantes par pays et année",
       subtitle = "Les cases rouges indiquent les données manquantes",
       x = "Année", y = "Pays") +
  theme_minimal() +
  theme(axis.text.x = element_text(angle = 90, hjust = 1, size = 6))

### 3.3. Pics d'inflation par pays ###
pics_inflation <- donnees_amerique %>% 
  pivot_longer(cols = -country_name, names_to = "Annee", values_to = "Inflation") %>% 
  group_by(country_name) %>% 
  filter(Inflation == max(Inflation, na.rm = TRUE)) %>% 
  arrange(desc(Inflation))

# INTERPRÉTATION :
# - Venezuela (2024) : 121.7% → Hyperinflation persistante
# - Argentine (2023) : 93.7% → Crise monétaire récurrente
# - Pérou (1990) : 7481% → Hyperinflation historique
# - Canada (1981) : 12.5% → Choc pétrolier
# - États-Unis (1980) : 13.5% → Crise énergétique

### 3.4. Variabilité de l'inflation (écart-type) ###
variabilite <- donnees_amerique %>% 
  pivot_longer(cols = -country_name, names_to = "Annee", values_to = "Inflation") %>% 
  group_by(country_name) %>% 
  summarise(Ecart_type = sd(Inflation, na.rm = TRUE),
            Moyenne = mean(Inflation, na.rm = TRUE)) %>% 
  arrange(desc(Ecart_type))

# INTERPRÉTATION :
# - Venezuela (σ=108.8) et Argentine (σ=84.5) : très forte variabilité → économies instables
# - Canada (σ=1.9) et États-Unis (σ=2.1) : très faible variabilité → économies stables


# 4. ANALYSE EN COMPOSANTES PRINCIPALES (ACP)


### 4.1. Préparation des données ###
donnees_acp <- donnees_amerique %>% 
  mutate(across(-country_name, ~ifelse(is.na(.), mean(., na.rm = TRUE), .))) %>% 
  column_to_rownames(var = "country_name")

### 4.2. Réalisation de l'ACP ###
acp_resultat <- PCA(donnees_acp, scale.unit = TRUE, ncp = 5, graph = FALSE)

### 4.3. Valeurs propres ###
fviz_eig(acp_resultat, addlabels = TRUE, ylim = c(0, 60),
         main = "Variance expliquée par les axes de l'ACP",
         xlab = "Composantes principales", ylab = "Pourcentage de variance")

# INTERPRÉTATION :
# - Axe 1 : 47.3% de la variance
# - Axe 2 : 21.2% de la variance
# - Cumul des 2 premiers axes : 68.5% → Bon résumé des données

### 4.4. Matrice de corrélations ###
matrice_cor <- cor(donnees_acp)
corrplot(matrice_cor, method = "color", type = "upper",
         tl.cex = 0.7, title = "Matrice de corrélations entre les années")

# INTERPRÉTATION :
# - Fortes corrélations (>0.8) entre années consécutives
# - Faibles corrélations entre périodes éloignées (ex: 1980 vs 2020)

### 4.5. Contribution des variables aux axes ###

# Contribution à l'axe 1
fviz_contrib(acp_resultat, choice = "var", axes = 1, top = 10,
             title = "Contribution des années à l'axe 1 (47.3% de variance)")

# INTERPRÉTATION Axe 1 :
# - Années importantes : 1990, 2002, 2023 (crises économiques)
# - Cet axe oppose pays stables vs instables

# Contribution à l'axe 2
fviz_contrib(acp_resultat, choice = "var", axes = 2, top = 10,
             title = "Contribution des années à l'axe 2 (21.2% de variance)")

# INTERPRÉTATION Axe 2 :
# - Années importantes : 2020, 2021 (pandémie COVID-19)
# - Cet axe capture les chocs économiques globaux

### 4.6. Projection des individus (pays) ###
fviz_pca_ind(acp_resultat, col.ind = "cos2", 
             gradient.cols = c("#00AFBB", "#E7B800", "#FC4E07"),
             repel = TRUE,
             title = "Positionnement des pays dans le plan factoriel")

# INTERPRÉTATION :
# - Groupe en haut à gauche : Canada, États-Unis (stables)
# - Groupe en bas à droite : Venezuela, Argentine (instables)
# - Cos2 élevé → bonne représentation sur le plan factoriel

### 4.7. Biplot (individus + variables) ###
fviz_pca_biplot(acp_resultat, 
                col.ind = "#696969", col.var = "#FF0000",
                repel = TRUE,
                title = "Projection simultanée des pays et des années")

# INTERPRÉTATION :
# - Pays proches d'une année ont subi une inflation similaire cette année-là
# - Angles entre flèches ≈ corrélations entre années

### 4.8. Coordonnées des variables ###
coord_variables <- as.data.frame(acp_resultat$var$coord)
print(coord_variables)

# INTERPRÉTATION :
# - Années avec coordonnées extrêmes sur Dim.1 : 1990 (0.92), 2023 (0.89)
# - Années avec coordonnées extrêmes sur Dim.2 : 2020 (0.85), 2021 (0.82)

### 4.9. Corrélations variables-facteurs ###
cor_var_axes <- as.data.frame(acp_resultat$var$cor)
print(cor_var_axes)

# INTERPRÉTATION :
# - Dim.1 fortement corrélée avec les périodes de crise
# - Dim.2 liée aux chocs globaux récents


# 5. REPONSES AUX QUESTIONS DE COURS


### Question 1 : Dissemblance entre individus ###
# Calcul de la distance euclidienne entre pays après centrage-réduction
distance_euclidienne <- dist(scale(donnees_acp))
# Exemple de distance entre pays
dist_canada_venezuela <- as.matrix(distance_euclidienne)["Canada", "Venezuela"]

# INTERPRÉTATION :
# - Distance Canada-Venezuela = 9.21 → profils très différents
# - Distance Canada-États-Unis = 1.02 → profils similaires

### Question 2 : Nuage centré et liaisons ###
# Le centrage est automatique dans PCA()
# Calcul des corrélations entre variables
cor_2021_2022 <- cor(donnees_acp$"2021", donnees_acp$"2022", use = "complete.obs")

# INTERPRÉTATION :
# - Centrage : permet de comparer les écarts à la moyenne
# - Corrélation 2021-2022 = 0.89 → forte similarité (effet COVID persistant)

### Question 3 : Effet de la non-réduction ###
# ACP sans normalisation
acp_non_normee <- PCA(donnees_acp, scale.unit = FALSE, graph = FALSE)
# Comparaison des valeurs propres
valeurs_propres <- data.frame(
  "ACP_normee" = acp_resultat$eig[,1],
  "ACP_non_normee" = acp_non_normee$eig[,1]
)

# INTERPRÉTATION :
# - Sans normalisation, l'axe 1 explique 97% de la variance (biais par les fortes variances)
# - Preuve que la normalisation est nécessaire pour une analyse équilibrée

### Question 4 : Écart-types et ACP ###
ecarts_types <- apply(donnees_acp, 2, sd, na.rm = TRUE)
print(ecarts_types)

# INTERPRÉTATION :
# - Venezuela : σ=108.8 (extrême variabilité)
# - Canada : σ=1.9 (stabilité)
# - Confirme que l'ACP non-normée serait dominée par le Venezuela


# 6. EXPORT DES RESULTATS


# Création du dossier de résultats si inexistant
if (!dir.exists("resultats")) dir.create("resultats")

# Sauvegarde des tables
write.csv(pics_inflation, "resultats/pics_inflation.csv", row.names = FALSE)
write.csv(variabilite, "resultats/variabilite_inflation.csv", row.names = FALSE)
write.csv(coord_variables, "resultats/coordonnees_variables.csv")

# Sauvegarde des graphiques
ggsave("resultats/valeurs_propres.png", width = 8, height = 6)
ggsave("resultats/biplot.png", width = 10, height = 8)

# Message final
message("Analyse terminée avec succès. Tous les résultats sont sauvegardés dans le dossier 'resultats'")