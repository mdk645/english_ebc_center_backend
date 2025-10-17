
from datetime import date, datetime
from decimal import ROUND_HALF_EVEN
from .models import AbscenceEtudiant, AbscenceTeacher, Branch, Budget, Classes, CustomUser, DepartementOfBranch, EnseignantFixe, Etudiant, ExamResult, GroupClassAssocieAuTeacher, InscrireEtudiantLanguage, Language, LanguageBeanch, LanguageLevelSeassonEtudiant, Level, Matiere, MatiereFusionDetail, MatiereFusionGroup, MatiereLevel, MatierePrixHeure, Paiement, PaiementResponsable, PrixPaiementBranchSession, Responsable, ResponsableBranch, ResultsEnseignantPayes, ResultsOfMatiere, Seasson, Teacher, TeacherBranch, TeacherMatiere, TeacherMatiereClassLevelMoyenneValidate, Time, RetreBudget, TpMatiereLevl, UpdateBudget
from rest_framework import serializers

class EtudiantSerializer(serializers.ModelSerializer):
    class Meta:
        model=Etudiant
        fields='__all__'



class EtudiantGenererListAbsSerializer(serializers.ModelSerializer):
    id=serializers.CharField(source='idcodeInscrire.code')
    firstName=serializers.CharField(source='idcodeInscrire.etudiant.firstName')
    username=serializers.CharField(source='idcodeInscrire.etudiant.username')
    class Meta:
        model=LanguageLevelSeassonEtudiant
        fields=['firstName','username','id']


from rest_framework import serializers
from .models import InscrireEtudiantLanguage, Etudiant, Language

class InscrireEtudiantLanguageSerializer(serializers.ModelSerializer):
    class Meta:
        model = InscrireEtudiantLanguage
        fields = '__all__'

    def validate(self, attrs):
        etudiant = attrs.get('etudiant')
        language = attrs.get('language')
        code = attrs.get('code')
        branch = attrs.get('branch')

        # Vérifier si l'étudiant existe
        try:
            cherhcerEtudiant = Etudiant.objects.get(id=etudiant.id)
        except Etudiant.DoesNotExist:
            raise serializers.ValidationError("L'étudiant n'existe pas.")

        # Vérifier si la langue existe
        try:
            cherhcerLangauage = Language.objects.get(name=language.name)
            branchExist = Branch.objects.get(nameBranch=branch.nameBranch)
        except Language.DoesNotExist:
            raise serializers.ValidationError("La langue spécifiée n'existe pas.")
        
        except Branch.DoesNotExist:
            raise serializers.ValidationError("La Branch spécifiée n'existe pas.")
        # Vérifier si un enregistrement avec le même étudiant, code et langue existe déjà
        if InscrireEtudiantLanguage.objects.filter(language=cherhcerLangauage.name, code=code , branch=branchExist.nameBranch).exists():
            raise serializers.ValidationError("Cet étudiant est déjà inscrit avec ce code et cette langue dans Cette Branch.")

        return attrs
# class ResultsOfMatiereSerializer(serializers.ModelSerializer):
#     class Meta:
#         model=ResultsOfMatiere
#         fields='__all__'
#     def validate(self, attrs):
#         matiereLevel=MatiereLevel.objects.filter(id=attrs.get('matiereLevel')).first()
#         if not matiereLevel:
#             raise serializers.ValidationError("La Matiere  spécifiée a cette level ne  pas trouver .")
#         getTps=TpMatiereLevl.objects(matiere=matiereLevel.matiere , level=matiereLevel.level).first()
#         if getTps.noteTp:
#            if not  attrs.get('note_tp'):
#                raise serializers.ValidationError("La note de tp et obligatoire.")
               

#         return attrs


class ResultsOfMatiereDataSerializer(serializers.ModelSerializer):
    name=serializers.SerializerMethodField()
    code=serializers.CharField(source='idInscrireEtudiant.code')
    language=serializers.CharField(source='idInscrireEtudiant.language.name')
    class Meta:
        model = ResultsOfMatiere
        fields = ['name' , 'id' ,'noteDevoir' , 'note_tp' , 'code' , 'language']

    def get_name(self, obj):
        etudiant = obj.idInscrireEtudiant.etudiant
        return f"{etudiant.firstName} {etudiant.username}"

class ResultsOfMatiereSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResultsOfMatiere
        fields = '__all__'
    
    def validate(self, attrs):
        matiere_level = attrs.get('matiereLevel')
        note_tp = attrs.get('note_tp')
        
        # Vérification si la matière existe
        if not MatiereLevel.objects.filter(id=matiere_level.id).exists():
            raise serializers.ValidationError("La matière spécifiée pour ce niveau n'existe pas.")
        
        # Vérification si TP est requis
        tp_config = TpMatiereLevl.objects.filter(
            matiere=matiere_level.matiere,
            level=matiere_level.level
        ).first()
        
        if tp_config and tp_config.noteTp and note_tp is None:
            raise serializers.ValidationError({
                'note_tp': "La note de TP est obligatoire pour cette matière."
            })
        
        # Validation des valeurs numériques
        if attrs.get('noteDevoir') is not None:
            if attrs['noteDevoir'] < 0 :
                raise serializers.ValidationError({
                    'noteDevoir': "La note doit être superieur a  0 "
                })
        
        if note_tp is not None:
            if note_tp < 0 :
                raise serializers.ValidationError({
                    'note_tp': "La note de TP doit être superieur a 0 "
                })
        
        return attrs
    

class ResultsNoteSerializer (serializers.ModelSerializer):
    etudiant=serializers.CharField(source='etudiant.firstName')
    code=serializers.CharField(source='idInscrireEtudiant.code')
    language=serializers.CharField(source='matiere.language.name')  #matiere
    class Meta:
        model=ResultsOfMatiere
        fields=['matiere' , 'etudiant' , 'code' , 'noteDevoir' , 'language', 'noteExaman' , 'moyenneMatiere']


class ResultsNoteIdSerializer (serializers.ModelSerializer):
    etudiant=serializers.CharField(source='etudiant.firstName')
    code=serializers.CharField(source='idInscrireEtudiant.code')
    language=serializers.CharField(source='matiereLevel.matiere.language.name')  #matiere
    matiere=serializers.CharField(source='matiereLevel.matiere.nameOfMatiere') 
    class Meta:
        model=ResultsOfMatiere
        fields=['id','matiere' , 'etudiant' , 'code' , 'noteDevoir' , 'note_tp', 'language']


class SerializerUpdateNote(serializers.ModelSerializer):
        class Meta:
            model=ResultsOfMatiere
            fields='__all__'


class LanguageLevelSeassonEtudiantDataIdSerializer(serializers.ModelSerializer):
    
    id=serializers.CharField(source='idcodeInscrire.id')
   
    class Meta:
        model=LanguageLevelSeassonEtudiant
        fields=['id']


class LanguageLevelSeassonEtudiantDataSerializer(serializers.ModelSerializer):
    firstName = serializers.SerializerMethodField()
    id=serializers.CharField(source='idcodeInscrire.etudiant.id')
    code=serializers.CharField(source='idcodeInscrire.code')
    language=serializers.CharField(source='idcodeInscrire.language.name')
    class Meta:
        model=LanguageLevelSeassonEtudiant
        fields=['id', 'firstName' , 'code' , 'language']

    def get_firstName(self, obj):
        etudiant = obj.idcodeInscrire.etudiant
        return f"{etudiant.firstName} {etudiant.username}"



class LanguageLevelSeassonEtudiantDetailsSerializer(serializers.ModelSerializer):
    firstName=serializers.CharField(source='idcodeInscrire.etudiant.firstName')
    id=serializers.CharField(source='idcodeInscrire.etudiant.id')
    code=serializers.CharField(source='idcodeInscrire.code')
    language=serializers.CharField(source='idcodeInscrire.language.name')
    username=serializers.CharField(source='idcodeInscrire.etudiant.username')
    idSeasonClass=serializers.CharField(source='id')
    class Meta:
        model=LanguageLevelSeassonEtudiant
        fields=['id', 'firstName' , 'code' , 'language' , 'username' , 'idSeasonClass']

class LanguageLevelSeassonEtudiantSerializer(serializers.ModelSerializer):
    class Meta:
        model=LanguageLevelSeassonEtudiant
        fields='__all__'
    
    def validate(self, attrs):
        
            idcodeInscrire=attrs.get('idcodeInscrire')
            seasson=attrs.get('seasson')
            classOflearning=attrs.get('classOflearning')

            # Verifie Si l'etudiant est deja dans le Session ou pas
            verifieSeasson=LanguageLevelSeassonEtudiant.objects.filter(idcodeInscrire=idcodeInscrire.id ,seasson=seasson.id)
            if verifieSeasson.exists():
                raise serializers.ValidationError("l'etudiant est deja dans le seesion ")
            return attrs


               
class LanguageLevelSeassonEtudiantUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model=LanguageLevelSeassonEtudiant
        fields='__all__'           
        
        



        


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model= Paiement
        fields='__all__'



# class SerializerGetDetails(serializers.ModelSerializer):
#     firstname=serializers.CharField(source='etudiant.firstName')
#     username=serializers.CharField(source='etudiant.username')
#     id=serializers.CharField(source='idInscrire.code')
#     level=serializers.CharField(source='levelLanguage.classOflearning.level.name')
#     photo = serializers.SerializerMethodField()
#     date = serializers.SerializerMethodField()
#     classe=serializers.CharField(source='levelLanguage.classOflearning.code_class')
#     class Meta:
#         model= Paiement
#         fields='__all__'
#     def get_photo(self, obj):
#         if obj.etudiant.photo:
#             request = self.context.get('request')
#             photo_url = obj.etudiant.photo.url
#             return request.build_absolute_uri(photo_url) if request else photo_url
#         return None
#     def get_date(self, obj):
#         if isinstance(obj.date, datetime):
#             return obj.date.date().isoformat()
#         if isinstance(obj.date, date):
#             return obj.date.isoformat()
#         return str(obj.date)  # fallback

class SerializerGetDetails(serializers.ModelSerializer):
    firstname = serializers.CharField(source='etudiant.firstName')
    username = serializers.CharField(source='etudiant.username')
    id = serializers.CharField(source='idInscrire.code')
    level = serializers.CharField(source='levelLanguage.classOflearning.level.name')
    photo = serializers.SerializerMethodField()
    date = serializers.SerializerMethodField()
    classe = serializers.CharField(source='levelLanguage.classOflearning.code_class')

    class Meta:
        model = Paiement
        fields = '__all__'

    def get_photo(self, obj):
        # Supposons que photo_url est un champ URL dans le modèle Etudiant
        photo_url = getattr(obj.etudiant, 'photo', None)
        if photo_url:
            return photo_url
        return None

    def get_date(self, obj):
        if isinstance(obj.date, datetime):
            return obj.date.date().isoformat()
        if isinstance(obj.date, date):
            return obj.date.isoformat()
        return str(obj.date)  # fallback





class InscrireEtudaintSerializer(serializers.ModelSerializer):
    code = serializers.CharField() 
    etudiant=serializers.CharField(source='etudiant.firstName') 
    language=serializers.CharField(source='language.name') 
    class Meta:
        model = InscrireEtudiantLanguage
        fields = ['code' , 'etudiant' , 'language']

class DetailsEtudiantSerializer(serializers.ModelSerializer):
     idcodeInscrire= InscrireEtudaintSerializer()

     classOflearning = serializers.CharField(source='classOflearning.code_class') 
    
     class Meta:
        model = LanguageLevelSeassonEtudiant
        fields = ['idcodeInscrire','classOflearning' ]




class TimeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Time
        fields = '__all__'

    def validate(self, attrs):
        code_time = attrs.get('codeTime')
        branch = attrs.get('branch')

        if not self.instance:
            # Création : vérifier si un time avec le même code et la même branche existe
            existing = Time.objects.filter(codeTime=code_time, branch=branch).first()
            if existing:
                raise serializers.ValidationError("Ce créneau horaire existe déjà pour cette branche.")
        else:
            # Mise à jour : vérifier si une autre instance a ce code + branche
            existing = Time.objects.filter(codeTime=code_time, branch=branch).exclude(pk=self.instance.pk).first()
            if existing:
                raise serializers.ValidationError("Un autre créneau avec ces paramètres existe déjà.")

        return attrs



class TimeDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model=Time
        fields=['id','codeTime']
    

class ClassSerializer(serializers.ModelSerializer):
    class Meta:
        model=Classes
        fields='__all__'

    

    def validate(self, attrs):
        code_class = attrs.get('code_class')
        departement = attrs.get('departement')

        # Si c'est une création (instance non encore définie)
        if not self.instance:
            existing = Classes.objects.filter(
                code_class=code_class,
                departement=departement
            ).first()
            if existing:
                raise serializers.ValidationError("Cette classe existe déjà avec ces paramètres.")
        else:
            # Si c'est une mise à jour, on vérifie s'il y a un doublon autre que l'instance actuelle
            existing = Classes.objects.filter(
                code_class=code_class,
                departement=departement
            ).exclude(pk=self.instance.pk).first()
            if existing:
                raise serializers.ValidationError("Une autre classe avec ces paramètres existe déjà.")

        return attrs


    
    

class ClassDetalisSerializer(serializers.ModelSerializer):
    branch=serializers.CharField(source='departement.branch.nameBranch')
    class Meta:
        model=Classes
        fields=['id','code_class' , 'branch']

class serializerClasses(serializers.ModelSerializer):
    level=serializers.CharField(source='level.name')
    language=serializers.CharField(source='level.language.name')
    timeCode=serializers.CharField(source='time.codeTime')
    class Meta:
        model=Classes
        fields=['id','code_class' , 'timeCode' , 'departement' , 'capacite' , 'level' , 'time' , 'language']

class serializerClassesLevel(serializers.ModelSerializer):
    
    class Meta:
        model=Classes
        fields=['id','code_class']


# class serializerClasses(serializers.ModelSerializer):
#     class Meta:
#         model=Classes
#         fields=['id','code_class' , 'departement' , 'capacite' , 'level' , 'time' , 'language']


class LanguageLevlSeansBranchSerializer(serializers.ModelSerializer):
    code=serializers.CharField(source='idcodeInscrire.code')
    language=serializers.CharField(source='idcodeInscrire.language.name')
    branch=serializers.CharField(source='idcodeInscrire.branch.nameBranch')
    etudiant=serializers.CharField(source='idcodeInscrire.etudiant.firstName')
    classOflearning=serializers.CharField(source='classOflearning.code_class') 
    class Meta:
        model=LanguageLevelSeassonEtudiant
        fields=['code' , 'language' , 'branch' , 'etudiant' , 'classOflearning']


from rest_framework import serializers
from .models import CustomUser, Branch

# class CustomUserTeacherSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = CustomUser
#         fields = ['username', 'email', 'password' , 'is_superuser' , 'branch']

class CustomUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'password', 'branch' , 'is_superuser']

    def create(self, validated_data):
        # Assure-toi que 'branch' est bien un ID et non un objet
        branch_id = validated_data.pop('branch')
        branch = Branch.objects.get(nameBranch=branch_id)  # Récupère la branche par ID
        user = CustomUser.objects.create_user(**validated_data, branch=branch)
        return user

    
# class ListEtdClsSerializer(serializers.ModelSerializer):
#     code=serializers.CharField(source='idcodeInscrire.code')
#     name=serializers.CharField(source='idcodeInscrire.etudiant.firstName')
#     language=serializers.CharField(source='idcodeInscrire.language.name')
#     branch=serializers.CharField(source='idcodeInscrire.branch.nameBranch')
#     class Meta:
#         model=LanguageLevelSeassonEtudiant
#         fields=['code', 'name' , 'language' , 'branch']


#     @staticmethod
#     def unique_language_and_branch(queryset):
#         # Filtrer les objets pour obtenir des valeurs uniques de `language` et `branch`
#         unique_languages_branches = queryset.distinct('idcodeInscrire__language', 'idcodeInscrire__branch')
#         return unique_languages_branches


class LanguageSerializer(serializers.ModelSerializer):
    class Meta:
        model=Language
        fields='__all__'


class BranchLanguageSerializer(serializers.ModelSerializer):
    class Meta:
        model=LanguageBeanch
        fields='__all__'



class MatiereSerializer(serializers.ModelSerializer):
    class Meta:
        model=Matiere
        fields='__all__'

class SerializersDepartement(serializers.ModelSerializer):
    class Meta:
        model=DepartementOfBranch
        fields='__all__'



class MatiereAfficheSerializer(serializers.ModelSerializer):
    language=serializers.CharField(source='language.name')
    class Meta:
        model=Matiere
        fields='__all__'

class TeacherSerializer(serializers.ModelSerializer):
    class Meta:
        model=Teacher
        fields='__all__'
    def get_photo(self, obj):
        if obj.photo:
           
            photo_url = obj.photo
            print(photo_url)
            return photo_url
        return None
    def get_cv(self, obj):
        if obj.cv:
           
            cv_url = obj.cv
            print(cv_url)
            return cv_url
        return None



class SerializerTecherClass(serializers.ModelSerializer):
    codeClass=serializers.CharField(source='className.code_class')
    className=serializers.CharField(source='className.id')
    class Meta:
        model=GroupClassAssocieAuTeacher
        fields=['codeClass' , 'className']
class SerializerTecherAssociClass(serializers.ModelSerializer):
    class Meta:
        model=GroupClassAssocieAuTeacher
        fields='__all__'

       


class TeacherAddSerializer(serializers.ModelSerializer):
    # photo = serializers.SerializerMethodField()
    # cv=serializers.SerializerMethodField()
    
    class Meta:
        model=Teacher
        fields='__all__'
        extra_kwargs = {
            'photo': {'required': False, 'allow_null': True},
            'cv': {'required': False, 'allow_null': True}
        }

    # def get_photo(self, obj):
    #     if obj.photo:
        
    #         url = str(obj.photo)
        
    #         return url  # Extension par défaut
    #     return None
        
    # def get_cv(self, obj):
    #     if obj.cv:
           
    #         url = str(obj.cv)
    #         # Vérifie si l'URL contient déjà une extension
    #         return url
    #     return None
    
    

class TeacherBranchSerializer(serializers.ModelSerializer):
    class Meta:
        model=TeacherBranch
        fields='__all__'

class TeacherBranchDetailSerializer(serializers.ModelSerializer):
    fullname=serializers.CharField(source='teacherId.fullname')
   
    class Meta:
        model=TeacherBranch
        fields=['id','teacherId' , 'branchName' , 'fullname']
class TeacherBSerializer(serializers.ModelSerializer):
    teacherId=serializers.CharField(source='teacherId.fullname')
    id=serializers.CharField(source='teacherId.id')
    class Meta:
        model=TeacherBranch
        fields=['id','teacherId']

class AbsStdSerializers(serializers.ModelSerializer):
    class Meta:
        model=AbscenceEtudiant
        fields='__all__'



class AbscSeri(serializers.ModelSerializer):
    class Meta:
        model=AbscenceTeacher
        fields='__all__'


class BranchSerializer(serializers.ModelSerializer):
    class Meta:
        model=Branch
        fields='__all__'


class PayerProfFixeSerializer(serializers.ModelSerializer):
    class Meta:
        model=ResultsEnseignantPayes
        fields='__all__'





class RetreBudgetSerializer(serializers.ModelSerializer):
    retrer = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        rounding=ROUND_HALF_EVEN
    )
    class Meta:
        model=RetreBudget
        fields='__all__'

class PaiementResponsableSerializer(serializers.ModelSerializer):
    prix = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        rounding=ROUND_HALF_EVEN
    )
    class Meta:
        model=PaiementResponsable
        fields='__all__'

class ResponsableSerializer(serializers.ModelSerializer):
    class Meta:
        model=Responsable
        fields='__all__'
class  ResponsableBranchDeatilsSerializer(serializers.ModelSerializer):
    nom=serializers.CharField(source='respo.nom')
    phone=serializers.CharField(source='respo.phone')
    class Meta:
        model=ResponsableBranch
        fields=['id','nom' , 'phone' , 'pourcentage']

class ResponsableBranchSerializer(serializers.ModelSerializer):
    class Meta:
        model=ResponsableBranch
        fields='__all__'
class MatierePrixHeureSerializer(serializers.ModelSerializer):
    class Meta:
        model=MatierePrixHeure
        fields='__all__'

class EnseignantFixeSerializer(serializers.ModelSerializer):
    class Meta:
        model=EnseignantFixe
        fields='__all__'

class EnseignantFixeListSerializer(serializers.ModelSerializer):
    enseigant=serializers.CharField(source='enseigant.fullname')
    class Meta:
        model=EnseignantFixe
        fields='__all__'


class AbscenceTeacherSerializer(serializers.ModelSerializer):
    class Meta:
        model=AbscenceTeacher
        fields='__all__'


class SerializerBudget(serializers.ModelSerializer):
    class Meta:
        model=Budget
        fields='__all__'


class SeassonSerializers(serializers.ModelSerializer):
    class Meta:
        model=Seasson
        fields='__all__'


class UpdateBudgetSerializer(serializers.ModelSerializer):
    class Meta:
        model=UpdateBudget
        fields='__all__'


class PrixPaiementBranchSessionSerializer(serializers.ModelSerializer):
    prix = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        rounding=ROUND_HALF_EVEN
    )
    class Meta:
        model=PrixPaiementBranchSession
        fields='__all__'





class ExamResultSerializer(serializers.ModelSerializer):
    class_name = serializers.CharField(source='class_name.code_class')

    class Meta:
        model = ExamResult
        fields = ['class_name']

class ExamResulClasstSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExamResult
        fields = '__all__'

class TeacherMatiereSerializer(serializers.ModelSerializer):
    class Meta:
        model = TeacherMatiere
        fields = '__all__'

class TeacherMatiereCustSerializer(serializers.ModelSerializer):
    teacher=serializers.CharField(source='branchteacher.teacherId.fullname')
    classe=serializers.CharField(source='classe.code_class')
    class Meta:
        model = TeacherMatiere
        fields = ['teacher' , 'matiere' , 'classe' , 'id']

from rest_framework import serializers
from .models import TeacherMatiereClassLevelMoyenneValidate

class TeacherMatiereClassLevelMoyenneValidateSerializer(serializers.ModelSerializer):
    class Meta:
        model = TeacherMatiereClassLevelMoyenneValidate
        fields = '__all__'

    def validate(self, attrs):
        # Éviter la duplication si on est en création (POST)
        if self.instance is None:
            exists = TeacherMatiereClassLevelMoyenneValidate.objects.filter(
                classOflearning=attrs.get('classOflearning'),
                matiere=attrs.get('matiere')
            ).exists()
            if exists:
                raise serializers.ValidationError("Une moyenne pour cette classe et matière existe déjà.")
        return attrs



class TeacherMatiereClassLevelMoyenneValidateSerializerGet(serializers.ModelSerializer):
    codeClass=serializers.CharField(source='classOflearning.code_class')
    branch=serializers.CharField(source='classOflearning.departement.branch.nameBranch')
    class Meta:
        model = TeacherMatiereClassLevelMoyenneValidate
        fields = ['id' , 'classOflearning' ,'codeClass','matiere', 'moyennValidate' , 'branch']     

class LevelMatiereSerializer(serializers.ModelSerializer):
    class Meta:
        model = MatiereLevel
        fields = '__all__'

    def validate(self, attrs):
        matiere = attrs.get('matiere')
        level = attrs.get('level')

        if self.instance:
            # UPDATE : exclure l'objet en cours
            exists = MatiereLevel.objects.filter(matiere=matiere, level=level).exclude(pk=self.instance.pk).exists()
        else:
            # CREATE
            exists = MatiereLevel.objects.filter(matiere=matiere, level=level).exists()

        if exists:
            raise serializers.ValidationError("La matière est déjà associée à ce niveau.")

        return attrs

        

class TpLevelMatiereSerializer(serializers.ModelSerializer):
    class Meta:
        model = TpMatiereLevl
        fields = '__all__'

class SerializerAddGroupMatiere(serializers.ModelSerializer):
    class Meta:
        model = MatiereFusionGroup
        fields = '__all__'

    def validate(self, attrs):
        nom_fusion = attrs.get('nom_fusion')
        level = attrs.get('level')

        if not self.instance:
            # Création : vérifier duplication exacte
            existing = MatiereFusionGroup.objects.filter(nom_fusion=nom_fusion, level=level).first()
            if existing:
                raise serializers.ValidationError("Ce nom de groupe existe déjà pour ce niveau.")
        else:
            # Mise à jour : ignorer l'instance actuelle
            existing = MatiereFusionGroup.objects.filter(nom_fusion=nom_fusion, level=level).exclude(pk=self.instance.pk).first()
            if existing:
                raise serializers.ValidationError("Un autre groupe avec ce nom existe déjà pour ce niveau.")

        return attrs


# class GroupMatiereSerializere(serializers.ModelSerializer):
#     class Meta:
#         model = MatiereFusionGroup
#         fields = '__all__'

class MatiereFusionDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = MatiereFusionDetail
        fields = '__all__'

class MatiereFromLevlSerializer(serializers.ModelSerializer):
    matiere=serializers.CharField(source='matiere.nameOfMatiere')
    class Meta:
        model = MatiereLevel
        fields = ['matiere']

class TpMatiereSerializer(serializers.ModelSerializer):
    class Meta:
        model = TpMatiereLevl
        fields = '__all__'

class SerializerLevel(serializers.ModelSerializer):
    class Meta:
        model = Level
        fields = '__all__'



from rest_framework import serializers
from .models import ObservationValidation, Level

class LevelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Level
        fields = ['name']

class LevelAddSerializer(serializers.ModelSerializer):
    class Meta:
        model = Level
        fields = '__all__'



class ObservationValidationSerializer(serializers.ModelSerializer):
    levelName = serializers.CharField(source='level.name', read_only=True)
    
    class Meta:
        model = ObservationValidation
        fields = ['id', 'level', 'levelName', 'borneInferieur', 'borneSuperieur', 'dicision']
        extra_kwargs = {
            'level': {'required': True},
            'borneInferieur': {'required': True},
            'borneSuperieur': {'required': True},
            'dicision': {'required': True}
        }





class SerializerDetailsStudents(serializers.ModelSerializer):
    id=serializers.CharField(source='idcodeInscrire.etudiant.id')
    code=serializers.CharField(source='idcodeInscrire.code')
    name=serializers.CharField(source='idcodeInscrire.etudiant.firstName')
    language=serializers.CharField(source='idcodeInscrire.language.name')
    branch=serializers.CharField(source='idcodeInscrire.branch.nameBranch')
    classOflearning=serializers.CharField(source='classOflearning.code_class')
    class Meta:
        model=LanguageLevelSeassonEtudiant
        fields=['id','code', 'name' , 'language' , 'branch' , 'classOflearning']

class serializersStdDetailAc(serializers.ModelSerializer):
    id = serializers.CharField(source='idcodeInscrire.etudiant.id')
    idInsrire = serializers.CharField(source='idcodeInscrire.id')
    idLevelInscrire = serializers.CharField(source='id')
    code = serializers.CharField(source='idcodeInscrire.code')
    firstName = serializers.CharField(source='idcodeInscrire.etudiant.firstName')
    username = serializers.CharField(source='idcodeInscrire.etudiant.username')
    dateofBirth = serializers.CharField(source='idcodeInscrire.etudiant.dateofBirth')
    gender = serializers.CharField(source='idcodeInscrire.etudiant.gender')
    phone = serializers.CharField(source='idcodeInscrire.etudiant.phone')
    yourProfession = serializers.CharField(source='idcodeInscrire.etudiant.yourProfession')
    livein = serializers.CharField(source='idcodeInscrire.etudiant.livein')
    medicalissues = serializers.CharField(source='idcodeInscrire.etudiant.medicalissues')
    photo = serializers.SerializerMethodField()
    condition = serializers.SerializerMethodField()  # Modifié pour utiliser SerializerMethodField
    classOflearning = serializers.CharField(source='classOflearning.code_class')
    time = serializers.CharField(source='classOflearning.time.codeTime')
    date=serializers.CharField(source='idcodeInscrire.etudiant.date')

    class Meta:
        model = LanguageLevelSeassonEtudiant
        fields = [
            'id', 'idLevelInscrire', 'idInsrire', 'code', 'firstName', 
            'username', 'dateofBirth', 'gender', 'classOflearning', 
            'phone', 'yourProfession', 'livein', 'medicalissues', 
            'photo', 'condition', 'time' , 'date'  # Ajout de 'condition' dans les fields
        ]

    def get_photo(self, obj):
        if obj.idcodeInscrire.etudiant.photo:
            request = self.context.get('request')
            photo_url = obj.idcodeInscrire.etudiant.photo
            print(photo_url)
            return photo_url
        return None

    def get_condition(self, obj):
        if obj.idcodeInscrire.etudiant.condition:
            request = self.context.get('request')
            condition_url = obj.idcodeInscrire.etudiant.condition
            return condition_url
        return None


class serializersStdDetail(serializers.ModelSerializer):
    student_info = serializers.SerializerMethodField()
    classes_info = serializers.SerializerMethodField()  # Changé de 'class_info' à 'classes_info'
    idLevelInscrire = serializers.CharField(source='id')
    idInscrire = serializers.CharField(source='idcodeInscrire.id')
    code = serializers.CharField(source='idcodeInscrire.code')

    class Meta:
        model = LanguageLevelSeassonEtudiant
        fields = [
            'idLevelInscrire', 'idInscrire', 'code',
            'student_info', 'classes_info'  # Mise à jour du nom du champ
        ]

    def get_student_info(self, obj):
        etudiant = obj.idcodeInscrire.etudiant
        return {
            'id': etudiant.id,
            'firstName': etudiant.firstName,
            'username': etudiant.username,
            'dateofBirth': etudiant.dateofBirth,
            'gender': etudiant.gender,
            'phone': etudiant.phone,
            'yourProfession': etudiant.yourProfession,
            'livein': etudiant.livein,
            'medicalissues': etudiant.medicalissues,
            'photo': self.get_photo(obj),
            'condition': self.get_condition(obj),
            'date': etudiant.date
        }

    def get_classes_info(self, obj):
        # Récupère tous les enregistrements pour cet étudiant
        all_records = LanguageLevelSeassonEtudiant.objects.filter(
            idcodeInscrire=obj.idcodeInscrire
        )
        
        # Construit la liste des classes/horaires
        return [
            {
                'classOflearning': record.classOflearning.code_class if record.classOflearning else None,
                'time': record.classOflearning.time.codeTime if record.classOflearning and record.classOflearning.time else None,
                'idLevelInscrire': record.id
            }
            for record in all_records
        ]

    def get_photo(self, obj):
        if obj.idcodeInscrire.etudiant.photo:
            return obj.idcodeInscrire.etudiant.photo.url
        return None

    def get_condition(self, obj):
        if obj.idcodeInscrire.etudiant.condition:
            return obj.idcodeInscrire.etudiant.condition.url
        return None
# class serializersStdDetail(serializers.ModelSerializer):
#     id=serializers.CharField(source='idcodeInscrire.etudiant.id')
#     idInsrire=serializers.CharField(source='idcodeInscrire.id')
#     idLevelInscrire=serializers.CharField(source='id')
#     code=serializers.CharField(source='idcodeInscrire.code')
#     firstName=serializers.CharField(source='idcodeInscrire.etudiant.firstName')
#     username=serializers.CharField(source='idcodeInscrire.etudiant.username')
#     dateofBirth=serializers.CharField(source='idcodeInscrire.etudiant.dateofBirth')
#     gender=serializers.CharField(source='idcodeInscrire.etudiant.gender')
#     phone=serializers.CharField(source='idcodeInscrire.etudiant.phone')
#     yourProfession=serializers.CharField(source='idcodeInscrire.etudiant.yourProfession')
#     livein=serializers.CharField(source='idcodeInscrire.etudiant.livein')
#     medicalissues=serializers.CharField(source='idcodeInscrire.etudiant.medicalissues')
#     # photo=serializers.CharField(source='idcodeInscrire.etudiant.photo')
#     photo = serializers.SerializerMethodField()
#     # language=serializers.CharField(source='idcodeInscrire.language.name')
#     # branch=serializers.CharField(source='idcodeInscrire.branch.nameBranch')
#     condition=serializers.CharField(source='idcodeInscrire.etudiant.condition')
#     classOflearning=serializers.CharField(source='classOflearning.code_class')
#     time=serializers.CharField(source='classOflearning.time.codeTime')
#     class Meta:
#         model=LanguageLevelSeassonEtudiant
#         fields=['id' ,'idLevelInscrire', 'idInsrire','code', 'firstName' , 'username', 'dateofBirth' , 'gender' , 'classOflearning' , 'phone' , 'yourProfession' , 'livein' , 'medicalissues' , 'photo' , 'time']

#     def get_photo(self, obj):
#         if obj.idcodeInscrire.etudiant.photo:
#             request = self.context.get('request')
#             photo_url = obj.idcodeInscrire.etudiant.photo.url
#             return request.build_absolute_uri(photo_url) if request else photo_url
#         return None
    



# # Dans votre serializer
# class SerializerDetailsStudents(serializers.ModelSerializer):
#     sessions = serializers.SerializerMethodField()

#     class Meta:
#         model = LanguageLevelSeassonEtudiant
#         fields = '__all__'

#     def get_sessions(self, obj):
#         return list(obj.idcodeInscrire.seasson_etudiants.values_list('seasson__name', flat=True))\\\



class SerializerPrixPaiementSession(serializers.ModelSerializer):
    class Meta:
        model = PrixPaiementBranchSession
        fields = '__all__'




from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.core.validators import RegexValidator
from .models import Branch

CustomUser = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    username = serializers.CharField(
        validators=[
            RegexValidator(
                regex=r'^[\w.@+\- ]+$',  # 🟢 autorise les espaces
                message="Le nom d'utilisateur ne peut contenir que lettres, chiffres, espaces et @/./+/-/_"
            )
        ]
    )
    branch_name = serializers.CharField(source='branch.nameBranch', read_only=True)
    branch_id = serializers.PrimaryKeyRelatedField(
        queryset=Branch.objects.all(),
        source='branch',
        required=False,
        allow_null=True
    )

    class Meta:
        model = CustomUser
        fields = ['id', 'username', 'password', 'role', 'branch_name', 'branch_id', 'is_active' , 'email']
        extra_kwargs = {
            'password': {'write_only': True, 'required': False}
        }

    def create(self, validated_data):
        user = CustomUser.objects.create_user(
            username=validated_data['username'],
            password=validated_data['password'],
            role=validated_data.get('role', 'scolarite'),
            branch=validated_data.get('branch'), 
            email=validated_data['email'],
        )
        return user

    def update(self, instance, validated_data):
        # Gestion du mot de passe
        password = validated_data.pop('password', None)
        if password:
            instance.set_password(password)
        
        # Gestion de la branche
        branch = validated_data.pop('branch', None)
        if branch is not None:
            instance.branch = branch
        
        # Mise à jour des autres champs
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        instance.save()
        return instance
    
    def validate_email(self, value):
        user_id = self.instance.id if self.instance else None
        if CustomUser.objects.exclude(id=user_id).filter(email=value).exists():
            raise serializers.ValidationError("Cette adresse email est déjà utilisée.")
        return value

    def validate_username(self, value):
        user_id = self.instance.id if self.instance else None
        if CustomUser.objects.exclude(id=user_id).filter(username=value).exists():
            raise serializers.ValidationError("Ce nom d'utilisateur est déjà pris.")
        return value