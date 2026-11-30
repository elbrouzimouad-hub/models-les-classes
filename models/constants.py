"""
Constantes communes du projet (conformes au Contrat d'Intégration Technique).
"""

ROLES_VALIDES = ("admin", "prof", "etudiant")

TYPES_SALLES = ("cours", "tp", "amphi")

TYPES_SEANCES = ("cours", "td", "tp", "examen")

JOURS_VALIDES = (
    "Lundi",
    "Mardi",
    "Mercredi",
    "Jeudi",
    "Vendredi",
    "Samedi",
)

CRENEAUX_STANDARDS = (
    "08:30-10:00",
    "10:15-11:45",
    "14:30-16:00",
    "16:15-17:45",
)

STATUTS_RESERVATION = ("en_attente", "validee", "rejetee")