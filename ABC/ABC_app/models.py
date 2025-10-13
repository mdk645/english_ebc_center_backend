from decimal import Decimal
from django.utils import timezone
from django.db import models

# Create your models here.


from django.contrib.auth.models import AbstractUser
from django.db import models

from django.contrib.auth.models import AbstractUser
from django.db import models
from cloudinary.models import CloudinaryField

class CustomUser(AbstractUser):
    branch = models.ForeignKey(
        'Branch',
        on_delete=models.CASCADE,
        related_name='users_in_branch',
        blank=True,
        null=True  # ⚠️ Important pour Comptable/Admin
    )
    email = models.EmailField(unique=True)

    ROLE_CHOICES = [
        ('scolarite', 'Scolarité'),
        ('enseignant', 'Enseignant'),
        ('comptable', 'Comptable'),
        ('admin', 'Administrateur'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='scolarite')

   
    
    # Ajoute des 'related_name' pour éviter les conflits de relations inversées
    groups = models.ManyToManyField(
        'auth.Group',
        related_name='customuser_groups',  # Nom unique pour la relation inverse
        blank=True
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='customuser_user_permissions',  # Nom unique pour la relation inverse
        blank=True
    )




class Etudiant(models.Model):
    firstName=models.CharField(max_length=100 , null=False)
    username=models.CharField(max_length=40 , null=False)
    dateofBirth=models.DateField(null=False)
    gender=models.CharField(max_length=13 , null=False)
    phone=models.CharField(max_length=100 ,null=False)
    yourProfession=models.CharField(max_length=32 ,null=False)
    livein=models.CharField(max_length=32 ,null=False)
    medicalissues=models.CharField( max_length=32,null=False)
    photo = models.URLField(blank=True, null=True)
    condition = models.URLField(blank=True, null=True)
    date= models.DateField(default=timezone.now)



from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

class Seasson(models.Model):
    name = models.CharField(max_length=40, unique=True)
    date_debut = models.DateField()
    date_fin = models.DateField()
    status = models.BooleanField(default=True)
    branch=models.ForeignKey('Branch', on_delete=models.CASCADE)
    annee = models.PositiveIntegerField(
        editable=False
    )

    def save(self, *args, **kwargs):
        # Remplir automatiquement l’année depuis la date_debut
        if self.date_debut:
            self.annee = self.date_debut.year
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.annee})"



class Language(models.Model):
    name=models.CharField(max_length=40 ,primary_key=True)


class Branch(models.Model):
    nameBranch=models.CharField(max_length=40 , null=False , primary_key=True)

    def __str__(self):
        return self.nameBranch

class LanguageBeanch(models.Model):
    language=models.ForeignKey('Language' , on_delete=models.CASCADE )
    branch=models.ForeignKey('Branch' , on_delete=models.CASCADE )



class Level(models.Model):
    name=models.CharField(max_length=40  ,primary_key=True)
    language=models.ForeignKey('Language' , on_delete=models.CASCADE )

class Matiere(models.Model):
    nameOfMatiere=models.CharField(max_length=15 , primary_key=True)
    language=models.ForeignKey('Language' , on_delete=models.CASCADE )

class MatiereLevel(models.Model):
    matiere=models.ForeignKey('Matiere' , on_delete=models.CASCADE)
    level=models.ForeignKey('Level' , on_delete=models.CASCADE)

class TeacherMatiereClassLevelMoyenneValidate(models.Model):
    matiere=models.ForeignKey('Matiere' , on_delete=models.CASCADE)
    classOflearning=models.ForeignKey('Classes' , on_delete=models.CASCADE)
    moyennValidate=models.FloatField(null=False)

    class Meta:
        unique_together = ('classOflearning', 'matiere')



# class TeacherMatiere(models.Model):
#     matiere=models.ForeignKey('Matiere', on_delete=models.CASCADE)
#     level=models.ForeignKey('Level', on_delete=models.CASCADE)
#     branchteacher=models.ForeignKey('TeacherBranch', on_delete=models.CASCADE)

class TeacherMatiere(models.Model):
    matiere=models.ForeignKey('Matiere', on_delete=models.CASCADE)
    classe=models.ForeignKey('Classes', on_delete=models.CASCADE)
    branchteacher=models.ForeignKey('TeacherBranch', on_delete=models.CASCADE)






class InscrireEtudiantLanguage(models.Model):
    etudiant=models.ForeignKey('Etudiant' , on_delete=models.CASCADE)
    code=models.CharField(max_length=15 , null=True)
    language=models.ForeignKey('Language' , on_delete=models.CASCADE )
    branch=models.ForeignKey('Branch' , on_delete=models.CASCADE )




class LanguageLevelSeassonEtudiant(models.Model):
    idcodeInscrire=models.ForeignKey('InscrireEtudiantLanguage' , on_delete=models.CASCADE)
    # languageLevel=models.ForeignKey('LanguageLevel' , on_delete=models.CASCADE)
    seasson=models.ForeignKey('Seasson' , on_delete=models.CASCADE)
    date= models.DateField(default=timezone.now)
    classOflearning=models.ForeignKey('Classes' , on_delete=models.CASCADE)







class DepartementOfBranch(models.Model):
    departementName=models.CharField(max_length=40 , null=False , primary_key=True)
    branch=models.ForeignKey('Branch' , on_delete=models.CASCADE)

class Time(models.Model):
    codeTime=models.CharField(max_length=40 , null=False)    
    date_debut=models.TimeField()
    date_fin=models.TimeField()
    branch=models.ForeignKey('Branch' , on_delete=models.CASCADE)



class Classes(models.Model):
    code_class=models.CharField(max_length=40 , null=False)
    departement=models.ForeignKey('DepartementOfBranch' , on_delete=models.CASCADE)
    capacite=models.IntegerField(null=False)
    level=models.ForeignKey('Level' , on_delete=models.CASCADE )
    time=models.ForeignKey('Time' , on_delete=models.CASCADE)
    

from django.utils.timezone import now
from django.core.validators import MinValueValidator
class Paiement(models.Model):
    etudiant=models.ForeignKey('Etudiant' , on_delete=models.CASCADE)
    seasson=models.ForeignKey('Seasson' , on_delete=models.CASCADE)
    idInscrire=models.ForeignKey('InscrireEtudiantLanguage' , on_delete=models.CASCADE)
    levelLanguage=models.ForeignKey('LanguageLevelSeassonEtudiant' , on_delete=models.CASCADE)
    date = models.DateField(null=False, default=now)
    prix=prix = models.IntegerField()
    details=models.CharField(max_length=100 , null=True)
    note=models.CharField(max_length=30 , null=True)




class AbscenceEtudiant(models.Model):
    etudiant=models.ForeignKey('Etudiant' , on_delete=models.CASCADE)
    codeInscrireEtd=models.ForeignKey('InscrireEtudiantLanguage' , on_delete=models.CASCADE)
    seasson=models.ForeignKey('Seasson' , on_delete=models.CASCADE)
    matiere=models.ForeignKey('Matiere' , on_delete=models.CASCADE)
    branch=models.ForeignKey('branch' , on_delete=models.CASCADE)
    abscence=models.BooleanField(null=False)
    jours=models.DateTimeField()
    # time=models.ForeignKey('Time' , on_delete=models.CASCADE)
    className=models.ForeignKey('Classes' , on_delete=models.CASCADE)


class Teacher(models.Model):
     fullname=models.CharField(max_length=40 , null=False , unique=True)
     email=models.CharField(max_length=40 , null=False , unique=True)
     phone=models.CharField(max_length=40 , null=False)
    #  photo=models.ImageField(upload_to='photos/', null=False, blank=True)
    #  cv=models.FileField(upload_to='cv/' , null=False , blank=True )
     active=models.BooleanField()
    #  photo = CloudinaryField('photo', blank=True, null=True)
    #  cv = CloudinaryField('cv', blank=True, null=True)
     photo = models.URLField(blank=True, null=True)
     cv = models.URLField(blank=True, null=True)


class TeacherBranch(models.Model):
    branchName=models.ForeignKey('branch' , on_delete=models.CASCADE)
    teacherId=models.ForeignKey('Teacher' , on_delete=models.CASCADE)


class AbscenceTeacher(models.Model):
    teacher=models.ForeignKey('Teacher' , on_delete=models.CASCADE)
    seasson=models.ForeignKey('Seasson' , on_delete=models.CASCADE)
    jours=models.DateTimeField()
    branch=models.ForeignKey('Branch' , on_delete=models.CASCADE)
    matiere=models.ForeignKey('Matiere' , on_delete=models.CASCADE)
    level=models.ForeignKey('Level' , on_delete=models.CASCADE)
    classOflearning=models.ForeignKey('Classes' , on_delete=models.CASCADE)
    presence=models.BooleanField(null=False)
    hours=models.IntegerField(null=False)



class MatierePrixHeure(models.Model):
    matiere=models.ForeignKey('Matiere' , on_delete=models.CASCADE)
    teacherBranch=models.ForeignKey('TeacherBranch' , on_delete=models.CASCADE)
    level=models.ForeignKey('Level' , on_delete=models.CASCADE)
    prixHeure=models.IntegerField()
    




class ResultsOfMatiere(models.Model):
    etudiant=models.ForeignKey('Etudiant' , on_delete=models.CASCADE)
    matiereLevel=models.ForeignKey('MatiereLevel' , on_delete=models.CASCADE)
    seasson=models.ForeignKey('Seasson' , on_delete=models.CASCADE)
    idInscrireEtudiant=models.ForeignKey('InscrireEtudiantLanguage' , on_delete=models.CASCADE)
    noteDevoir=models.FloatField()
    note_tp = models.FloatField(null=True)
    



class TpMatiereLevl(models.Model):
      matiere=models.ForeignKey('Matiere', on_delete=models.CASCADE)
      level=models.ForeignKey('Level' , on_delete=models.CASCADE)
      noteTp=models.FloatField(null=False)


class MatiereFusionGroup(models.Model):
    nom_fusion = models.CharField(max_length=100)  # ex: "COMPREHENSION"
    level = models.ForeignKey('Level', on_delete=models.CASCADE)  # si applicable

class MatiereFusionDetail(models.Model):
    group = models.ForeignKey(MatiereFusionGroup, related_name='matieres', on_delete=models.CASCADE)
    matiere = models.ForeignKey('Matiere', on_delete=models.CASCADE)
    pourcentage = models.FloatField() 
    isPresent=models.BooleanField() 


class ObservationValidation(models.Model):
    level=models.ForeignKey('Level', on_delete=models.CASCADE)
    borneInferieur=models.FloatField()
    borneSuperieur=models.FloatField()
    dicision=models.CharField(max_length=100)

 



class GroupClassAssocieAuTeacher(models.Model):
    className=models.ForeignKey('Classes' , on_delete=models.CASCADE)
    teacher=models.ForeignKey('Teacher' , on_delete=models.CASCADE)
    season = models.ForeignKey(
        'Seasson',
        on_delete=models.CASCADE,
        null=True,       # autorise les valeurs NULL
        blank=True       # optionnel pour les formulaires Django
    )




class ResultsEnseignantPayes(models.Model):
    teacherBranch=models.ForeignKey('TeacherBranch' , on_delete=models.CASCADE)
    seasson=models.ForeignKey('Seasson' , on_delete=models.CASCADE)
    date=models.DateField(null=False, default=now)
    prix=models.IntegerField()
    date_debut = models.DateField(null=False, default=now)
    date_fin = models.DateField(null=False, default=now)


class Budget(models.Model):
    seasson=models.ForeignKey('Seasson' , on_delete=models.CASCADE)
    branch=models.ForeignKey('Branch' , on_delete=models.CASCADE)
    prix = models.IntegerField()

class UpdateBudget(models.Model):
    budget=models.ForeignKey('Budget' , on_delete=models.CASCADE)
    prix=models.IntegerField()
    date=models.DateField(null=False, default=now)
    note=models.CharField(max_length=255 , null=False)


class RetreBudget(models.Model):
    budget=models.ForeignKey('Budget' , on_delete=models.CASCADE)
    retrer = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    date=models.DateField(null=False, default=now)
    note=models.CharField(max_length=255 , null=False)



class PrixPaiementBranchSession(models.Model):
    seasson=models.ForeignKey('Seasson' , on_delete=models.CASCADE )
    branch=models.ForeignKey('Branch' , on_delete=models.CASCADE)
    prix=models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))]
    )



class EnseignantFixe(models.Model):
    teacherBranch=models.ForeignKey('TeacherBranch' , on_delete=models.CASCADE)
    # branch=models.ForeignKey('Branch' , on_delete=models.CASCADE)
    prix=models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.01'))]
    )


# class Travailler(models.Model):
#     nom=models.CharField(max_length=100, null=False)
#     branch=models.ForeignKey('Branch' , on_delete=models.CASCADE)
#     prix=models.IntegerField()

# class PaiemetnTravailler(models.Model):
#     travailler=models.ForeignKey('Travailler' , on_delete=models.CASCADE)
#     seasson=models.ForeignKey('Seasson' , on_delete=models.CASCADE)
#     date=models.DateField(null=False, default=now)      
#     prix=models.IntegerField()


class Responsable(models.Model):
    nom=models.CharField(max_length=100, null=False)
    phone=models.IntegerField()
    


class ResponsableBranch(models.Model):
    respo=models.ForeignKey('Responsable' , on_delete=models.CASCADE)
    branch=models.ForeignKey('Branch' , on_delete=models.CASCADE)
    pourcentage = models.FloatField(null=False)
    active=models.BooleanField()

    

# class PourcentageResp(models.Model):
#     respo=models.ForeignKey('Responsable' , on_delete=models.CASCADE)
#     pourcentage=models.FloatField()





class PaiementResponsable(models.Model):
    respoBranch=models.ForeignKey('ResponsableBranch' , on_delete=models.CASCADE)
    prix = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    date=models.DateField(null=False, default=now)
    seasson=models.ForeignKey('Seasson' , on_delete=models.CASCADE)




class ExamResult(models.Model):
    student_code = models.CharField(max_length=100)
    student_name = models.CharField(max_length=100)
    level = models.CharField(max_length=50)
    class_name = models.ForeignKey('Classes', on_delete=models.CASCADE)
    moyenne = models.FloatField()
    observation = models.CharField(max_length=255)
    language = models.CharField(max_length=50)
    seasson=models.ForeignKey('Seasson' ,on_delete=models.CASCADE )
    matieres = models.JSONField()  # Contient les matières et leurs notes
    # date_created = models.DateTimeField(auto_now_add=True)
    valider=models.BooleanField(default=False , null=False)

   
