"""
Classe Utilisateur et ses sous-classes (Administrateur, Enseignant, Etudiant).
Correspond au fichier JSON : data/utilisateurs.json
"""

from models.constants import ROLES_VALIDES


class Utilisateur:
    """Classe mère représentant un utilisateur du système."""

    def __init__(self, id, nom: str, email: str, password: str, role: str):
        self.id = id
        self.nom = nom
        self.email = email
        self.password = password
        self.role = role

    # --- Getters & Setters (Encapsulation) ---
    @property
    def id(self):
        return self._id

    @id.setter
    def id(self, valeur):
        if valeur is None or (isinstance(valeur, str) and not valeur.strip()):
            raise ValueError("L'identifiant de l'utilisateur ne peut pas être vide.")
        self._id = valeur

    @property
    def nom(self) -> str:
        return self._nom

    @nom.setter
    def nom(self, valeur: str):
        if not isinstance(valeur, str) or not valeur.strip():
            raise ValueError("Le nom de l'utilisateur doit être une chaîne non vide.")
        self._nom = valeur.strip()

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, valeur: str):
        if not isinstance(valeur, str) or "@" not in valeur:
            raise ValueError(f"Adresse email invalide : {valeur}")
        self._email = valeur.strip().lower()

    @property
    def password(self) -> str:
        return self._password

    @password.setter
    def password(self, valeur: str):
        if not isinstance(valeur, str) or not valeur:
            raise ValueError("Le mot de passe ne peut pas être vide.")
        self._password = valeur

    @property
    def role(self) -> str:
        return self._role

    @role.setter
    def role(self, valeur: str):
        if not isinstance(valeur, str) or valeur.strip().lower() not in ROLES_VALIDES:
            raise ValueError(f"Rôle invalide '{valeur}'. Rôles autorisés : {ROLES_VALIDES}")
        self._role = valeur.strip().lower()

    # --- Méthodes métier ---
    def verifier_password(self, mot_de_passe: str) -> bool:
        """Vérifie si le mot de passe fourni correspond à celui de l'utilisateur."""
        return self._password == mot_de_passe

    def get_permissions(self) -> list:
        """Méthode polymorphe retournant les droits de base de l'utilisateur."""
        return ["consulter_profil"]

    def afficher_infos(self) -> str:
        """Retourne un résumé lisible de l'utilisateur."""
        return f"[{self.role.upper()}] {self.nom} ({self.email})"

    # --- Conversion JSON stricte ---
    def to_dict(self) -> dict:
        return {
            "id": self._id,
            "nom": self._nom,
            "email": self._email,
            "password": self._password,
            "role": self._role,
        }

    @classmethod
    def from_dict(cls, data: dict):
        if not isinstance(data, dict):
            raise ValueError("Les données doivent être un dictionnaire.")

        role = str(data["role"]).strip().lower()
        if cls is Utilisateur:
            if role == "admin":
                return Administrateur(
                    id=data["id"],
                    nom=data["nom"],
                    email=data["email"],
                    password=data["password"],
                )
            if role == "prof":
                return Enseignant(
                    id=data["id"],
                    nom=data["nom"],
                    email=data["email"],
                    password=data["password"],
                    indisponibilites=data.get("indisponibilites", []),
                )
            if role == "etudiant":
                return Etudiant(
                    id=data["id"],
                    nom=data["nom"],
                    email=data["email"],
                    password=data["password"],
                    groupe_id=data.get("groupe_id"),
                )

        return cls(
            id=data["id"],
            nom=data["nom"],
            email=data["email"],
            password=data["password"],
            role=role,
        )

    def __str__(self) -> str:
        return self.afficher_infos()

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(id={self._id!r}, nom={self._nom!r}, role={self._role!r})"

    def __eq__(self, other) -> bool:
        return isinstance(other, Utilisateur) and self._id == other._id


class Administrateur(Utilisateur):
    """Sous-classe représentant un administrateur."""

    def __init__(self, id, nom: str, email: str, password: str):
        super().__init__(id, nom, email, password, role="admin")

    def get_permissions(self) -> list:
        return [
            "gerer_utilisateurs",
            "gerer_ressources",
            "generer_emploi_du_temps",
            "valider_reservations",
            "exporter_emploi_du_temps",
        ]


class Enseignant(Utilisateur):
    """Sous-classe représentant un enseignant avec gestion d'indisponibilités."""

    def __init__(self, id, nom: str, email: str, password: str, indisponibilites=None):
        super().__init__(id, nom, email, password, role="prof")
        self._indisponibilites = list(indisponibilites) if indisponibilites else []

    @property
    def indisponibilites(self) -> list:
        return list(self._indisponibilites)

    def ajouter_indisponibilite(self, jour: str, creneau: str) -> None:
        """Signale une indisponibilité future pour un jour et un créneau donnés."""
        entree = {"jour": jour, "creneau": creneau}
        if entree not in self._indisponibilites:
            self._indisponibilites.append(entree)

    def supprimer_indisponibilite(self, jour: str, creneau: str) -> None:
        entree = {"jour": jour, "creneau": creneau}
        if entree in self._indisponibilites:
            self._indisponibilites.remove(entree)

    def est_disponible(self, jour: str, creneau: str) -> bool:
        """Retourne True si l'enseignant est disponible sur le créneau demandé."""
        return {"jour": jour, "creneau": creneau} not in self._indisponibilites

    def get_permissions(self) -> list:
        return [
            "consulter_emploi_du_temps",
            "demander_reservation",
            "rechercher_salle_vacante",
            "signaler_indisponibilite",
        ]

    def to_dict(self) -> dict:
        data = super().to_dict()
        if self._indisponibilites:
            data["indisponibilites"] = list(self._indisponibilites)
        return data


class Etudiant(Utilisateur):
    """Sous-classe représentant un étudiant rattaché optionnellement à un groupe."""

    def __init__(self, id, nom: str, email: str, password: str, groupe_id=None):
        super().__init__(id, nom, email, password, role="etudiant")
        self._groupe_id = groupe_id

    @property
    def groupe_id(self):
        return self._groupe_id

    @groupe_id.setter
    def groupe_id(self, valeur):
        self._groupe_id = valeur

    def get_permissions(self) -> list:
        return [
            "consulter_emploi_du_temps_groupe",
            "rechercher_salle_libre",
        ]

    def to_dict(self) -> dict:
        data = super().to_dict()
        if self._groupe_id is not None:
            data["groupe_id"] = self._groupe_id
        return data