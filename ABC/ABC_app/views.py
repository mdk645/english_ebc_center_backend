
from collections import defaultdict
from datetime import date, timedelta
import json
import os
import cloudinary
from django.http import FileResponse
from django.shortcuts import redirect
from rest_framework.response import Response
from rest_framework.decorators import api_view
from .utils import  upload_to_bunnycdn, upload_to_cloudinary
from ABC_app.permissions import IsAdminUserRole, IsScolariteUserRole
from ABC_app.models import AbscenceEtudiant, Branch, Classes, DepartementOfBranch, Etudiant, InscrireEtudiantLanguage, Language, LanguageLevelSeassonEtudiant, Level, Matiere, Paiement, Seasson, Time
from ABC_app.serializers import ClassSerializer, DetailsEtudiantSerializer, EtudiantSerializer, InscrireEtudiantLanguageSerializer, LanguageLevelSeassonEtudiantSerializer, LanguageLevlSeansBranchSerializer, PaymentSerializer, SeassonSerializers, TimeSerializer, serializerClasses #ListEtdClsSerializer
# Create your views here.
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import AbscenceTeacher, Budget, CustomUser, EnseignantFixe, GroupClassAssocieAuTeacher, InscrireEtudiantLanguage, LanguageBeanch, LanguageLevelSeassonEtudiant, MatierePrixHeure, PaiementResponsable, PrixPaiementBranchSession, Responsable, ResponsableBranch, ResultsEnseignantPayes, ResultsOfMatiere, Teacher, TeacherBranch, RetreBudget, UpdateBudget
from .serializers import AbsStdSerializers, AbscSeri, AbscenceTeacherSerializer, BranchLanguageSerializer, BranchSerializer, CustomUserSerializer, EnseignantFixeListSerializer, EnseignantFixeSerializer, LanguageLevelSeassonEtudiantDataSerializer, LanguageLevlSeansBranchSerializer, LanguageSerializer, MatierePrixHeureSerializer, MatiereSerializer, PaiementResponsableSerializer, PayerProfFixeSerializer, ResponsableBranchDeatilsSerializer, ResponsableBranchSerializer, ResponsableSerializer, ResultsNoteIdSerializer, ResultsNoteSerializer, ResultsOfMatiereSerializer, RetreBudgetSerializer, SerializerBudget, SerializerTecherClass, SerializerUpdateNote, TeacherAddSerializer, TeacherBranchSerializer, TeacherSerializer
import numpy as np
from django.utils.timezone import now


from rest_framework_simplejwt.views import TokenObtainPairView

from rest_framework_simplejwt.tokens import RefreshToken




from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework.response import Response

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        # Ajoutez les données personnalisées ici
        data.update({
            'username': self.user.username,
            'is_superuser': self.user.is_superuser,
            'role':self.user.role,
            # Ajoutez d'autres champs si nécessaire
        })
        return data





# class CustomTokenObtainPairView(TokenObtainPairView):
#     serializer_class = CustomTokenObtainPairSerializer

#     def post(self, request, *args, **kwargs):
#         response = super().post(request, *args, **kwargs)

#         serializer = self.get_serializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
#         user = serializer.user

#         response.data['username'] = user.username
#         response.data['role'] = user.role  # ✅ ici on ajoute le rôle

#         return response


from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.response import Response
from django.conf import settings
from datetime import datetime

class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)

        if response.status_code == 200:
            # Récupération des données utilisateur
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            user = serializer.user

            # Ajout des informations utilisateur dans la réponse
            response.data['username'] = user.username
            response.data['role'] = user.role

            # Stockage du refresh token dans un cookie HTTPOnly
            csrf_token = request.META.get('CSRF_COOKIE')
            if csrf_token:
                response.set_cookie(
                    'csrftoken',
                    csrf_token,
                    httponly=False,  # Doit être accessible en JS
                    samesite='Lax',
                    secure=settings.CSRF_COOKIE_SECURE
                )
        
        return response


# api/views.py
from rest_framework_simplejwt.views import TokenRefreshView
from rest_framework.response import Response
from rest_framework import status

# class CustomTokenRefreshView(TokenRefreshView):
#     def post(self, request, *args, **kwargs):
#         serializer = self.get_serializer(data=request.data)
        
#         try:
#             serializer.is_valid(raise_exception=True)
#         except Exception as e:
#             return Response(
#                 {'detail': str(e)},
#                 status=status.HTTP_401_UNAUTHORIZED
#             )
            
#         return Response(serializer.validated_data, status=status.HTTP_200_OK)

# class CustomTokenObtainPairView(TokenObtainPairView):
#     serializer_class = CustomTokenObtainPairSerializer

#     def post(self, request, *args, **kwargs):
#         response = super().post(request, *args, **kwargs)

#         serializer = self.get_serializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
#         user = serializer.user

#         # On récupère les tokens
#         refresh_token = response.data['refresh']
#         access_token = response.data['access']

#         # On nettoie le corps de la réponse (on ne renvoie pas le refresh dans le JSON)
#         response.data = {
#             'access': access_token,
#             'username': user.username,
#             'role': user.role,
#         }

#         # On place le refresh_token dans un cookie HttpOnly
#         response.set_cookie(
#             key='refresh_token',
#             value=refresh_token,
#             httponly=True,
#             secure=True,  # True en production (HTTPS)
#             samesite='Strict',
#             max_age=7 * 24 * 60 * 60  # 7 jours
#         )

#         return response


        




from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from .models import (
    Etudiant, Seasson, Branch, Language, Classes, InscrireEtudiantLanguage,
    LanguageLevelSeassonEtudiant, Paiement
)
from .serializers import (
    EtudiantSerializer, InscrireEtudiantLanguageSerializer,
    LanguageLevelSeassonEtudiantSerializer, DetailsEtudiantSerializer
)
from decimal import Decimal
from django.utils.timezone import now


from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from decimal import Decimal
from django.utils.timezone import now

from .models import (
    Etudiant, Seasson, Branch, Language, Classes,
    InscrireEtudiantLanguage, LanguageLevelSeassonEtudiant, Paiement
)
from .serializers import (
    EtudiantSerializer, InscrireEtudiantLanguageSerializer,
    LanguageLevelSeassonEtudiantSerializer, DetailsEtudiantSerializer
)
from .permissions import IsScolariteUserRole, IsTeacherUserRole  # Assure-toi que ce permission existe


from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from decimal import Decimal
from django.utils.timezone import now

from .models import (
    Etudiant, Seasson, Branch, Language, Classes,
    InscrireEtudiantLanguage, LanguageLevelSeassonEtudiant, Paiement
)
from .serializers import (
    EtudiantSerializer, InscrireEtudiantLanguageSerializer,
    LanguageLevelSeassonEtudiantSerializer, DetailsEtudiantSerializer
)
from .permissions import IsScolariteUserRole  # Assure-toi que ce permission existe


from django.db import transaction
from decimal import Decimal
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from django.utils.timezone import now






@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated, IsScolariteUserRole])
def completeInscription(request , sessionId):
    try:
        with transaction.atomic():
            firstName = request.data.get('firstName')
            username = request.data.get('username')
            dateofBirth = request.data.get('dateofBirth')
            gender = request.data.get('gender')
            phone = request.data.get('phone')
            print(f"Phone: {phone}")
            yourProfession = request.data.get('yourProfession')
            livein = request.data.get('livein')
            medicalissues = request.data.get('medicalissues')
            code = request.data.get('id')
            classe = request.data.get('classe')
            time = request.data.get('time')
            language_name = request.data.get('language')
            branch = request.user.branch

            photo = request.FILES.get('photo')
            condition = request.FILES.get('condition')

            payment_amount = request.data.get('payment')
            payment_note = request.data.get('paymentNote')
            payment_date = request.data.get('paymentDate') or now().date()

            season = Seasson.objects.filter(id=sessionId , branch=branch).first()
            if not season:
                return Response(
                                    {'error': "No active session."},
                                    status=status.HTTP_400_BAD_REQUEST
                                )
            times = Time.objects.filter(id=time , branch=branch).first()
            if not times:
                return Response({'error': "Aucune time trouver."}, status=status.HTTP_400_BAD_REQUEST) 
            class_obj = Classes.objects.filter(
                code_class=classe,
                time=times,
                departement__branch=branch,
                level__language__name=language_name
            ).first()

            if not class_obj:
                return Response(
                            {'error': f'Class {classe} not found in branch {branch} at {times.codeTime} (language: {language_name}).'},
                            status=status.HTTP_404_NOT_FOUND
                        )

            # etudiant = Etudiant.objects.filter(firstName=firstName, username=username).first()
            # if etudiant:
            #      return Response(
            #                 {'error': f'Students {firstName}  {username} Already  exsit .'},
            #                 status=status.HTTP_404_NOT_FOUND
            #             )
            # if not etudiant:


            photo_url = None
            condition_url = None

                # if photo:
                #     photo_url = upload_to_cloudinary(photo, folder='photos')

                # if condition:
                #     condition_url = upload_to_cloudinary(condition, folder='conditions')
            if photo:
                 photo_url = upload_to_bunnycdn(photo, folder='photos')

            if condition:
                condition_url = upload_to_bunnycdn(condition, folder='conditions')





            etudiant_data = {
                    'firstName': firstName,
                    'username': username,
                    'dateofBirth': dateofBirth,
                    'gender': gender,
                    'phone': phone,
                    'yourProfession': yourProfession,
                    'livein': livein,
                    'medicalissues': medicalissues,
                    'photo': photo_url,
                    'condition': condition_url
                }


            etudiant_serializer = EtudiantSerializer(data=etudiant_data)
            if not etudiant_serializer.is_valid():
                    return Response(etudiant_serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            etudiant = etudiant_serializer.save()

            inscrire_data = {
                'code': code,
                'etudiant': etudiant.id,
                'language': language_name,
                'branch': branch.nameBranch
            }

            inscrire_serializer = InscrireEtudiantLanguageSerializer(data=inscrire_data)
            if not inscrire_serializer.is_valid():
                raise ValueError(inscrire_serializer.errors)

            inscription = inscrire_serializer.save()

            assoc_data = {
                'seasson': season.id,
                'classOflearning': class_obj.id,
                'idcodeInscrire': inscription.id
            }

            assoc_serializer = LanguageLevelSeassonEtudiantSerializer(data=assoc_data)
            if not assoc_serializer.is_valid():
                raise ValueError(assoc_serializer.errors)

            session_link = assoc_serializer.save()

            try:
                montant_decimal = int(payment_amount)
            except:
                raise ValueError('Montant du paiement invalide.')

            a= Paiement.objects.create(
                etudiant=etudiant,
                seasson=season,
                idInscrire=inscription,
                levelLanguage=session_link,
                date=payment_date,
                prix=montant_decimal,
                details=f"Paiement Student {etudiant.firstName}  {etudiant.username}",
                note=payment_note
            )
            dudgetBranch=Budget.objects.filter(seasson=season.id , branch=branch).first()
            print(dudgetBranch)
            dudgetBranch.prix+=a.prix
            dudgetBranch.save()
            serilaier=SerializerGetDetails(a , many=False)

            return Response(
                        {
                            'data': 'Registration and payment recorded',
                            'info': serilaier.data
                        },
                        status=status.HTTP_201_CREATED  # Note: Changed from 201 to the more conventional status constant
                    )


    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)





@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def verifyAvantPaiementAavantAjouter(request):
    if request.method == 'POST':
        verifyStudent=Etudiant.objects.filter(firstName=request.data.get('firstName')).first()
        if not verifyStudent:
                  return Response({
                        "data": f"Etudiant n'est pas trouvé dont le nom est {verifyStudent.firstName} et le code {request.data.get('code')} dans le branch {branch_exist.nameBranch} et le language {request.data.get('language')}"
                    }, status=status.HTTP_404_NOT_FOUND)
       
        branch = request.user.branch 
        branch_exist=Branch.objects.filter(nameBranch=branch).first()
        if not branch_exist:
                return Response({"data":"Branch not found ou une error lors de recherche "} , status=status.HTTP_404_NOT_FOUND)
       
        inscrieEtd=InscrireEtudiantLanguage.objects.filter(etudiant=verifyStudent.id)
        if not inscrieEtd.exists():
                return Response({"data":f"Etudiant nest Pas trouver dont le nom {verifyStudent.firstName}  et le code {request.data.get('code')} nest Pas trouver insrire dans le branch {branch_exist.nameBranch}  et le language {request.data.get('language')} not found ou une error lors de recherche"} , status=status.HTTP_404_NOT_FOUND)
        piement=Paiement.objects.filter(idInscrire__in=inscrieEtd , note='Not Completed')
        if piement.exists():
            return Response({"data":False})
        return Response({"data":True})
        
             



@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def addTimeView(request) :
    if request.method == 'POST':
        data ={
                'codeTime':request.data.get('codeTime'),
                'date_debut':request.data.get('date_debut'),
                'date_fin':request.data.get('date_fin'),
                'branch':request.user.branch
        }

        timeSerializer=TimeSerializer(data=data)
        if timeSerializer.is_valid() :
            timeSerializer.save()
            return Response(timeSerializer.data)
        return Response(timeSerializer.errors , status=status.HTTP_404_NOT_FOUND)
@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])    
def checkSessionOuverte(request):
    if request.method == 'GET':
        branch=request.user.branch
        session=Seasson.objects.filter(status=True , branch=branch)
        if session.exists():
            return Response({'data':True})
        else :
            return Response({'data':False})
     

# @api_view(['POST'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated , IsScolariteUserRole])
# def addClassView(request) :
#      if request.method == 'POST':
#         if request.data.get('language') and  request.data.get('language') :
#             print(request.data)
#             language=request.data.get('language')
#             print(language)
#             levelname=request.data.get('level')
#             verifieLanguage=Language.objects.filter(name=language).first()
#             if not verifieLanguage:
#                 return Response({"data":"Language Nest pas trouver ...."} , status=status.HTTP_404_NOT_FOUND)
        
#             branch=request.user.branch
#             branch_exist=Branch.objects.filter(nameBranch=branch).first()
#             if not branch_exist:
#                 return Response({"data":"Branch  Nest pas trouver ...."} , status=status.HTTP_404_NOT_FOUND)
        
#             languagelevel=Level.objects.filter(name=levelname , language=verifieLanguage.name).first()
#             if not languagelevel:
#                 return Response({"data":f"level {levelname} nest pas trouver dans le langue {verifieLanguage.name}  ...."} , status=status.HTTP_404_NOT_FOUND)
#             departement=DepartementOfBranch.objects.filter(departementName=request.data.get('departement') , branch=branch_exist).first()
#             if not departement:
#                 return Response({'data':'Departement  Nest pas trouver ....'} , status=status.HTTP_404_NOT_FOUND)
#             time=Time.objects.filter(codeTime=request.data.get('timeCode') , branch=branch_exist).first()
#             if not time:
#                 return Response({'data':'Time  Nest pas trouver ....'} , status=status.HTTP_404_NOT_FOUND)
#             data={
#                         'code_class':request.data.get('code_class'),
#                         'departement':departement.departementName,
#                         'capacite':request.data.get('capacite'),
#                         'level':languagelevel.name,
#                         'time':time.id
#                 }
#             print(data)
#             classSerializer=ClassSerializer(data=data)
#             if classSerializer.is_valid() :
#                     classSerializer.save()
#                     return Response({'data':'Class Ajouter avec Succes ...'})
#             return Response(classSerializer.errors ,status=status.HTTP_404_NOT_FOUND)
        
#         return Response({'data' :'information no complet ....'} , status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated, IsScolariteUserRole])
def addClassView(request):
    if request.method == 'POST':
        if request.data.get('language') and request.data.get('language'):
            print(request.data)
            language = request.data.get('language')
            print(language)
            levelname = request.data.get('level')
            verifieLanguage = Language.objects.filter(name=language).first()
            if not verifieLanguage:
                return Response({"data": "Language not found..."}, status=status.HTTP_404_NOT_FOUND)
        
            branch = request.user.branch
            branch_exist = Branch.objects.filter(nameBranch=branch).first()
            if not branch_exist:
                return Response({"data": "Branch not found..."}, status=status.HTTP_404_NOT_FOUND)
        
            languagelevel = Level.objects.filter(name=levelname, language=verifieLanguage.name).first()
            if not languagelevel:
                return Response({"data": f"Level {levelname} not found in language {verifieLanguage.name}..."}, status=status.HTTP_404_NOT_FOUND)
            
            departement = DepartementOfBranch.objects.filter(departementName=request.data.get('departement'), branch=branch_exist).first()
            if not departement:
                return Response({'data': 'Department not found...'}, status=status.HTTP_404_NOT_FOUND)
            
            time = Time.objects.filter(codeTime=request.data.get('timeCode'), branch=branch_exist).first()
            if not time:
                return Response({'data': 'Time not found...'}, status=status.HTTP_404_NOT_FOUND)
            
            data = {
                'code_class': request.data.get('code_class'),
                'departement': departement.departementName,
                'capacite': request.data.get('capacite'),
                'level': languagelevel.name,
                'time': time.id
            }
            print(data)
            classSerializer = ClassSerializer(data=data)
            if classSerializer.is_valid():
                classSerializer.save()
                return Response({'data': 'Class added successfully...'})
            return Response(classSerializer.errors, status=status.HTTP_404_NOT_FOUND)
        
        return Response({'data': 'Incomplete information...'}, status=status.HTTP_404_NOT_FOUND)
      
     


from rest_framework.pagination import PageNumberPagination
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.permissions import IsAuthenticated
from .permissions import IsScolariteUserRole
from .serializers import serializerClasses
from .models import Classes

class StandardResultsSetPagination(PageNumberPagination):
    page_size = 8  # Nombre d'éléments par page
    page_size_query_param = 'page_size'
    max_page_size = 100

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated, IsScolariteUserRole])
def listClassView(request):
    if request.method == 'GET':
        branch = request.user.branch
        queryset = Classes.objects.filter(departement__branch__nameBranch=branch).order_by('code_class')
        
        # Filtrage par terme de recherche
        search_term = request.query_params.get('search', None)
        if search_term:
            queryset = queryset.filter(
                Q(code_class__icontains=search_term) |
                Q(departement__departementName__icontains=search_term) |
                Q(level__name__icontains=search_term) |
                Q(time__codeTime__icontains=search_term)
            )
        
        paginator = StandardResultsSetPagination()
        result_page = paginator.paginate_queryset(queryset, request)
        serializerClass = serializerClasses(result_page, many=True)
        
        return paginator.get_paginated_response(serializerClass.data)


    

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated, IsScolariteUserRole])
def getClassView(request):
    if request.method == 'GET':
        branch = request.user.branch
        queryset = Classes.objects.filter(departement__branch__nameBranch=branch).order_by('code_class')
        
        serializerClass = serializerClasses(queryset, many=True)
        
        return Response(serializerClass.data)
    
@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated, IsScolariteUserRole])
def getClassSessionView(request, sessionid):
    if request.method == 'GET':
        branch = request.user.branch
        clas=LanguageLevelSeassonEtudiant.objects.filter(seasson=sessionid).values_list('classOflearning', flat=True).distinct()
        queryset = Classes.objects.filter(departement__branch=branch  , id__in=clas).order_by('code_class')
        
        # Filtrage par terme de recherche
        search_term = request.query_params.get('search', None)
        if search_term:
            queryset = queryset.filter(
                Q(code_class__icontains=search_term) |
                Q(departement__departementName__icontains=search_term) |
                Q(level__name__icontains=search_term) |
                Q(time__codeTime__icontains=search_term)
            )
        
        # paginator = StandardResultsSetPagination()
        # result_page = paginator.paginate_queryset(queryset, request)
        serializerClass = serializerClasses(queryset, many=True)

        return Response(serializerClass.data)

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def  getClassLevel(request , level) :
       if  request.method == 'GET':
            branch=request.user.branch
            allClass=Classes.objects.filter(departement__branch__nameBranch=branch , level=level)
            serializerClass=serializerClassesLevel(allClass , many=True)
            return Response(serializerClass.data)
# serializerClassesLevel

# @api_view(['PUT' , 'GET' , 'DELETE'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated , IsScolariteUserRole])
# def editClassView(request , codeclass) :
#     if request.method == 'PUT':
    #     departement=request.data.get('departement') 
        
    #     level= request.data.get('level') 
       
    #     language= request.data.get('language') 
    #     time=  request.data.get('timeCode')  
    #     print(request.data)
    #     capacite=request.data.get('capacite')  
    #     verifyDepartement=DepartementOfBranch.objects.filter(departementName=departement)
    #     verifyLanguage=Language.objects.filter(name=language)
    #     if verifyDepartement.exists(): 
    #       if verifyLanguage.exists():
    #         verifyTime=Time.objects.filter(codeTime=time , branch=request.user.branch)
    #         if verifyTime.exists():
    #             verifyLevel=Level.objects.filter(name=level , language=verifyLanguage[0].name)
    #             print(verifyLevel[0].name)
    #             if verifyLevel.exists():
    #                 try:
    #                     classes=Classes.objects.get(id=codeclass)
    #                 except Classes.DoesNotExist:
    #                     return Response( {'class' :' class mesixt pas'})
                    
    #                 data = {
    #                     'departement':departement,
    #                     'code_class':request.data.get('code_class'),
    #                     'time':verifyTime[0].id,
    #                     'capacite':capacite,
    #                     'level':verifyLevel[0].name,

    #                 }
    #                 serializersClass=ClassSerializer(data=data , instance=classes)
    #                 if serializersClass.is_valid():
    #                     serializersClass.save()
    #                     return Response(serializersClass.data)
                    
    #                 return Response(serializersClass.errors , status=status.HTTP_400_BAD_REQUEST)
    #             else :
    #               return Response( {'data' :'Levl  Nexist pas'} , status=status.HTTP_400_BAD_REQUEST)
                
    #         else :
    #          return Response( {'data' :'Time  Nexist pas'} , status=status.HTTP_400_BAD_REQUEST)
    #       else :
    #         return Response( {'data' :'language Nexist pas'} , status=status.HTTP_400_BAD_REQUEST)
            
    #     else :
    #         return Response( {'data' :'Department Nexist pas'}, status=status.HTTP_400_BAD_REQUEST)
        




    # if request.method == 'GET':
    #      print(codeclass)
    #      try:
    #             classes=Classes.objects.get(id=codeclass)
    #      except Classes.DoesNotExist:
    #             return Response( {'class' :' class mesixt pas'})
    #      serializerGetClass=serializerClasses(classes)
        
    #      return Response(serializerGetClass.data)
    
    # if request.method == 'DELETE':
    #     try:
    #      foundClass=Classes.objects.get(id=codeclass , departement__branch__nameBranch=request.user.branch )
    #     except Classes.DoesNotExist:
    #         return Response({
    #             'data':'The Class Does not Exist '
    #         })
    #     verifyClassContientStudent=LanguageLevelSeassonEtudiant.objects.filter(classOflearning=foundClass.id).first()
    #     if verifyClassContientStudent:
    #          return Response({
    #             'data':"On peut pas Supprimer le class Car elle contient de etudiant . la Suppression est impossible "
    #         }, status=status.HTTP_400_BAD_REQUEST)
             
    #     foundClass.delete()
    #     return Response({
    #         'deletd':"deletetd Class"
    #     })



@api_view(['PUT', 'GET', 'DELETE'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated, IsScolariteUserRole])
def editClassView(request, codeclass):
    if request.method == 'PUT':
        departement = request.data.get('departement')
        level = request.data.get('level')
        language = request.data.get('language')
        time = request.data.get('timeCode')
        capacite = request.data.get('capacite')
        
        verifyDepartement = DepartementOfBranch.objects.filter(departementName=departement)
        verifyLanguage = Language.objects.filter(name=language)
        
        if not verifyDepartement.exists():
            return Response({'data': 'Department does not exist'}, status=status.HTTP_400_BAD_REQUEST)
            
        if not verifyLanguage.exists():
            return Response({'data': 'Language does not exist'}, status=status.HTTP_400_BAD_REQUEST)
            
        verifyTime = Time.objects.filter(codeTime=time, branch=request.user.branch)
        if not verifyTime.exists():
            return Response({'data': 'Time does not exist'}, status=status.HTTP_400_BAD_REQUEST)
            
        verifyLevel = Level.objects.filter(name=level, language=verifyLanguage[0].name)
        if not verifyLevel.exists():
            return Response({'data': 'Level does not exist'}, status=status.HTTP_400_BAD_REQUEST)
            
        try:
            classes = Classes.objects.get(id=codeclass)
        except Classes.DoesNotExist:
            return Response({'class': 'Class does not exist'}, status=status.HTTP_404_NOT_FOUND)
        
        data = {
            'departement': departement,
            'code_class': request.data.get('code_class'),
            'time': verifyTime[0].id,
            'capacite': capacite,
            'level': verifyLevel[0].name,
        }
        
        serializersClass = ClassSerializer(data=data, instance=classes)
        if serializersClass.is_valid():
            serializersClass.save()
            return Response(serializersClass.data)
        return Response(serializersClass.errors, status=status.HTTP_400_BAD_REQUEST)

    if request.method == 'GET':
        try:
            classes = Classes.objects.get(id=codeclass)
        except Classes.DoesNotExist:
            return Response({'class': 'Class does not exist'}, status=status.HTTP_404_NOT_FOUND)
            
        serializerGetClass = serializerClasses(classes)
        return Response(serializerGetClass.data)

    if request.method == 'DELETE':
        try:
            foundClass = Classes.objects.get(id=codeclass, departement__branch__nameBranch=request.user.branch)
        except Classes.DoesNotExist:
            return Response({'data': 'The class does not exist'}, status=status.HTTP_404_NOT_FOUND)
            
        verifyClassContientStudent = LanguageLevelSeassonEtudiant.objects.filter(classOflearning=foundClass.id).first()
        if verifyClassContientStudent:
            return Response({
                'data': "Cannot delete class because it contains students. Deletion is not possible."
            }, status=status.HTTP_400_BAD_REQUEST)
            
        foundClass.delete()
        return Response({'deleted': "Class deleted successfully"})

        

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def timeView(request) :
    if request.method == 'GET':
        times=Time.objects.filter(branch=request.user.branch)
        serializerTime=TimeSerializer(times , many=True)
        return Response(serializerTime.data)

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def gettimeView(request) :
    if request.method == 'GET':
        times=Time.objects.filter(branch=request.user.branch)
        serializerTime=TimeDetailsSerializer(times , many=True)
        return Response(serializerTime.data)
    

@api_view(['GET' , 'PUT' , 'DELETE'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def detailsTimeView(request , pk):
           try :
              foundTime=Time.objects.get(pk=pk, branch=request.user.branch)
              print(foundTime)
           except Time.DoesNotExist:
            return Response({
                'time' :'Time not found '
            })
           if request.method == 'GET' :
              serializerTimes=TimeSerializer(foundTime)
              return Response(serializerTimes.data)
           

           if request.method == 'PUT' :
               serializerEditTime=TimeSerializer(foundTime ,data=request.data)
               if serializerEditTime.is_valid():
                   serializerEditTime.save()

                   return Response({
                   'TimeUpdate' :'Time Updated Succesfully  '
                   })
               else :
                   return Response(
                serializerEditTime.errors , status=status.HTTP_400_BAD_REQUEST
                   )
           if request.method == 'DELETE' :
               foundTime.delete()
               return Response({
                   'TimeDelete' :'Time Deleted Succesfully  '
                   })



@api_view(['GET'])
def etudiantView(request) :
    if request.method == 'GET':
        etd=Etudiant.objects.all()
        serializerEtd=EtudiantSerializer(etd , many=True)
        return Response(serializerEtd.data)
    
from rest_framework import status

@api_view(['POST'])
def create_user(request):
    if request.method == 'POST':
        serializer = CustomUserSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({'message': 'User created successfully'}, status=status.HTTP_201_CREATED)
        else:
            print(serializer.errors)  # Affiche les erreurs de validation pour débogage
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def creatAdmin(request):
    if request.method == 'GET':
   
        dataT={
               'email':'Comp@gmail.com',
               'username':'Comp',
               'password':'1234',
               'branch':'TVZ',
               'is_superuser':True,
          }
        
        c=CustomUser.objects.create_user(
                                 email='elycheikh@gmail.com',
                                 username='ElyCheikh',
                                password='elycheikh',
                              role="admin"
                            )
        return Response({'data':"Succes"})
        
        

   


@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def etudiantBrSView(request):
    if request.method == 'GET':
        # Récupérer la branche de l'utilisateur authentifié
        branch = request.user.branch  # Utilisation correcte de `request.user`
        
        # Afficher la branche de l'utilisateur (utile pour déboguer)
        print(f"User's branch: {branch}")

        # Filtrer les étudiants inscrits dans cette branche
        etdInBr = InscrireEtudiantLanguage.objects.filter(branch=branch).values_list('id', flat=True)

        # Vérifier les ids des étudiants dans la branche (utile pour déboguer)
        print(f"Etudiants dans la branche {branch}: {etdInBr}")

        # Filtrer les sessions des étudiants pour la saison spécifiée
        seasson=Seasson.objects.filter(status=True)
        etdBrSession = LanguageLevelSeassonEtudiant.objects.filter(idcodeInscrire__in=etdInBr, seasson=seasson[0].name)
        
        # Sérialiser les résultats
        serializerLanguage = LanguageLevlSeansBranchSerializer(etdBrSession, many=True)

        # Retourner la réponse avec les données filtrées
        return Response(serializerLanguage.data)



@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def listEtudiantClassView(request , classs , sessionId):
    if request.method == 'GET':
        # Paramètres de la classe et de la session
        branch=request.user.branch
        classname = Classes.objects.filter(code_class=classs , departement__branch__nameBranch=branch).first()
        if not  classname:
                return Response({'data':'No class trouver '} , status=status.HTTP_404_NOT_FOUND)
        sessionName = Seasson.objects.filter(id=sessionId , branch=branch).first()
        if not sessionName:
                 return Response({'data':'No session ouvert '} , status=status.HTTP_404_NOT_FOUND)

            # Filtrer les étudiants pour la classe et la session spécifiées
        listEtudClass = LanguageLevelSeassonEtudiant.objects.filter(
                classOflearning=classname.id, seasson=sessionName.id
            )
        print(listEtudClass)
        if listEtudClass.exists():
                results = []  # Liste pour stocker les résultats
                seen = set()  # Ensemble pour éviter les doublons

                # Parcourir tous les étudiants dans la liste filtrée
                for etd in listEtudClass:
                    # On extrait les valeurs nécessaires pour la combinaison
                    
                    branch_name = etd.idcodeInscrire.branch.nameBranch
                    print(etd.idcodeInscrire.branch.nameBranch)
                    language_name = etd.idcodeInscrire.language.name
                    session_name = etd.seasson.name
                    class_code = etd.classOflearning.code_class
                    student_name = etd.idcodeInscrire.etudiant.firstName
                    student_code = etd.idcodeInscrire.code

                    # Vérifier si cette combinaison (branch, language, session, class) a déjà été ajoutée
                    if (branch_name, language_name, session_name, class_code) not in seen:
                        # Ajouter une nouvelle entrée si elle n'existe pas
                        results.append({
                            'branch': branch_name,
                            'language': language_name,
                            'seasson': session_name,
                            'classOflearning': class_code,
                            'etudiant': [{
                                'name': student_name,
                                'code': student_code
                            }]
                        })
                        # Marquer cette combinaison comme déjà ajoutée
                        seen.add((branch_name, language_name, session_name, class_code))
                    else:
                        # Si la combinaison existe déjà, on ajoute l'étudiant à la liste des étudiants
                        for entry in results:
                            if (entry['branch'], entry['language'], entry['seasson'], entry['classOflearning']) == \
                                    (branch_name, language_name, session_name, class_code):
                                entry['etudiant'].append({
                                    'name': student_name,
                                    'code': student_code
                                })

                # Retourner la réponse formatée
                return Response(results)
            

        
        return Response({
            'data':'class Nexit pas'
        })

from django.utils import timezone

@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def absenceEtdView(request):
    if request.method == 'POST':
        dataAbsence=request.data.get('dataAbscence')
        matiere=request.data.get('matiere')
        matiere = json.loads(matiere)
        print(matiere)
        matiereExist=Matiere.objects.filter(nameOfMatiere=matiere.get('matiereName'))
        print(matiereExist)
        # print(matiereExist)
        if matiereExist.exists():
            dataAbsence = json.loads(dataAbsence)
            # print(dataAbsence)
            for student in dataAbsence:
                verifyEtd=Etudiant.objects.filter(firstName=student['name'])
                verifySesion=Seasson.objects.filter(status=True)
                branch=Branch.objects.filter(nameBranch=request.user.branch)
                codeInscrire=InscrireEtudiantLanguage.objects.filter(language=matiereExist[0].language ,branch=branch[0].nameBranch ,etudiant=verifyEtd[0].id)
                print(codeInscrire)
                className=Classes.objects.filter(code_class=matiere.get('className'))
                if verifyEtd.exists():
                    abscence_etudiant = AbscenceEtudiant(
                                            etudiant=verifyEtd[0],
                                            seasson=verifySesion[0],  
                                            matiere=matiereExist[0],
                                            branch=branch[0],  
                                            codeInscrireEtd=codeInscrire[0],
                                            className=className[0],
                                            abscence=student['present'],
                                            jours=matiere.get('jours')
                                        )
                    abscence_etudiant.save()  
                    # print(student['name'])
        

    # print(matiere)
            return Response({
                'data':'Abscence Ajouter'
            })
 



@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def global_student_search(request):
    if request.method == 'GET':
        search_query = request.GET.get('search', '').strip()
        
        if not search_query:
            return Response({'data': []}, status=status.HTTP_200_OK)
        std=LanguageLevelSeassonEtudiant.objects.filter(idcodeInscrire__branch=request.user.branch)
        enrollments =std.filter(
            Q(idcodeInscrire__etudiant__firstName__icontains=search_query) |
            Q(idcodeInscrire__etudiant__username__icontains=search_query) |
            Q(idcodeInscrire__code__icontains=search_query)
        ).select_related(
            'idcodeInscrire__etudiant',
            'seasson',
            'classOflearning'
        ).distinct()
        
        
        results = []
        for enrollment in enrollments:
            student = enrollment.idcodeInscrire.etudiant
            results.append({
                'id': student.id,
                'code': enrollment.idcodeInscrire.code,
                'photo': student.photo,
                'first_name': student.firstName,
                'last_name': student.username,
                'phone': student.phone,
                'matricule': enrollment.idcodeInscrire.code,
                'session_info': { 
                    'session_name': enrollment.seasson.name,
                    'start_date': enrollment.seasson.date_debut,
                    'end_date': enrollment.seasson.date_fin,
                    'year': enrollment.seasson.annee,
                    'class': enrollment.classOflearning.code_class if enrollment.classOflearning else None
                }
            })
        
        return Response({'data': results}, status=status.HTTP_200_OK)





                        
                  
            
                    

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from decimal import Decimal
from django.utils.timezone import now

# @api_view(['POST'])
# @permission_classes([IsAuthenticated])
# def registerStudentWithTicket(request):
#     try:
#         branch = request.user.branch
#         data = request.data
#         student_info = data.get('student', {})
#         ticket_info = data.get('ticket', {})

#         # 1. Validate class
#         classes = Classes.objects.filter(
#             code_class=student_info.get('class'),
#             time=student_info.get('time'),
#             departement__branch__nameBranch=branch
#         ).first()
#         if not classes:
#             return Response({'data': f'Classe {student_info.get("class")} not found for branch {branch}'}, status=404)

#         # 2. Validate student
#         etudiant = Etudiant.objects.filter(firstName=student_info.get('firstName') , username=student_info.get('username')).first()
#         if not etudiant:
#             return Response({'data': f"Etudiant {student_info.get('firstName')} non trouvé"}, status=404)

#         # 3. Validate branch & language
#         branch_obj = Branch.objects.filter(nameBranch=branch).first()
#         language_obj = Language.objects.filter(name=student_info.get('language')).first()
#         if not branch_obj or not language_obj:
#             return Response({'data': 'Branch ou Language non trouvé'}, status=404)

#         # 4. Validate student enrollment
#         inscrieEtd = InscrireEtudiantLanguage.objects.filter(
#             branch=branch_obj,
#             language=language_obj,
#             etudiant=etudiant,
#             code=student_info.get('code')
#         ).first()
#         if not inscrieEtd:
#             return Response({'data': 'Inscription introuvable'}, status=404)

#         # 5. Get current session
#         seasson = Seasson.objects.filter(status=True , branch=branch_obj.id).first()
#         if not seasson:
#             return Response({'data': 'Aucune session active'}, status=404)

#         # 6. Check if already registered
#         already_registered = LanguageLevelSeassonEtudiant.objects.filter(
#             seasson=seasson,
#             idcodeInscrire=inscrieEtd
#         ).exists()
#         if already_registered:
#             return Response({'data': 'Déjà inscrit dans cette session'}, status=400)

#         # 7. Create LanguageLevelSeassonEtudiant
#         level_obj = LanguageLevelSeassonEtudiant.objects.create(
#             idcodeInscrire=inscrieEtd,
#             seasson=seasson,
#             classOflearning=classes
#         )

#         # 8. Create Paiement
#         a=Paiement.objects.create(
#             etudiant=etudiant,
#             seasson=seasson,
#             idInscrire=inscrieEtd,
#             levelLanguage=level_obj,
#             prix=Decimal(ticket_info.get('payment')),
#             note=ticket_info.get('note', ''),
#             details="Inscription avec ticket",
#             date=ticket_info.get('date', now())
#         )
#         budget=Budget.objects.filter(branch=branch_obj.id , seasson=seasson.id).first()
#         if not  budget:
#                 raise ValueError("Budget  not found ")
#         budget.prix+=a.prix
#         budget.save()

#         serilaier=SerializerGetDetails(a , many=False)
        
        
#         return Response({'data': 'Inscription et paiement enregistrés' , 
#                          'info':serilaier.data
#                          }, status=201)

#     except Exception as e:
#         return Response({'error': str(e)}, status=500)



@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated | IsScolariteUserRole])
def registerStudentWithTicket(request , sessionId):
    try:
        branch = request.user.branch
        data = request.data
        student_info = data.get('student', {})
        ticket_info = data.get('ticket', {})

        # 1. Validate class
        classes = Classes.objects.filter(
            code_class=student_info.get('class'),
            time=student_info.get('time'),
            departement__branch__nameBranch=branch,
            level__language__name=student_info.get('language')
        ).first()
        if not classes:
            return Response({'data': f'Class {student_info.get("class")}    {student_info.get("language")}  not found for branch {branch}'}, 
                          status=status.HTTP_404_NOT_FOUND)

        # 2. Validate student
        # etudiant = Etudiant.objects.filter(
        #     firstName=student_info.get('firstName'),
        #     username=student_info.get('username')
        # ).first()
        # if not etudiant:
        #     return Response({'data': f"Student {student_info.get('firstName')} not found"}, 
        #                   status=status.HTTP_404_NOT_FOUND)

        # 3. Validate branch & language
        branch_obj = Branch.objects.filter(nameBranch=branch).first()
        language_obj = Language.objects.filter(name=student_info.get('language')).first()
        if not branch_obj or not language_obj:
            return Response({'data': 'Branch or Language not found'}, 
                          status=status.HTTP_404_NOT_FOUND)

        # 4. Validate student enrollment
        inscrieEtd = InscrireEtudiantLanguage.objects.filter(
            branch=branch_obj,
            language=language_obj,
            etudiant__firstName=student_info.get('firstName'),
            etudiant__username=student_info.get('username'),
            code=student_info.get('code')
        ).first()
        if not inscrieEtd:
            return Response({'data': 'Registration not found'}, 
                          status=status.HTTP_404_NOT_FOUND)

        # 5. Get current session
        seasson = Seasson.objects.filter(id=sessionId, branch=branch_obj.nameBranch).first()
        if not seasson:
            return Response({'data': 'No active session found'}, 
                          status=status.HTTP_404_NOT_FOUND)

        # 6. Check if already registered
        already_registered = LanguageLevelSeassonEtudiant.objects.filter(
            seasson=seasson,
            idcodeInscrire=inscrieEtd
        ).exists()
        if already_registered:
            return Response({'data': 'Already registered for this session'}, 
                          status=status.HTTP_400_BAD_REQUEST)

        # 7. Create LanguageLevelSeassonEtudiant
        level_obj = LanguageLevelSeassonEtudiant.objects.create(
            idcodeInscrire=inscrieEtd,
            seasson=seasson,
            classOflearning=classes
        )

        # 8. Create Payment
        payment = Paiement.objects.create(
            etudiant=inscrieEtd.etudiant,
            seasson=seasson,
            idInscrire=inscrieEtd,
            levelLanguage=level_obj,
            prix=int(ticket_info.get('payment')),
            note=ticket_info.get('note', ''),
            details=f"Paiement Student  {inscrieEtd.etudiant.firstName}  {inscrieEtd.etudiant.username}",
            date=ticket_info.get('date', now())
        )
        
        # Update budget
        budget = Budget.objects.filter(branch=branch_obj.nameBranch, seasson=seasson.id).first()
        if not budget:
            raise ValueError("Budget not found")
        budget.prix += payment.prix
        budget.save()

        serializer = SerializerGetDetails(payment, many=False)
        
        return Response({
            'data': 'Registration and payment recorded successfully',
            'info': serializer.data
        }, status=status.HTTP_201_CREATED)

    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    


       
             
          

             
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from .permissions import IsScolariteUserRole
from .models import (
    Seasson, Branch, Classes, Etudiant, Language, 
    InscrireEtudiantLanguage, LanguageLevelSeassonEtudiant, Paiement
)
from .serializers import (
    InscrireEtudiantLanguageSerializer,
    LanguageLevelSeassonEtudiantSerializer,
    DetailsEtudiantSerializer
)
from decimal import Decimal

# @api_view(['POST'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated, IsScolariteUserRole])
# def addEtdOnBranchdView(request):
#     try:
#         data = request.data
#         student_info = data.get('student', {})
#         ticket_info = data.get('ticket', {})
#         first_name = student_info.get('firstName')
#         code = student_info.get('code')
#         class_code = student_info.get('class')
#         language_name = student_info.get('language')
#         payment_amount = ticket_info.get('payment')
#         note = ticket_info.get('note', '')

#         seasson = Seasson.objects.filter(status=True).first()
#         if not seasson:
#             return Response({'data': 'Session ouverte introuvable'}, status=status.HTTP_404_NOT_FOUND)

#         user_branch_name = request.user.branch
#         branch = Branch.objects.filter(nameBranch=user_branch_name).first()
#         if not branch:
#             return Response({'data': 'Branche introuvable'}, status=status.HTTP_404_NOT_FOUND)

#         class_of_learning = Classes.objects.filter(
#             code_class=class_code,
#             departement__branch__nameBranch=branch.nameBranch
#         ).first()
#         if not class_of_learning:
#             return Response({'data': f"Classe '{class_code}' introuvable"}, status=status.HTTP_404_NOT_FOUND)

#         student = Etudiant.objects.filter(firstName=first_name).first()
#         if not student:
#             return Response({'data': f"Étudiant nommé '{first_name}' introuvable"}, status=status.HTTP_404_NOT_FOUND)

#         language = Language.objects.filter(name=language_name).first()
#         if not language:
#             return Response({'data': f"Langue '{language_name}' introuvable"}, status=status.HTTP_404_NOT_FOUND)

#         existing = InscrireEtudiantLanguage.objects.filter(
#             etudiant=student, branch=branch, language=language
#         ).first()
#         if existing:
#             return Response({'data': 'Étudiant déjà inscrit dans cette branche et cette langue'}, status=status.HTTP_400_BAD_REQUEST)

#         # Enregistrement de l'inscription
#         inscription_data = {
#             'etudiant': student.id,
#             'code': code,
#             'language': language.name,
#             'branch': branch.nameBranch
#         }
#         serializer_inscription = InscrireEtudiantLanguageSerializer(data=inscription_data)
#         if serializer_inscription.is_valid():
#             inscription = serializer_inscription.save()
#         else:
#             return Response(serializer_inscription.errors, status=status.HTTP_400_BAD_REQUEST)

#         # Association à la session et la classe
#         level_data = {
#             'idcodeInscrire': inscription.id,
#             'seasson': seasson.id,
#             'classOflearning': class_of_learning.id
#         }
#         serializer_level = LanguageLevelSeassonEtudiantSerializer(data=level_data)
#         if serializer_level.is_valid():
#             level = serializer_level.save()
#         else:
#             return Response(serializer_level.errors, status=status.HTTP_400_BAD_REQUEST)

#         # Paiement
#         a=Paiement.objects.create(
#             etudiant=student,
#             seasson=seasson,
#             idInscrire=inscription,
#             levelLanguage=level,
#             prix=Decimal(payment_amount),
#             note=note,
#             details=f"Paiement de l'inscription pour la langue {language.name} - classe {class_code}"
#         )
#         serilaier=SerializerGetDetails(a , many=False)

#         return Response({'data': 'Inscription et paiement enregistrés' , 
#                          'info':serilaier.data
#                          }, status=201)
                         
#     except Exception as e:
#         return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


from django.db import transaction
from decimal import Decimal
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from .permissions import IsScolariteUserRole  # ton permission custom

from django.db import transaction, IntegrityError
from decimal import Decimal
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from .permissions import IsScolariteUserRole
from django.db import transaction
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.authentication import JWTAuthentication
from decimal import Decimal
from .permissions import IsScolariteUserRole
from django.db import transaction, connection
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.authentication import JWTAuthentication
from decimal import Decimal
from .permissions import IsScolariteUserRole

@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated, IsScolariteUserRole])
def addEtdOnBranchdView(request , sessionId):
    print("🔧 [START] addEtdOnBranchdView")

    try:
        with transaction.atomic():
            print("🔐 Transaction ouverte ? =>", connection.in_atomic_block)
            sid = transaction.savepoint()
            print("✅ Savepoint créé")

            try:
                data = request.data
                student_info = data.get('student', {})
                ticket_info = data.get('ticket', {})

                print("📦 Données reçues:", student_info, ticket_info)
                print(student_info.get('time'))
                first_name = student_info.get('firstName')
                username=student_info.get('username')
                code = student_info.get('code')
                class_code = student_info.get('class')
                language_name = student_info.get('language')
                payment_amount = ticket_info.get('payment')
                note = ticket_info.get('note', '')
                idEtd=student_info.get('id')

                print("📌 Étape 1: Vérification de la session")

                print("📌 Étape 2: Vérification de la branche")
                branch = Branch.objects.filter(nameBranch=request.user.branch).first()
                if not branch:
                    raise ValueError("Branche introuvable")
                seasson = Seasson.objects.filter(id=sessionId , branch=branch.nameBranch).first()
                if not seasson:
                    raise ValueError("Session ouverte introuvable")

                print("📌 Étape 3: Vérification de la classe")
                class_of_learning = Classes.objects.filter(
                    code_class=class_code,
                    time=student_info.get('time'),
                    departement__branch__nameBranch=branch.nameBranch, 
                    level__language__name=language_name
                ).first()
                if not class_of_learning:
                    raise ValueError(f"Classe '{class_code}'   '{language_name}' introuvable")

                print("📌 Étape 4: Vérification de l'étudiant")
                student = Etudiant.objects.filter(id=idEtd, firstName=first_name , username=username).first()
                if not student:
                    raise ValueError(f"Étudiant '{first_name}' introuvable")

                print("📌 Étape 5: Vérification de la langue")
                language = Language.objects.filter(name=language_name).first()
                if not language:
                    raise ValueError(f"Langue '{language_name}' introuvable")

                print("📌 Étape 6: Vérification de l'inscription existante")
                existing = InscrireEtudiantLanguage.objects.filter(
                    etudiant=student, branch=branch, language=language
                ).exists()
                if existing:
                    raise ValueError("Étudiant déjà inscrit dans cette branche et cette langue")

                print("📌 Étape 7: Création de l'inscription")
                serializer_inscription = InscrireEtudiantLanguageSerializer(data={
                    'etudiant': student.id,
                    'code': code,
                    'language': language.name,
                    'branch': branch.nameBranch
                })
                serializer_inscription.is_valid(raise_exception=True)
                inscription = serializer_inscription.save()

                print("📌 Étape 8: Création du niveau")
                serializer_level = LanguageLevelSeassonEtudiantSerializer(data={
                    'idcodeInscrire': inscription.id,
                    'seasson': seasson.id,
                    'classOflearning': class_of_learning.id
                })
                serializer_level.is_valid(raise_exception=True)
                level = serializer_level.save()

                print("📌 Étape 9: Création du paiement")
                paiement = Paiement.objects.create(
                    etudiant=student,
                    seasson=seasson,
                    idInscrire=inscription,
                    levelLanguage=level,
                    prix=int(payment_amount),
                    note=note,
                    details=f"Paiement Student {student.firstName}  {student.username}"
                )
                budget=Budget.objects.filter(branch=branch.nameBranch , seasson=seasson.id).first()
                if not  budget:
                       raise ValueError("Budget  not found ")
                budget.prix+=paiement.prix
                budget.save()
                print("📌 Étape 10: Sérialisation de la réponse")
                serializer_response = SerializerGetDetails(paiement, many=False)

                print("✅ [SUCCÈS] Inscription et paiement enregistrés")
                return Response({'data': 'Inscription et paiement enregistrés', 'info': serializer_response.data}, status=201)

            except Exception as inner_exception:
                print("❌ [ERREUR] Pendant l'opération transactionnelle :", str(inner_exception))
                transaction.savepoint_rollback(sid)
                raise inner_exception

    except Exception as e:
        print("❌ [ERREUR GLOBALE] :", str(e))
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)




@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def handelEtdClassView(request , codeClass):
    if request.method == 'GET':
        # branch= request.user.branch
        # dept=DepartementOfBranch.objects.filter(branch=branch)
        branch=request.user.branch
        
        classcode=Classes.objects.filter(id=codeClass).first()
        if not classcode:
             return Response({'data':'Session Not Ouvert'} , status=status.HTTP_404_NOT_FOUND)
        # seasson=Seasson.objects.filter(status=True , branch=classcode.departement.branch.nameBranch).first()
        session = Seasson.objects.filter(
            branch=classcode.departement.branch.nameBranch , status=True
        ).first()
        if not session:
             return Response({'data':'Session Not Ouvert'} , status=status.HTTP_404_NOT_FOUND)
        

                

        
        
        afficheEtdsClass=LanguageLevelSeassonEtudiant.objects.filter(classOflearning=classcode.id , seasson=session.id)
        print(afficheEtdsClass)
        serializer=LanguageLevelSeassonEtudiantDataSerializer(afficheEtdsClass, many=True)
        return Response(serializer.data)
       





# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated])
# @api_view(['POST'])
# def addNoteEtudiant(request):
#     if request.method == 'POST':
#         teacherEmail=request.user.email
#         print(request.data)
#         classe=Classes.objects.filter(id=request.data.get('className') , departement=request.data.get('departement')).first()
#         if not classe:
#              return Response({'data':f"Class  {request.data.get('className')} nest pas trouver dans le departement {request.data.get('departement')}   "} , status=status.HTTP_404_NOT_FOUND)
#         branch =classe.departement.branch.nameBranch
#         teacherBranch=TeacherBranch.objects.filter(teacherId__email=teacherEmail , branchName=branch).first()
#         if not teacherBranch:
#              return Response({'data':'Teacher Nest pas trouver dans le Branch'} , status=status.HTTP_404_NOT_FOUND)
#         classTeacher=GroupClassAssocieAuTeacher.objects.filter(className=classe.id , teacher__email=teacherEmail).first()
#         if not  classTeacher:
#             return Response({'data':f" Class  {request.data.get('className')} nest pas trouver Associe au teacher   "} , status=status.HTTP_404_NOT_FOUND)
#         matiere=MatiereLevel.objects.filter(level=classe.level.name , matiere=request.data.get('matiere')).first()
#         if not matiere:
#              return Response ({'data':"Matiere Nest Trouver pour cette Nouveau "} , status=status.HTTP_404_NOT_FOUND)
        
#         matiereAssocieAuTeacher=TeacherMatiere.objects.filter(branchteacher=teacherBranch.id , matiere=matiere.matiere.nameOfMatiere , classe=classe.id).first()
#         if not  matiereAssocieAuTeacher:
#              return Response({'data':"Matiere Nest pas Associe Au Teacher "} , status=status.HTTP_404_NOT_FOUND)
        
#         verifYEtudiant=Etudiant.objects.filter(firstName=request.data.get('name')).first()
#         if not verifYEtudiant:
#              return Response({'data':"Etudiant  Nest pas  Trouver "} , status=status.HTTP_404_NOT_FOUND)
       
#         languageExist=Language.objects.filter(name=request.data.get('language')).first()
#         if not languageExist:
#              return Response({'data':"Language   Nest pas  Trouver "} , status=status.HTTP_404_NOT_FOUND)
           
#         verifyInsrireEtd=InscrireEtudiantLanguage.objects.filter(code=request.data.get('code') , etudiant=verifYEtudiant.id , branch=branch , language=languageExist.name).first()
#         if not verifyInsrireEtd:
#                 return Response({'data':'Etudiant nest Pas trouver Inscrire dans le Langue  '} , status=status.HTTP_404_NOT_FOUND)    
            
#         seasson=Seasson.objects.filter(status=True ,branch=branch).first()
#         print(seasson)
#         if not seasson:
#                 return Response({'data':'Session nest Pas Ouvert'} , status=status.HTTP_404_NOT_FOUND)    
            

#         noteDejaAjouter=ResultsOfMatiere.objects.filter(etudiant=verifYEtudiant.id , matiereLevel=matiere.id , idInscrireEtudiant=verifyInsrireEtd.id , seasson=seasson.id).first()
#         if noteDejaAjouter:
#               return Response({'data':f"Note de cette Natiere  {matiereAssocieAuTeacher.matiere.nameOfMatiere} est deja ajouter "} , status=status.HTTP_200_OK)
       
#         print(request.data.get('tp'))
                               
#         data={
#                                     'etudiant':verifYEtudiant.id,
#                                     'matiereLevel':matiere.id,
#                                     'seasson':seasson.id,
#                                     'idInscrireEtudiant':verifyInsrireEtd.id,
#                                     'noteDevoir':request.data.get('devoir'),
#                                     'note_tp':request.data.get('tp'),
#                                     # 'moyenneMatiere':(float(request.data.get('devoir')) * 0.4) + (float(request.data.get('examan')) * 0.6)
#                                 }
                               
#         serializer=ResultsOfMatiereSerializer(data=data)
#         if serializer.is_valid ():
#                 serializer.save()
#                 return Response(serializer.data)
#                # return Response({'data':'succes'})
#         else :      
#           return Response(serializer.errors , status=status.HTTP_400_BAD_REQUEST)            
                       


@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
@api_view(['POST'])
def addNoteEtudiant(request):
    if request.method == 'POST':
        try:
            teacher_email = request.user.email
            data = request.data
            
            # Validation des données de base
            if not all(key in data for key in ['className', 'departement', 'matiere', 'name', 'code', 'language', 'devoir']):
                return Response({'error': 'Données manquantes'}, status=status.HTTP_400_BAD_REQUEST)
            
            # Conversion des notes en float
            try:
                note_devoir = float(data['devoir'])
                
                if data.get('tp') and data.get('coefTP'):
                    tp = float(data['tp'])
                    coef_tp = int(data['coefTP'])
                    if coef_tp == 0:
                        return Response({'error': 'Le coefficient TP ne peut pas être 0'}, status=status.HTTP_400_BAD_REQUEST)
                    note_tp = (tp * 100) / coef_tp
                else:
                    note_tp = None

            except (ValueError, TypeError):
                return Response({'error': 'Les notes et coefficients doivent être des nombres valides'}, status=status.HTTP_400_BAD_REQUEST)

            
            # Vérification de la classe
            classe = Classes.objects.filter(
                id=data['className'],
                departement=data['departement']
            ).first()
            if not classe:
                return Response(
                    {'error': f"Classe {data['className']} introuvable dans le département {data['departement']}"},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Vérification de l'enseignant
            branch = classe.departement.branch.nameBranch
            print(branch)
            teacher_branch = TeacherBranch.objects.filter(
                teacherId__email=teacher_email,
                branchName=branch
            ).first()
            if not teacher_branch:
                return Response(
                    {'error': 'Enseignant non trouvé dans cette branche'},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            # Vérification de l'association classe-enseignant
            class_teacher = GroupClassAssocieAuTeacher.objects.filter(
                className=classe.id,
                teacher__email=teacher_email
            ).first()
            if not class_teacher:
                return Response(
                    {'error': f"Classe {data['className']} non associée à cet enseignant"},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            # Vérification de la matière
            matiere = MatiereLevel.objects.filter(
                level=classe.level.name,
                matiere=data['matiere']
            ).first()
            if not matiere:
                return Response(
                    {'error': "Matière introuvable pour ce niveau"},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Vérification de l'association matière-enseignant
            matiere_teacher = TeacherMatiere.objects.filter(
                branchteacher=teacher_branch.id,
                matiere=matiere.matiere.nameOfMatiere,
                classe=classe.id
            ).first()
            if not matiere_teacher:
                return Response(
                    {'error': "Matière non associée à cet enseignant"},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            # Vérification de l'étudiant
            etudiant = Etudiant.objects.filter(
                id=data['name']
            ).first()
            if not etudiant:
                return Response(
                    {'error': "Étudiant non trouvé"},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Vérification de la langue
            language = Language.objects.filter(
                name=data['language']
            ).first()
            if not language:
                return Response(
                    {'error': "Langue non trouvée"},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Vérification de l'inscription
            inscription = InscrireEtudiantLanguage.objects.filter(
                code=data['code'],
                etudiant__id=etudiant.id,
                branch=branch,
                language=language.name
            ).first()
            if not inscription:
                return Response(
                    {'error': 'Étudiant non inscrit dans cette langue'},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Vérification de la session
            # seasson = Seasson.objects.filter(
            #     status=True,
            #     branch=branch
            # ).first()
            session = Seasson.objects.filter(
                branch=branch, status=True
            ).first()
            if not session:
                return Response(
                    {'error': 'Session non ouverte'},
                    status=status.HTTP_404_NOT_FOUND
                )

            

            
            
            # Vérification si la note existe déjà
            existing_note = ResultsOfMatiere.objects.filter(
                etudiant=inscription.etudiant.id,
                matiereLevel=matiere.id,
                idInscrireEtudiant=inscription.id,
                seasson=session.id
            ).first()
            if existing_note:
                return Response(
                    {'error': f"Note pour la matière {matiere.matiere.nameOfMatiere} déjà existante"},
                    status=status.HTTP_409_CONFLICT
                )
            
            # Préparation des données pour le serializer
            note_data = {
                'etudiant': inscription.etudiant.id,
                'matiereLevel': matiere.id,
                'seasson': session.id,
                'idInscrireEtudiant': inscription.id,
                'noteDevoir': note_devoir,
                'note_tp': note_tp,
            }
            
            serializer = ResultsOfMatiereSerializer(data=note_data)
            if serializer.is_valid():
                serializer.save()
                return Response(
                    {'success': 'Note enregistrée avec succès', 'data': serializer.data},
                    status=status.HTTP_201_CREATED
                )
            return Response(
                {'error': 'Données invalides', 'details': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST
            )
            
        except Exception as e:
            return Response(
                {'error': 'Erreur serveur', 'details': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )           


               




# @api_view(['POST'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated])
# def ajouteModule(request):
#      if request.method == 'POST':
#           branch=request.user.branch
#           if request.data.get('name') and branch :
#                verifyModuleExist=Language.objects.filter(name=request.data.get('name'))
#                if  not verifyModuleExist.exists():
#                     serializerModule=LanguageSerializer(data=request.data)
#                     if serializerModule.is_valid():
#                             id=serializerModule.save()
#                             data = {
#                                 'language':id.name,
#                                 'branch':branch
#                             }
#                             seializesBranchLanguage=BranchLanguageSerializer(data=data)
#                             if seializesBranchLanguage.is_valid():
#                                 seializesBranchLanguage.save()
#                                 return Response({'data':"Succes"})
#                             else :
#                                 return Response({'data':'language on This branch Deja Exist '})
#                     else :
                
#                             return Response({'data':'Error Lors de Cretion de Language  Ou Deja Exist '})
#                else :
#                     verfiySilExsitDansBranch=LanguageBeanch.objects.filter(language=verifyModuleExist[0].name , branch=branch)
#                     if  verfiySilExsitDansBranch.exists():
#                          return Response({'data':'la Langue est deja exist dans le Branch  '})
#                     else :
#                          data={
#                               'language':verifyModuleExist[0].name,
#                                 'branch':branch
#                          }
#                          seializesBranchLanguage=BranchLanguageSerializer(data=data)
#                          if seializesBranchLanguage.is_valid():
#                                 seializesBranchLanguage.save()
#                                 return Response({'data':"Succes"})
#                          else :
#                                 return Response({'data':'language on This branch Deja Exist '})


#           return Response({'data':'InValid Data '})


@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def ajouteModule(request):
    if request.method == 'POST':
        branch = request.user.branch
        if request.data.get('name') and branch:
            # Check if module exists
            verifyModuleExist = Language.objects.filter(name=request.data.get('name'))
            
            if not verifyModuleExist.exists():
                # Create new language
                serializerModule = LanguageSerializer(data=request.data)
                if serializerModule.is_valid():
                    language = serializerModule.save()
                    data = {
                        'language': language.name,
                        'branch': branch
                    }
                    serializerBranchLanguage = BranchLanguageSerializer(data=data)
                    if serializerBranchLanguage.is_valid():
                        serializerBranchLanguage.save()
                        return Response({'data': "Success"})
                    else:
                        return Response({'data': 'Language already exists in this branch'})
                else:
                    return Response({'data': 'Error creating language or language already exists'})
            else:
                # Check if language exists in this branch
                verifyExistsInBranch = LanguageBeanch.objects.filter(
                    language=verifyModuleExist[0].name,
                    branch=branch
                )
                if verifyExistsInBranch.exists():
                    return Response({'data': 'Language already exists in this branch'})
                else:
                    data = {
                        'language': verifyModuleExist[0].name,
                        'branch': branch
                    }
                    serializerBranchLanguage = BranchLanguageSerializer(data=data)
                    if serializerBranchLanguage.is_valid():
                        serializerBranchLanguage.save()
                        return Response({'data': "Success"})
                    else:
                        return Response({'data': 'Language already exists in this branch'})

        return Response({'data': 'Invalid data'}, status=status.HTTP_400_BAD_REQUEST)


# @api_view(['POST'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated])
# def addMatireForLanguage(request):
#      if request.method == 'POST':
#           if   request.data.get('nameOfMatiere') and  request.data.get('language') and request.user.branch:
#                verifyLanguage=Language.objects.filter(name=request.data.get('language'))
#                if   verifyLanguage.exists():
#                     verifyLanguageOnBranch=LanguageBeanch.objects.filter(language=verifyLanguage[0].name, branch =request.user.branch)
#                     if verifyLanguageOnBranch.exists():
#                          data= {
#                               'nameOfMatiere':request.data.get('nameOfMatiere'),
#                               'language':verifyLanguage[0].name
#                          }
#                          serializer=MatiereSerializer(data=data)
#                          if serializer.is_valid():
#                               serializer.save()
#                               return Response({'data':'Succes'})
#                          else :
#                               return Response({'data':'le Matiere Exist Deja'})
#                     else :
#                          return Response({'data':'Language Nexist Pas dans Cette Branch '})
#                else :
                    
#                          return Response({'data':'Language Nexist Pas'})

#           else :
                    
#                          return Response({'data':'Manque details'})
                    
@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def addMatireForLanguage(request):
    if request.method == 'POST':
        # Validate required fields
        if not all([
            request.data.get('nameOfMatiere'),
            request.data.get('language'),
            request.user.branch
        ]):
            return Response({'data': 'Missing required details'}, status=status.HTTP_400_BAD_REQUEST)

        # Check if language exists
        try:
            language = Language.objects.get(name=request.data.get('language'))
        except Language.DoesNotExist:
            return Response({'data': 'Language does not exist'}, status=status.HTTP_404_NOT_FOUND)

        # Check if language is available in this branch
        if not LanguageBeanch.objects.filter(
            language=language.name,
            branch=request.user.branch
        ).exists():
            return Response(
                {'data': 'Language is not available in this branch'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Prepare subject data
        subject_data = {
            'nameOfMatiere': request.data.get('nameOfMatiere'),
            'language': language.name
        }

        # Create subject
        serializer = MatiereSerializer(data=subject_data)
        if serializer.is_valid():
            serializer.save()
            return Response({'data': 'Subject added successfully'}, status=status.HTTP_201_CREATED)
        
        return Response(
            {'data': 'Subject already exists'},
            status=status.HTTP_400_BAD_REQUEST
        )




@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def affichematierefromLanguageView(request):
     if request.method == 'GET':
          afficheAllLanguageOnBranch=LanguageBeanch.objects.filter(branch=request.user.branch).values('language').all()
          afficheLanguage=Language.objects.filter(name__in=afficheAllLanguageOnBranch)
          print(afficheLanguage)
          afficheMatiere=Matiere.objects.filter(language__in=afficheLanguage).all()
          serialiserMatiereAffiche=MatiereSerializer(afficheMatiere, many=True)
          print(serialiserMatiereAffiche)
          return Response(serialiserMatiereAffiche.data)
         
          




               

# @api_view(['POST'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated , IsScolariteUserRole])
# def affecterClassAuTeacher(request):
#      if request.method == 'POST':
#           if request.data.get('enseigant') and  request.data.get('class') :
#                verifyEnseignat=Teacher.objects.filter(fullname=request.data.get('enseigant')).first()
#                if not verifyEnseignat:
#                      return Response({'data' :'Ensrignant Nest Pas Trouver'} , status=status.HTTP_404_NOT_FOUND) 
              
#                verifyClass=Classes.objects.filter(code_class=request.data.get('class') , departement__branch=request.user.branch).first()
#                if not verifyClass:
#                     return Response({'data' :'Class Nest Pas Trouver'} , status=status.HTTP_404_NOT_FOUND )
#                verifyClassTeacher=GroupClassAssocieAuTeacher.objects.filter(className=verifyClass.id ,teacher=verifyEnseignat.id).first()
#                if    verifyClassTeacher:
#                       return Response({'data' :'Ensrignant a deja cette class'} , status=status.HTTP_404_NOT_FOUND) 
#                data = {
#                               'className':verifyClass.id,
#                               'teacher':verifyEnseignat.id,
#                          }
#                serializerAffectClassteacher=SerializerTecherAssociClass(data=data)
#                if serializerAffectClassteacher.is_valid():
#                         serializerAffectClassteacher.save()
#                         return Response(serializerAffectClassteacher.data)
#                else :
#                     return Response(serializerAffectClassteacher.errors , status=status.HTTP_404_NOT_FOUND)
                    
                         
                 
#           return Response({'data' :'Manque de donnne'} , status=status.HTTP_404_NOT_FOUND)   
     

@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated, IsScolariteUserRole])
def affecterClassAuTeacher(request):
    if request.method == 'POST':
        # Validate required fields
        if not request.data.get('enseigant') or not request.data.get('classes') or not request.data.get('sessionId'):
            return Response(
                {'data': 'Missing required data'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        classes = request.data.get('classes', [])
        sessionId = request.data.get('sessionId')
        
        # Verify teacher exists
        teacher = Teacher.objects.filter(fullname=request.data.get('enseigant')).first()
        if not teacher:
            return Response(
                {'data': 'Teacher not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Verify season exists
        season = Seasson.objects.filter(id=sessionId, branch=request.user.branch).first()
        if not season:
            return Response(
                {'data': 'Season not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Verify classes exist in current branch
        class_objs = Classes.objects.filter(
            code_class__in=classes,
            departement__branch=request.user.branch,
            
        )
        
        # Check if all requested classes were found
        if class_objs.count() != len(classes):
            return Response(
                {'data': 'One or more classes not found in your branch'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Check for existing assignments and create new ones
        assignments_created = 0
        for class_obj in class_objs:
            # Check if assignment already exists
            existing_assignment = GroupClassAssocieAuTeacher.objects.filter(
                className=class_obj,
                teacher=teacher,
                season=season.id
            ).exists()
            
            if not existing_assignment:
                assignment_data = {
                    'className': class_obj.id,
                    'teacher': teacher.id,
                    'season': season.id
                }
                
                serializer = SerializerTecherAssociClass(data=assignment_data)
                if serializer.is_valid():
                    serializer.save()
                    assignments_created += 1
                else:
                    return Response(
                        serializer.errors,
                        status=status.HTTP_400_BAD_REQUEST
                    )

        if assignments_created > 0:
            return Response(
                {'data': f'Successfully assigned {assignments_created} class(es) to teacher'},
                status=status.HTTP_201_CREATED
            )
        else:
            return Response(
                {'data': 'Teacher already assigned to all specified classes'},
                status=status.HTTP_400_BAD_REQUEST
            )


@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def afficheClassPourEnseigantView(request):
    teacher_name = request.user.username
    teacher = Teacher.objects.filter(fullname=teacher_name).first()

    if not teacher:
        return Response({'data': 'Le Enseignant n\'est pas trouvé'}, status=404)
    season = Seasson.objects.filter(status=True).values_list('id', flat=True)
    if not season:
        return Response({'data': 'La session est introuvable'}, status=404)

    group_classes = GroupClassAssocieAuTeacher.objects.filter(teacher=teacher.id , season__in=season).values_list('className', flat=True)
    classes = Classes.objects.filter(id__in=group_classes).select_related('departement__branch')

    result = defaultdict(lambda: {"count": 0})

    for cl in classes:
        branch_name = cl.departement.branch.nameBranch
        result[branch_name]["count"] += 1

    return Response(result)



@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def afficheClassPourEnseigantViewd(request):
    teacher_name = request.user.username
    teacher = Teacher.objects.filter(fullname=teacher_name).first()

    if not teacher:
        return Response({'data': 'Le Enseignant n\'est pas trouvé'}, status=404)

    group_classes = GroupClassAssocieAuTeacher.objects.filter(teacher=teacher.id).values_list('className', flat=True)
    classes = Classes.objects.filter(id__in=group_classes)
    serilaizer=ClassDetalisSerializer(classes , many=True)
    return Response(serilaizer.data)


# @api_view(['GET'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated])
# def afficheClassPourEnseigantBranchView(request , branch):
#      if request.method == 'GET':
#           name_Teacher=request.user.username
#           print(name_Teacher)
#           foundTeacher=Teacher.objects.filter(fullname=name_Teacher)
#           if foundTeacher.exists():
#                groupAssocieAuTeacher=GroupClassAssocieAuTeacher.objects.filter(teacher=foundTeacher[0].id).values('className')
#                if  groupAssocieAuTeacher.exists():
#                     detailsClass=Classes.objects.filter(id__in=groupAssocieAuTeacher , departement__branch=branch)
#                     serializersDtatClass=serializerClasses(detailsClass , many=True)
#                     return Response(serializersDtatClass.data)
#                return Response({'data' :'Le Enseigant nest pas Associe Au class '})  
#           return Response({'data' :'Le Enseigant nest Pas Trouver '})  
               
@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def afficheClassPourEnseigantBranchView(request, branch):
    if request.method == 'GET':
        teacher_name = request.user.username
        found_teacher = Teacher.objects.filter(fullname=teacher_name).first()
        
        if not found_teacher:
            return Response(
                {'data': 'Teacher not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        

        season = Seasson.objects.filter(status=True, branch=branch).first()
        if not season:
            return Response(
                {'data': 'Season not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        teacher_classes = GroupClassAssocieAuTeacher.objects.filter(
            teacher=found_teacher.id , season=season.id
        ).values_list('className', flat=True)

        if not teacher_classes.exists():
            return Response(
                {'data': 'Teacher is not assigned to any classes'},
                status=status.HTTP_404_NOT_FOUND
            )

        class_details = Classes.objects.filter(
            id__in=teacher_classes,
            departement__branch=branch
        )
        
        serializer = serializerClasses(class_details, many=True)
        return Response(serializer.data)



from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.authentication import JWTAuthentication

from .models import (
    Classes, Seasson, LanguageLevelSeassonEtudiant, MatiereLevel,
    ResultsOfMatiere, TeacherMatiereClassLevelMoyenneValidate, ExamResult
)





def clean_internal_notes(student):
    for key in ['note_spell', 'note_gram', 'note_speaking', 'orale', 'mind',
                'testWrite', 'Vocabulary', 'TestVocabulary', 'TestRead']:
        student.pop(key, None)









                         
                    
                    



@api_view(['GET'])
def studentsFromClassNoteView(request , codeclass):
     if request.method == 'GET':
            if not  codeclass:
                return Response({'data':'Manque de Details'})
               
            verifyClass=Classes.objects.filter(id=codeclass).first()
            if not verifyClass:
                    return Response({'data':'class nest oas trouver '})
                #  
            session = Seasson.objects.filter(
                branch=verifyClass.departement.branch.nameBranch , status=True
            ).first()
            if not session:
                 return Response({'data':'Session Not Ouvert'} , status=status.HTTP_404_NOT_FOUND)
            
              
            afficheAllStudent=LanguageLevelSeassonEtudiant.objects.filter(classOflearning=verifyClass.id ,seasson=session.id)
            
            serizlizerStudentFromClass=LanguageLevelSeassonEtudiantDataSerializer(afficheAllStudent, many=True)
            return Response(serizlizerStudentFromClass.data)



@api_view(['GET'])
def allStudenstHaveOrHavntNot(request, codeclass, matiere):
    if request.method == 'GET':
        # Validation des paramètres
        if not codeclass:
            return Response({'data': 'Manque de Details'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Vérification de la classe
        verifyClass = Classes.objects.filter(id=codeclass).first()
        if not verifyClass:
            return Response({'data': 'Class non trouvée'}, status=status.HTTP_404_NOT_FOUND)
        
        # Vérification de la session
        session = Seasson.objects.filter(
            branch=verifyClass.departement.branch.nameBranch, 
            status=True
        ).first()
        if not session:
            return Response({'data': 'Session Non Ouverte'}, status=status.HTTP_404_NOT_FOUND)
        
        # Vérification de la matière
        matiereExist = Matiere.objects.filter(nameOfMatiere=matiere).first()
        if not matiereExist:
            return Response({'data': 'Matiere Non Trouvée'}, status=status.HTTP_404_NOT_FOUND)
        
        # Vérification du niveau de matière
        matiereLevel = MatiereLevel.objects.filter(
            matiere=matiereExist.nameOfMatiere, 
            level=verifyClass.level.name
        ).first()
        if not matiereLevel:
            return Response({'data': 'Matiere Non Trouvée pour ce niveau'}, status=status.HTTP_404_NOT_FOUND)
        
        # Récupération de tous les étudiants de la classe
        all_students = LanguageLevelSeassonEtudiant.objects.filter(
            classOflearning=verifyClass.id, 
            seasson=session.id
        )
        
        # Récupération des IDs des étudiants
        student_ids = list(all_students.values_list('idcodeInscrire', flat=True))
        
        # Étudiants AVEC des notes pour cette matière
        students_with_notes = ResultsOfMatiere.objects.filter(
            seasson=session.id,
            matiereLevel=matiereLevel.id,
            idInscrireEtudiant__in=student_ids
        )
        
        # Récupération des IDs des étudiants qui ont des notes
        students_with_notes_ids = list(students_with_notes.values_list('idInscrireEtudiant', flat=True))
        
        # Étudiants SANS notes pour cette matière
        # On utilise les IDs originaux et on exclut ceux qui ont des notes
        # students_without_notes= ResultsOfMatiere.objects.filter(
        #     seasson=session.id,
        #     matiereLevel=matiereLevel.id,
        #     idInscrireEtudiant__in=
        # )

        students_without_notes = all_students.filter(
            idcodeInscrire__in=student_ids
        ).exclude(
            idcodeInscrire__in=students_with_notes_ids
        )
        
        # DEBUG: Vérification des IDs
        print(f"Total étudiants: {len(student_ids)}")
        print(f"IDs étudiants: {student_ids}")
        print(f"IDs avec notes: {students_with_notes_ids}")
        print(f"IDs sans notes: {list(students_without_notes.values_list('id', flat=True))}")
        
        # Sérialisation des résultats
        serializer_with_notes = ResultsOfMatiereDataSerializer(students_with_notes, many=True)
        serializer_without_notes = LanguageLevelSeassonEtudiantDataSerializer(students_without_notes, many=True)
        
        # Réponse structurée
        response_data = {
            'students_with_notes': serializer_with_notes.data,
            'students_without_notes': serializer_without_notes.data,
        }

        return Response(response_data, status=status.HTTP_200_OK)
          
from django.db import transaction

# @api_view(['POST'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated])
# def addNoteForMoreStudents(request):
#     if request.method == 'POST':
#         details = request.data
#         if not details:
#             return Response({'data': 'Manque Details'})
#         classe = Classes.objects.filter(id=i['codeclass']).first()
#         if not classe:
#             return Response({'data': 'Classe introuvable'}, status=status.HTTP_404_NOT_FOUND)
#         session = Seasson.objects.filter(status=True , branch=classe.departement.branch).first()
#         print(session.id)
#         if not session:
#             return Response({'data': 'Aucune session active'}, status=status.HTTP_404_NOT_FOUND)

#         info = []

#         try:
#             with transaction.atomic():
#                 for i in details:
#                     verifyStudent = Etudiant.objects.filter(firstName=i['firstName']).first()
#                     if not verifyStudent:
#                         raise ValueError(f"Étudiant introuvable: {i['firstName']}")

#                     branch = Classes.objects.filter(id=i['codeclass']).first()
#                     if not branch:
#                         raise ValueError(f"Classe introuvable: {i['codeclass']}")

#                     codeInscrire = InscrireEtudiantLanguage.objects.filter(
#                         etudiant=verifyStudent.id,
#                         language=i['language'],
#                         code=i['code'],
#                         branch=branch.departement.branch
#                     ).first()
#                     if not codeInscrire:
#                         raise ValueError(f"Inscription introuvable pour: {verifyStudent.firstName} ({i['code']})")

#                     matiere = Matiere.objects.filter(nameOfMatiere=i['matiere']).first()
#                     if not matiere:
#                         raise ValueError(f"Matière introuvable: {i['matiere']}")

#                     levelMatiere = MatiereLevel.objects.filter(
#                         matiere=matiere.nameOfMatiere,
#                         level=branch.level.name
#                     ).first()
#                     if not levelMatiere:
#                         raise ValueError(f"Aucune matière associée au niveau: {matiere.nameOfMatiere} - {branch.level.name}")

#                     matiereTps = TpMatiereLevl.objects.filter(
#                         matiere=matiere.nameOfMatiere,
#                         level=branch.level.name
#                     ).first()

#                     if matiereTps:
#                         if not i.get('noteTps'):
#                             raise ValueError(f"La matière '{matiere.nameOfMatiere}' nécessite une note de TP pour l'étudiant {verifyStudent.firstName} ({i['code']})")

#                     note_tp_value = i.get('noteTps') if matiereTps else None

#                     noteDejaAjouter = ResultsOfMatiere.objects.filter(
#                         etudiant=verifyStudent.id,
#                         matiereLevel=levelMatiere.id,
#                         idInscrireEtudiant=codeInscrire.id,
#                         seasson=session.id
#                     )

#                     if not noteDejaAjouter.exists():
#                         ResultsOfMatiere.objects.create(
#                             etudiant=verifyStudent,
#                             matiereLevel=levelMatiere,
#                             seasson=session,
#                             idInscrireEtudiant=codeInscrire,
#                             noteDevoir=i['noteDevoir'],
#                             note_tp=note_tp_value
#                         )
#                     else:
#                         info.append(f"L'étudiant {verifyStudent.firstName} (code: {codeInscrire.code}) a déjà une note enregistrée.")

#         except ValueError as e:
#             return Response({'data': str(e)})

#         if info:
#             return Response({'data': info})
#         return Response({'data': 'Succes'})


@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def addNoteForMoreStudents(request):
    if request.method == 'POST':
        details = request.data
        if not details:
            return Response({'data': 'Manque de détails'}, status=status.HTTP_400_BAD_REQUEST)

        info = []

        try:
            with transaction.atomic():
                for i in details:
                    # Vérifier que toutes les clés nécessaires sont présentes
                    required_keys = ['firstName', 'codeclass', 'language', 'code', 'matiere', 'noteDevoir']
                    if any(k not in i for k in required_keys):
                        raise ValueError(f"Détails manquants pour un étudiant : {i}")

                    # Vérification de la classe
                    branch = Classes.objects.filter(id=i['codeclass']).first()
                    if not branch:
                        raise ValueError(f"Classe introuvable: {i['codeclass']}")

                    # Session active
                    session = Seasson.objects.filter(status=True, branch=branch.departement.branch).first()
                    if not session:
                        raise ValueError(f"Aucune session active pour la classe {i['codeclass']}")

                    # Étudiant
                    verifyStudent = Etudiant.objects.filter(id=i['firstName']).first()
                    if not verifyStudent:
                        raise ValueError(f"Étudiant introuvable: {i['firstName']}")

                    # Vérifier l'inscription
                    codeInscrire = InscrireEtudiantLanguage.objects.filter(
                        etudiant=verifyStudent.id,
                        language=i['language'],
                        code=i['code'],
                        branch=branch.departement.branch
                    ).first()
                    if not codeInscrire:
                        raise ValueError(f"Inscription introuvable pour {verifyStudent.firstName} ({i['code']})")

                    # Matière
                    matiere = Matiere.objects.filter(nameOfMatiere=i['matiere']).first()
                    if not matiere:
                        raise ValueError(f"Matière introuvable: {i['matiere']}")

                    # Niveau de matière
                    levelMatiere = MatiereLevel.objects.filter(
                        matiere=matiere.nameOfMatiere,
                        level=branch.level.name
                    ).first()
                    if not levelMatiere:
                        raise ValueError(f"Aucune matière associée au niveau {matiere.nameOfMatiere} - {branch.level.name}")

                    # Vérification TP
                    matiereTps = TpMatiereLevl.objects.filter(
                        matiere=matiere.nameOfMatiere,
                        level=branch.level.name
                    ).first()

                    note_tp_value = None
                    if matiereTps and i.get('noteTps') is not None:
                        try:
                            note_tp = float(i.get('noteTps'))
                            coef_tp = int(i.get('coefTp')) 
                            if coef_tp == 0:
                                raise ValueError("Le coefficient TP ne peut pas être 0")
                            note_tp_value = (note_tp * 100) / coef_tp
                        except (ValueError, TypeError):
                            note_tp_value = None

                    if matiereTps and note_tp_value is None:
                        raise ValueError(f"La matière '{matiere.nameOfMatiere}' nécessite une note de TP pour {verifyStudent.firstName}")

                    # Vérification doublon
                    noteDejaAjouter = ResultsOfMatiere.objects.filter(
                        etudiant=codeInscrire.etudiant.id,
                        matiereLevel=levelMatiere.id,
                        idInscrireEtudiant=codeInscrire.id,
                        seasson=session.id
                    )

                    if not noteDejaAjouter.exists():
                        ResultsOfMatiere.objects.create(
                            etudiant=codeInscrire.etudiant,
                            matiereLevel=levelMatiere,
                            seasson=session,
                            idInscrireEtudiant=codeInscrire,
                            noteDevoir=i['noteDevoir'],
                            note_tp=note_tp_value
                        )
                    else:
                        info.append(f"⚠️ L'étudiant {codeInscrire.etudiant.firstName} (code: {codeInscrire.code}) a déjà une note enregistrée.")

        except ValueError as e:
            return Response({'data': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return Response({'data': info if info else 'Succès'})



                   


@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def trouverResultsMatiereView(request , codeMatier ,language , etudiantName , code, className) :
     if request.method == 'GET':
          if   codeMatier and   language:
                foundmaterier=Matiere.objects.filter(nameOfMatiere=codeMatier , language=language).first()
                print(foundmaterier)
                if not foundmaterier:
                    return Response({'data':'Error Not Found Matiere'})
                branch=Classes.objects.filter(id=className).first()
                levelMatiere=MatiereLevel.objects.filter(matiere=foundmaterier.nameOfMatiere , level=branch.level.name).first()
                # sesson=Seasson.objects.filter(status=True , branch=branch.departement.branch).first()
                session = Seasson.objects.filter(
                    branch=branch.departement.branch , status=True
                ).first()

               

                # trouveEtudiant=Etudiant.objects.filter(firstName=etudiantName).first()
                idInscrire=InscrireEtudiantLanguage.objects.filter(etudiant__id=etudiantName , code=code , language=language , branch=branch.departement.branch.nameBranch).first()
                foundNote= ResultsOfMatiere.objects.filter(idInscrireEtudiant=idInscrire.id , matiereLevel=levelMatiere.id ,seasson=session.id).all() 
                print(foundNote)
                serializerResutlsMatier=ResultsNoteIdSerializer(foundNote , many=True)
                return Response(serializerResutlsMatier.data)



from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import ResultsOfMatiere
from .serializers import SerializerUpdateNote

@api_view(['PUT'])
def updateNoteEtdView(request, pk):
    try:
        result = ResultsOfMatiere.objects.get(pk=pk)
    except ResultsOfMatiere.DoesNotExist:
        return Response({'data': 'Erreur : Résultat introuvable.'}, status=status.HTTP_404_NOT_FOUND)
    print(f"{result.matiereLevel.matiere.nameOfMatiere} {result.matiereLevel.id}  {result.idInscrireEtudiant.id}  {result.noteDevoir}")

    try:
        note_tp_value = result.note_tp  # valeur par défaut (ancienne)

        note_tp_raw = request.data.get('noteTps')
        coef_tp_raw = request.data.get('coefTp')
        print(f"note_tp_raw: {note_tp_raw}, coef_tp_raw: {coef_tp_raw}")

        if note_tp_raw is not None and coef_tp_raw is not None:
            note_tp = float(note_tp_raw)
            coef_tp = float(coef_tp_raw)

            if coef_tp == 0:
                raise ValueError("Le coefficient TP ne peut pas être 0")

            note_tp_value = (note_tp * 100) / coef_tp
            print(f"Calculated note_tp_value: {note_tp_value}")

    except (ValueError, TypeError):
        note_tp_value = result.note_tp  # on garde l’ancienne valeur si erreur
    
    data = {
        'etudiant': result.etudiant.id,
        'matiereLevel': result.matiereLevel.id,
        'seasson': result.seasson.id,
        'idInscrireEtudiant': result.idInscrireEtudiant.id,
        'noteDevoir': request.data.get('noteDevoir'),
        'note_tp': note_tp_value
    }

    serializer = SerializerUpdateNote(instance=result, data=data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response({'data': 'Succès'}, status=status.HTTP_200_OK)
    else:
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

                              
                              
                              

                         
# @api_view(['POST'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated , IsScolariteUserRole])
# def addTeacher(request) :
#      if request.method == 'POST' :
#         #   tu doit gennere comme dans le etudiant 
#             if not request.data.get('fullname') or not request.data.get('email') or not request.data.get('phone'):
#                 return Response({'data': 'Manque de details'}, status=status.HTTP_400_BAD_REQUEST)

#             data = request.data.copy()  # On fait une copie mutable

#             if 'photo' in request.FILES:
#                 photo_file = request.FILES['photo']
#                 photo_url = upload_to_bunnycdn(photo_file, folder='photos')
#                 if photo_url:
#                     data['photo'] = photo_url

#             if 'cv' in request.FILES:
#                 cv_file = request.FILES['cv']
#                 cv_url = upload_to_bunnycdn(cv_file, folder='cvs')
#                 if cv_url:
#                     data['cv'] = cv_url

#             serializersTeacher=TeacherAddSerializer(data=data)
#             if serializersTeacher.is_valid():
#                id=serializersTeacher.save()
#                datat={
#                     'branchName':request.user.branch,
#                     'teacherId':id.id
#                }
#                addInOntherBranch=TeacherBranchSerializer(data=datat)
#                if addInOntherBranch.is_valid():
#                     addInOntherBranch.save()
#                     return Response(addInOntherBranch.data)
#                else :
#                     id.delete()
#                     return Response(addInOntherBranch.errors , status=status.HTTP_404_NOT_FOUND)
#             else:
#                return Response(serializersTeacher.errors , status=status.HTTP_404_NOT_FOUND)


# import logging
# def upload_to_cloudinaryy(file, folder='uploads'):
#     try:
#         # Vérification préalable du fichier
#         if not file.name.lower().endswith('.pdf'):
#             raise ValueError("Seuls les fichiers PDF sont acceptés")
            
#         if file.size > 10*1024*1024:  # 10MB max
#             raise ValueError("Fichier trop volumineux")

#         # Vérification du contenu PDF (en-tête magique)
#         header = file.read(4)
#         if header != b'%PDF':
#             raise ValueError("Le fichier n'est pas un PDF valide")
#         file.seek(0)  # Remettre le curseur au début

#         # Upload vers Cloudinary
#         result = cloudinary.uploader.upload(
#             file,
#             folder=folder,
#             resource_type="raw",  # Spécifique pour les PDF
#             quality="auto",
#             secure=True
#         )
#         return result.get('secure_url')

#     except Exception as e:
#         logger.error(f"Échec upload PDF {file.name}: {str(e)}")
#         return None
# from django.http import QueryDict
# logger = logging.getLogger(__name__)
# def normalize_querydict(data):
#     """Convertit un QueryDict en dict normal avec les premières valeurs"""
#     if isinstance(data, QueryDict):
#         return {k: v[0] if isinstance(v, list) and len(v) == 1 else v for k, v in data.lists()}
#     return data
# @api_view(['POST'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated, IsScolariteUserRole])
# def addTeacher(request):
#     REQUIRED_FIELDS = ['fullname', 'email', 'phone']
    
#     try:
#         # Validation des champs obligatoires
#         missing_fields = [field for field in REQUIRED_FIELDS if not request.data.get(field)]
#         if missing_fields:
#             return Response(
#                 {'error': f'Champs obligatoires manquants: {", ".join(missing_fields)}'}, 
#                 status=status.HTTP_400_BAD_REQUEST
#             )

#         # ✅ Important : conversion en dict pour éviter concaténation d'anciennes valeurs

#         data =  normalize_querydict(request.data.copy())
#         data['active'] = True
#         logger.info(f"Tentative de création d'enseignant avec données: {data}")

#         # Gestion des fichiers
#         file_mapping = {
#             'photo': {'folder': 'photos', 'field': 'photo'},
#             'cv': {'folder': 'cvs', 'field': 'cv'}
#         }

#         for file_key, config in file_mapping.items():
#             if file_key in request.FILES:
#                 file = request.FILES[file_key]
#                 ext = file.name.split('.')[-1].lower()
#                 resource_type = 'raw' if ext in ['pdf', 'doc', 'docx'] else 'image'

#                 file_url = upload_to_cloudinary(
#                     file,
#                     folder=config['folder'],
#                     resource_type=resource_type,
#                     allowed_extensions=['jpg', 'jpeg', 'png'] if file_key == 'photo' else ['pdf', 'doc', 'docx']
#                 )

#                 if file_url:
#                     data[config['field']] = file_url
#                     logger.info(f"{file_key.upper()} téléchargé avec succès")
#                 else:
#                     logger.warning(f"Échec du téléchargement du {file_key}")
#         print(data)
#         # Validation et sauvegarde
#         teacher_instance =Teacher.objects.create(
#             fullname=data.get('fullname'),
#             email=data.get('email'),
#             phone=data.get('phone'),
#             photo=data.get('photo'),
#             cv=data.get('cv'),
#             active=True

#         )
#         # if not serializer.is_valid():
#             # logger.error(f"Erreurs de validation: {serializer.errors}")
#             # return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

         
#         logger.info(f"Enseignant créé avec ID: {teacher_instance.id}")

#         # Association à la branche
#         branch_data = {
#             'branchName': request.user.branch,
#             'teacherId': teacher_instance.id
#         }

#         branch_serializer = TeacherBranchSerializer(data=branch_data)
#         if not branch_serializer.is_valid():
#             teacher_instance.delete()
#             logger.error(f"Erreur association branche: {branch_serializer.errors}")
#             return Response(
#                 {'error': 'Échec association à la branche', 'details': branch_serializer.errors},
#                 status=status.HTTP_400_BAD_REQUEST
#             )

#         branch_serializer.save()
#         return Response(
#             {'success': 'Enseignant créé avec succès'},
#             status=status.HTTP_201_CREATED
#         )

#     except Exception as e:
#         logger.exception("Erreur inattendue dans addTeacher")
#         return Response(
#             {'error': 'Erreur interne du serveur', 'details': str(e)},
#             status=status.HTTP_500_INTERNAL_SERVER_ERROR
#         )





from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.authentication import JWTAuthentication
from .permissions import IsScolariteUserRole
from .serializers import TeacherAddSerializer, TeacherBranchSerializer
from .models import TeacherBranch
from .utils import upload_to_bunnycdn  # chemin correct selon votre projet

# @api_view(['POST'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated, IsScolariteUserRole])
# def addTeacher(request):
#     if not request.data.get('fullname') or not request.data.get('email') or not request.data.get('phone'):
#         return Response({'data': 'Manque de détails'}, status=status.HTTP_400_BAD_REQUEST)

#     data = request.data.copy()

#     # Upload photo
#     if 'photo' in request.FILES:
#         try:
#             photo_url = upload_to_bunnycdn(request.FILES['photo'], folder='photos')
#             data['photo'] = photo_url
#         except Exception as e:
#             return Response({'error': f"Erreur d'upload photo: {str(e)}"}, status=500)

#     # Upload CV
#     if 'cv' in request.FILES:
#         try:
#             cv_url = upload_to_bunnycdn(request.FILES['cv'], folder='cvs')
#             data['cv'] = cv_url
#         except Exception as e:
#             return Response({'error': f"Erreur d'upload CV: {str(e)}"}, status=500)

#     # Création du professeur
#     print(f"data avant inserer  {data}")
#     serializer = TeacherAddSerializer(data=data)
#     if serializer.is_valid():
#         teacher = serializer.save()

#         # Association avec la branche de l'utilisateur connecté
#         branch_data = {
#             'branchName': request.user.branch,
#             'teacherId': teacher.id
#         }
#         branch_serializer = TeacherBranchSerializer(data=branch_data)
#         if branch_serializer.is_valid():
#             branch_serializer.save()
#             return Response(branch_serializer.data, status=201)
#         else:
#             teacher.delete()
#             return Response(branch_serializer.errors, status=status.HTTP_400_BAD_REQUEST)
#     else:
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


from urllib.parse import quote
from django.core.validators import validate_email
from django.core.exceptions import ValidationError

@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated, IsScolariteUserRole])
def addTeacher(request):
    try:
        # 1. Validation manuelle des champs obligatoires
        required_fields = ['fullname', 'email', 'phone']
        if any(field not in request.data for field in required_fields):
            return Response({'error': 'Champs manquants'}, status=400)

        # 2. Validation de l'email
        try:
            validate_email(request.data['email'])
        except ValidationError:
            return Response({'error': 'Email invalide'}, status=400)

        # 3. Préparation des données
        data = {
            'fullname': request.data['fullname'],
            'email': request.data['email'],
            'phone': request.data['phone'],
            'photo': None,
            'cv': None,
            'active':True
        }

        # 4. Upload de la photo
        if 'photo' in request.FILES:
            try:
                photo_url = upload_to_bunnycdn(request.FILES['photo'], 'photos')
                if not photo_url.startswith(('http://', 'https://')):
                    photo_url = f'https://{photo_url}'
                data['photo'] = photo_url
            except Exception as e:
                return Response({'error': f"Erreur photo: {str(e)}"}, status=500)

        # 5. Upload du CV (avec gestion des caractères spéciaux)
        if 'cv' in request.FILES:
            try:
                # Sauvegarde temporaire pour récupérer le nom original
                cv_file = request.FILES['cv']
                cv_url = upload_to_bunnycdn(cv_file, 'cvs')
                
                if not cv_url.startswith(('http://', 'https://')):
                    cv_url = f'https://{cv_url}'
                
                # Encodage URL pour les caractères spéciaux
                filename = quote(cv_file.name)
                data['cv'] = cv_url.replace(cv_file.name, filename)
            except Exception as e:
                return Response({'error': f"Erreur CV: {str(e)}"}, status=500)

        # 6. Journalisation pour débogage
        print("Données avant création:", data)

        # 7. Création directe avec validation manuelle
        try:
            teacher = Teacher.objects.create(**data)
            
            # 8. Association avec la branche
            branch_data = {
                'branchName': request.user.branch,
                'teacherId': teacher.id
            }
            branch_serializer = TeacherBranchSerializer(data=branch_data)
            
            if branch_serializer.is_valid():
                branch_serializer.save()
                return Response({
                    'id': teacher.id,
                    'fullname': teacher.fullname,
                    'photo': teacher.photo,
                    'cv': teacher.cv
                }, status=201)
            else:
                teacher.delete()
                return Response(branch_serializer.errors, status=400)
                
        except Exception as e:
            return Response({'error': f"Erreur création: {str(e)}"}, status=400)

    except Exception as e:
        return Response({'error': f"Erreur serveur: {str(e)}"}, status=500)
    

@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated, IsScolariteUserRole])
def AjouteTeacher(request):
    if request.method == 'POST':
        foundNmae = Teacher.objects.filter(email=request.data.get('email')).first()
        if not foundNmae:
            return Response({'data': 'Teacher does not exist...'}, status=status.HTTP_404_NOT_FOUND)
        
        if foundNmae:
            dataT = {
                'email': request.data.get('email'),
                'username': foundNmae.fullname,
                'password': request.data.get('password'),
                'branch': request.user.branch,
                'is_superuser': False,
            }

            foundCompt = CustomUser.objects.filter(email=request.data.get('email')).first()
            print(foundCompt)
            if not foundCompt:
                c = CustomUser.objects.create_user(
                    email=request.data.get('email'),
                    username=foundNmae.fullname,
                    password=request.data.get('password'),
                    is_superuser=False,
                    role="enseignant"
                )
                return Response({'data': 'Teacher account has been created successfully.'})
            else:
                return Response({'data': 'Account already exists'}, status=status.HTTP_404_NOT_FOUND)








@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated, IsScolariteUserRole])
def getTeacher(request):
    if request.method == 'GET':
        # Récupération des paramètres de requête
        search = request.GET.get('search', '')
        branch_filter = request.GET.get('branch', '')
        status_filter = request.GET.get('status', '')
        
        # Filtre de base par branche de l'utilisateur
        user_branch = request.user.branch
        getTeacherFromBranch = TeacherBranch.objects.filter(branchName=user_branch).values_list('teacherId', flat=True)
        
        # Construction de la requête de base
        teachers = Teacher.objects.filter(id__in=getTeacherFromBranch)
        
        # Application des filtres supplémentaires
        if search:
            teachers = teachers.filter(
                Q(fullname__icontains=search) | 
                Q(email__icontains=search) |
                Q(phone__icontains=search)
            )
        
        if branch_filter:
            teachers = teachers.filter(teacherbranch__branchName=branch_filter)
        
        if status_filter:
            teachers = teachers.filter(status=status_filter)
        
        # Pagination
        paginator = CustomPagination()
        paginated_teachers = paginator.paginate_queryset(teachers, request)
        
        # Sérialisation
        
        teacherSerializer = TeacherAddSerializer(paginated_teachers, many=True)
        print(teacherSerializer.data)
        
        return paginator.get_paginated_response(teacherSerializer.data)

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated, IsScolariteUserRole])
def getTeacherWithOutPagination(request):
    if request.method == 'GET':
        # Récupération des paramètres de requête
        search = request.GET.get('search', '')
        branch_filter = request.GET.get('branch', '')
        status_filter = request.GET.get('status', '')
        
        # Filtre de base par branche de l'utilisateur
        user_branch = request.user.branch
        getTeacherFromBranch = TeacherBranch.objects.filter(branchName=user_branch).values_list('teacherId', flat=True)
        
        # Construction de la requête de base
        teachers = Teacher.objects.filter(id__in=getTeacherFromBranch)
        
        # Application des filtres supplémentaires
        if search:
            teachers = teachers.filter(
                Q(fullname__icontains=search) | 
                Q(email__icontains=search) |
                Q(phone__icontains=search)
            )
        
        if branch_filter:
            teachers = teachers.filter(teacherbranch__branchName=branch_filter)
        
        if status_filter:
            teachers = teachers.filter(status=status_filter)
        
        # Pagination
        # paginator = CustomPagination()
        # paginated_teachers = paginator.paginate_queryset(teachers, request)
        
        # Sérialisation

        teacherSerializer = TeacherAddSerializer(teachers, many=True)
        print(teacherSerializer.data)
        return Response(teacherSerializer.data)

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def getTeachers(request):
     if request.method == 'GET':
          branch=request.user.branch
          getTeacherFromBranch=TeacherBranch.objects.filter(branchName=branch).values_list('teacherId' , flat=True)
          teachers=Teacher.objects.filter(id__in=getTeacherFromBranch)
          teacherSerializer=TeacherAddSerializer(teachers , many=True)
          return Response(teacherSerializer.data)


@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def assign_subjects_to_teacher(request):
    matieres = request.data.get('subject_ids', [])
    teacher_data = request.data.get('teacher_id', {})
    level = request.data.get('level')
    classes = request.data.get('class_ids' , [])
    

    if not matieres or not teacher_data or not classes:
        return Response({'data': 'Subjects, teacher, or level missing.'}, status=status.HTTP_400_BAD_REQUEST)

    getTeacher = Teacher.objects.filter(id=teacher_data.get('id')).first()
    if not getTeacher:
        return Response({'data': 'Teacher not found.'}, status=status.HTTP_404_NOT_FOUND)

    branch = Branch.objects.filter(nameBranch=request.user.branch).first()
    if not branch:
        return Response({'data': 'Branch not found.'}, status=status.HTTP_404_NOT_FOUND)

    teacherBranch = TeacherBranch.objects.filter(teacherId=getTeacher.id, branchName=branch.nameBranch).first()
    if not teacherBranch:
        return Response({'data': 'Teacher not assigned to this branch.'}, status=status.HTTP_404_NOT_FOUND)

    matieres_exist = Matiere.objects.filter(nameOfMatiere__in=matieres)
    if not matieres_exist.exists():
        return Response(
    {'data': 'No valid subject found.'},  # "data" changed to "error" for error responses
    status=status.HTTP_404_NOT_FOUND
)

    levelEx = Level.objects.filter(name=level).first()
    if not levelEx:
        return Response(
            {'data': 'Level not found.'},
            status=status.HTTP_404_NOT_FOUND
        )

    classsess = Classes.objects.filter(
    id__in=classes,
    departement__branch__nameBranch=branch.nameBranch,
    level=levelEx.name
    )
    if not classsess.exists():
        return Response(
            {'data': 'No matching classes found.'},  # Changed to 'error' and more precise message
            status=status.HTTP_404_NOT_FOUND
        )

    teacher_associated_classes = GroupClassAssocieAuTeacher.objects.filter(teacher=getTeacher.id)
    if not classsess.filter(id__in=teacher_associated_classes.values_list('className', flat=True)).exists():
        return Response(
            {'data': 'No classes assigned to this teacher.'},  # Corrected English
            status=status.HTTP_403_FORBIDDEN  # Changed to 403 as this is an authorization issue
        )


    level_matieres = MatiereLevel.objects.filter(  # "matieres" -> "subjects"
        matiere__in=matieres_exist,
        level=levelEx.name
    )
    if not level_matieres.exists():
        return Response(
            {'data': 'No subjects found for this level.'},  # More natural English
            status=status.HTTP_404_NOT_FOUND
        )

    teacher_subject_check = TeacherMatiere.objects.filter(
        matiere__in=matieres_exist,
        classe__in=classsess,
        branchteacher=teacherBranch.id
    )

    if teacher_subject_check.exists():
        return Response(
            {'data': 'Teacher already has one or all of the subjects you are trying to assign.'},
            status=status.HTTP_400_BAD_REQUEST  # Changed from 404 to 400 (more appropriate)
        )

    created_instances = []

    try:
        with transaction.atomic():
            for matiere_level in level_matieres:
                for classs in   classsess:
                
                    obj, created = TeacherMatiere.objects.get_or_create(
                    matiere=matiere_level.matiere,
                    classe=classs,
                    branchteacher=teacherBranch
                   )
                    if created:
                      created_instances.append(obj)

        return Response(
                                {'data': f'Successfully assigned {len(created_instances)} subject(s).'},
                                status=status.HTTP_200_OK
                            )

    except Exception as e:
        # En cas d'erreur, supprimer les matières déjà créées dans la transaction
        for obj in created_instances:
            obj.delete()
        return Response(
                {'error': f'Assignment error: {str(e)}'},  # Changed from 'data' to 'error'
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )





@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def teacher_subjects(request):
    # Récupération des paramètres
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 10)
    search_query = request.query_params.get('search', '')

    # Filtrage de base par branche
    teacherBranch = TeacherBranch.objects.filter(branchName=request.user.branch).values_list('id', flat=True)
    queryset = TeacherMatiere.objects.filter(branchteacher__in=teacherBranch)

    # Application du filtre de recherche si présent
    if search_query:
        queryset = queryset.filter(
            Q(branchteacher__teacherId__fullname__icontains=search_query) |
            Q(classe__code_class__icontains=search_query) |
            Q(matiere__nameOfMatiere__icontains=search_query)
        ).distinct()

    # Pagination
    paginator = Paginator(queryset, page_size)
    try:
        page_obj = paginator.page(page_number)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)

    # Sérialisation
    serializer = TeacherMatiereCustSerializer(page_obj, many=True)
    
    return Response({
        'count': paginator.count,
        'total_pages': paginator.num_pages,
        'current_page': page_obj.number,
        'results': serializer.data
    })

@api_view(['DELETE'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def teacher_subjectsDelte(request, pk):
    teacherMatiere=TeacherMatiere.objects.filter(id=pk).first()
    teacherMatiere.delete()
    return Response({'data':"Deleted Succes"})




# @api_view(['POST'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated , IsScolariteUserRole])
# def makeTeacherinOntherBranch(request):
#      if request.method == 'POST':
#           branch=request.user.branch
#           if not branch:
#                return Response({'data':'branch nest pas trouver  ....'} , status=status.HTTP_404_NOT_FOUND)
               
#           codeTeacher=request.data.get('teacher')
#           findTeacher=Teacher.objects.filter(fullname=codeTeacher).first()
#           if not findTeacher:
#                return Response({'data':'Enseignant nest pas trouver ....'} , status=status.HTTP_404_NOT_FOUND)
          
#           data={
#                     'branchName':branch,
#                     'teacherId':findTeacher.id
#                }
#           addInOntherBranch=TeacherBranchSerializer(data=data)
#           if addInOntherBranch.is_valid():
#                     addInOntherBranch.save()
#                     return Response(addInOntherBranch.data)
#           return Response(addInOntherBranch.errors , status=status.HTTP_404_NOT_FOUND)
          

@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated, IsScolariteUserRole])
def makeTeacherinOntherBranch(request):
    if request.method == 'POST':
        # Get current user's branch
        branch = request.user.branch
        if not branch:
            return Response(
                {'error': 'Branch not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Get teacher data from request
        teacher_name = request.data.get('teacher')
        if not teacher_name:
            return Response(
                {'error': 'Teacher name is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Find the teacher
        teacher = Teacher.objects.filter(fullname=teacher_name).first()
        if not teacher:
            return Response(
                {'error': 'Teacher not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        teacherBranch=TeacherBranch.objects.filter(branchName=branch ,teacherId=teacher.id).first()
        if teacherBranch:
              return Response(
                {'error': 'Teacher Already exsit  '},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Prepare data for serialization
        assignment_data = {
            'branchName': branch,
            'teacherId': teacher.id
        }
        
        # Validate and save the assignment
        serializer = TeacherBranchSerializer(data=assignment_data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {'success': 'Teacher successfully assigned to branch', 'data': serializer.data},
                status=status.HTTP_201_CREATED
            )
            
        return Response(
            {'error': 'Assignment failed', 'details': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )




@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def histroyAbscentEtudiant(request , code , language , sessionId):
     if request.method ==  'GET':
        if code and language :
               
          findlanguage=Language.objects.filter(name=language).first()
          if not findlanguage:
               return Response({'data':'language nest pas trouver ....'} , status=status.HTTP_404_NOT_FOUND)
          branch=request.user.branch
          branch_exsit=Branch.objects.filter(nameBranch=branch).first()
          if not branch_exsit:
               return Response({'data':'branch  nest pas trouver ....'} , status=status.HTTP_404_NOT_FOUND)
          
          codeInscrire=InscrireEtudiantLanguage.objects.filter(code=code , language=findlanguage.name , branch=branch_exsit.nameBranch).first()
          if not codeInscrire:
               return Response({'data':'Etudiant nest pas  trouver '} , status=status.HTTP_404_NOT_FOUND)
          print(f"students found  {codeInscrire}")  
        seaason=Seasson.objects.filter(id=sessionId , branch=branch_exsit.nameBranch).first()
        if not seaason:
            return Response({'data':'Session nest pas  trouver '} , status=status.HTTP_404_NOT_FOUND) 
                    
                    
        abscenceStd=AbscenceEtudiant.objects.filter(seasson=seaason.id , codeInscrireEtd=codeInscrire.id).all()
        print(abscenceStd)                 
        duplicate=set()
        results=[]
        for i in range(len(abscenceStd)):
                                 
            if (abscenceStd[i].codeInscrireEtd ,abscenceStd[i].matiere ) not  in duplicate :
                    a={
                                           'etudiant':abscenceStd[i].codeInscrireEtd.etudiant.firstName+ "  "  + abscenceStd[i].codeInscrireEtd.etudiant.username ,
                                           'matiere':abscenceStd[i].matiere.nameOfMatiere,
                                           'code':abscenceStd[i].codeInscrireEtd.code,
                                           'classes':abscenceStd[i].className.code_class,
                                           'session':{
                                                'date_debut':abscenceStd[i].seasson.date_debut,
                                                'date_fin':abscenceStd[i].seasson.date_fin,
                                           },
                                           'totalAbs': 1 if not abscenceStd[i].abscence else 0,
                                           'absence':[
                                                {
                                                     'date':abscenceStd[i].jours,
                                                     'absence':abscenceStd[i].abscence
                                                }
                                           ]
                                      }
                    results.append(a)
                    duplicate.add((abscenceStd[i].codeInscrireEtd ,abscenceStd[i].matiere ))
            else :
                    for entry in results:
                            if  entry['etudiant'] == abscenceStd[i].codeInscrireEtd.etudiant.firstName+ "  "  + abscenceStd[i].codeInscrireEtd.etudiant.username  and  entry['code'] == abscenceStd[i].codeInscrireEtd.code  and entry['matiere'] == abscenceStd[i].matiere.nameOfMatiere:
                                                 entry['absence'].append({
                                                      'date':abscenceStd[i].jours,
                                                     'absence':abscenceStd[i].abscence
                                                 })
                                                 entry['totalAbs'] += 1
        return Response({
                         'data':results
            })           
                                      

                
                                      
                            
@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])                 
def histroyAbscentEtudiantSession(request , code , language , session):
     if request.method ==  'GET':
        if code and language :
               
          findlanguage=Language.objects.filter(name=language).first()
          if not findlanguage:
               return Response({'data':'language nest pas trouver ....'} , status=status.HTTP_404_NOT_FOUND)
          branch=request.user.branch
          branch_exsit=Branch.objects.filter(nameBranch=branch).first()
          if not branch_exsit:
               return Response({'data':'branch  nest pas trouver ....'} , status=status.HTTP_404_NOT_FOUND)
          
          codeInscrire=InscrireEtudiantLanguage.objects.filter(code=code , language=findlanguage.name , branch=branch_exsit.nameBranch).first()
          if not codeInscrire:
               return Response({'data':'Etudiant nest pas  trouver '} , status=status.HTTP_404_NOT_FOUND)
          print(codeInscrire) 
          seaason=Seasson.objects.filter(id=session).first()
          if not seaason:
            return Response({'data':'Etudiant nest pas  trouver '} , status=status.HTTP_404_NOT_FOUND) 
                    
                    
          abscenceStd=AbscenceEtudiant.objects.filter(seasson=seaason.id , codeInscrireEtd=codeInscrire.id).all()
          print(abscenceStd)                 
          duplicate=set()
          results=[]
          for i in range(len(abscenceStd)):
                                 
            if (abscenceStd[i].codeInscrireEtd ,abscenceStd[i].matiere ) not  in duplicate :
                    a={
                                           'etudiant':abscenceStd[i].codeInscrireEtd.etudiant.firstName+ "  "  + abscenceStd[i].codeInscrireEtd.etudiant.username,
                                           'matiere':abscenceStd[i].matiere.nameOfMatiere,
                                           'code':abscenceStd[i].codeInscrireEtd.code,
                                           'classes':abscenceStd[i].className.code_class,
                                           'session':{
                                                'date_debut':abscenceStd[i].seasson.date_debut,
                                                'date_fin':abscenceStd[i].seasson.date_fin,
                                           },
                                           'totalAbs': 1 if not abscenceStd[i].abscence else 0,
                                           'absence':[
                                                {
                                                     'date':abscenceStd[i].jours,
                                                     'absence':abscenceStd[i].abscence
                                                }
                                           ]
                                      }
                    results.append(a)
                    duplicate.add((abscenceStd[i].codeInscrireEtd ,abscenceStd[i].matiere ))
            else :
                    for entry in results:
                            if  entry['etudiant'] ==abscenceStd[i].codeInscrireEtd.etudiant.firstName+ "  "  + abscenceStd[i].codeInscrireEtd.etudiant.username and  entry['code'] == abscenceStd[i].codeInscrireEtd.code  and entry['matiere'] == abscenceStd[i].matiere.nameOfMatiere:
                                                 entry['absence'].append({
                                                      'date':abscenceStd[i].jours,
                                                     'absence':abscenceStd[i].abscence
                                                 })
                                                 entry['totalAbs'] += 1
        return Response({
                         'data':results
            }) 



               


@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def addPresenceTeacherView(request , sessionid):
    data = request.data
    errors = []
    user_branch = request.user.branch
    if not user_branch:
        return Response({'error': 'L\'utilisateur n\'a pas de branche associée.'}, status=400)
    if sessionid is None:
        return Response({'error': 'L\'ID de session est requis.'}, status=400)

    branch = Branch.objects.filter(nameBranch=user_branch.nameBranch).first()
    if not branch:
        return Response({'error': 'Branche introuvable.'}, status=400)
    
    if not user_branch:
        return Response({'error': 'L\'utilisateur n\'a pas de branche associée.'}, status=400)

    active_session = Seasson.objects.filter(id=sessionid, branch=user_branch).first()
    if not active_session:
        return Response({'error': 'Aucune session active trouvée.'}, status=400)

    for entry in data:
        name = entry.get('name')
        matiere_name = entry.get('matiere')
        class_code = entry.get('classOflearning')
        date = entry.get('date')
        present = entry.get('present')
        hours = entry.get('hours')

        teacher = Teacher.objects.filter(fullname=name).first()
        if not teacher:
            errors.append({'teacher': name, 'error': 'Enseignant introuvable'})
            continue

        matiere = Matiere.objects.filter(nameOfMatiere=matiere_name).first()
        class_obj = Classes.objects.filter(id=class_code , departement__branch__nameBranch=branch.nameBranch).first()

        if not (matiere and class_obj):
            errors.append({'teacher': name, 'error': 'Matière ou classe introuvable'})
            continue

        level = class_obj.level
        matiere_level = MatiereLevel.objects.filter(matiere=matiere.nameOfMatiere, level=level.name).first()
        teacher_branch = TeacherBranch.objects.filter(branchName=branch.nameBranch, teacherId=teacher.id).first()
        teacher_matiere = TeacherMatiere.objects.filter(branchteacher=teacher_branch.id, matiere=matiere.nameOfMatiere, classe=class_obj.id).first()

        # Vérifie la présence déjà enregistrée
        already_exists = AbscenceTeacher.objects.filter(
            teacher=teacher,
            seasson=active_session,
            jours=date,
            branch=branch,
            matiere=matiere,
            classOflearning=class_obj,
            level=level
        ).exists()

        if already_exists:
            errors.append({'teacher': name, 'error': 'Présence déjà enregistrée ce jour-là'})
            continue

        AbscenceTeacher.objects.create(
            teacher=teacher,
            seasson=active_session,
            jours=date,
            branch=branch,
            matiere=matiere,
            classOflearning=class_obj,
            level=level,
            presence=present,
            hours=hours
        )

    if errors:
        return Response({'status': 'partial_success', 'errors': errors}, status=207)
    else:
        return Response({'status': 'success', 'message': 'Toutes les présences ont été ajoutées avec succès.'}, status=201)





from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.db import transaction
from django.db.models import IntegerField, Max
from django.db.models.functions import Cast

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def getLastNumberCode(request, langue):
    branch = request.user.branch

    with transaction.atomic():
        # Lock les lignes concernées pour éviter la concurrence
        inscriptions = (
            InscrireEtudiantLanguage.objects
            .select_for_update()
            .filter(language=langue, branch=branch)
            .exclude(code__isnull=True)
            .exclude(code__exact='')
            .annotate(code_int=Cast('code', output_field=IntegerField()))
        )

        # Prendre le code le plus grand
        last_code = inscriptions.aggregate(Max('code_int'))['code_int__max']
        new_code = last_code + 1 if last_code else 1

        return Response({'data': new_code})


  
                                        
                                   
                         
                         
           
@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def getPresenceTeacher(request , search , sessionid):
          branch=request.user.branch
          seasson=Seasson.objects.filter(id=sessionid , branch=branch).first()
          if not seasson:
               return Response({'data':'No Session Ouvert'})
          teacherExist=Teacher.objects.filter(fullname=search).first()
          if not  teacherExist:
               return Response({'data':f"Teacher {search} Not found "} , status=status.HTTP_400_BAD_REQUEST)
          teacherInBranch=TeacherBranch.objects.filter(branchName=branch , teacherId=teacherExist).values_list('teacherId')
          if not  teacherExist:
               return Response({'data':f"Teacher {search} Not found "} , status=status.HTTP_400_BAD_REQUEST)
          if teacherInBranch.exists():
               absc=AbscenceTeacher.objects.filter(teacher__in=teacherInBranch , seasson=seasson.id)
               results=[]
               d=set()
               for i in range(len(absc)) :
                    if absc[i].teacher not in d :
                         a={
                              'teacher':absc[i].teacher.fullname,
                              'historique':[
                                   {
                                        'matiere':absc[i].matiere.nameOfMatiere,
                                        'classOflearning':absc[i].classOflearning.code_class,
                                        'jours':absc[i].jours,
                                        'hours':absc[i].hours,

                                   }
                              ]
                              
                         }
                         results.append(a)
                         d.add((absc[i].teacher ))
                    else :
                         for entry in results :
                              if entry['teacher'] == absc[i].teacher.fullname:
                                   entry['historique'].append ( {
                                         'matiere':absc[i].matiere.nameOfMatiere,
                                        'classOflearning':absc[i].classOflearning.code_class,
                                        'jours':absc[i].jours,
                                        'hours':absc[i].hours,
                                   })
                                    
               return  Response({
                     'data':results
                })
     

          
@api_view(['GET'])
def NbreEtdsInscrireView(request):
     if request.method == 'GET':
          seasson=Seasson.objects.filter(status=True).first()
          if not seasson:
                return  Response({
                     'data':'No Session Ouvert'
                })   
                
          getEtdsInscrireJours=LanguageLevelSeassonEtudiant.objects.filter(seasson=seasson.name)
          print(getEtdsInscrireJours)
          results=[]
          duplicate=set()
          for i in range(len(getEtdsInscrireJours)):
               if getEtdsInscrireJours[i].idcodeInscrire.branch.nameBranch not in duplicate:
                    a= {
                         'branch':getEtdsInscrireJours[i].idcodeInscrire.branch.nameBranch,
                         'dateNbreIns':[
                              {
                                   'date':getEtdsInscrireJours[i].date,
                                   'nbreInscrire':1
                              }
                         ],
                    }
                    results.append(a)
                    duplicate.add((getEtdsInscrireJours[i].idcodeInscrire.branch.nameBranch))
               else :
                    for entry in results :
                         if entry['branch'] == getEtdsInscrireJours[i].idcodeInscrire.branch.nameBranch  :
                              existDeja=False
                              for j in  entry['dateNbreIns'] :
                                   if j['date'] == getEtdsInscrireJours[i].date :
                                        j['nbreInscrire'] +=1
                                        existDeja=True
                                        break
                              if existDeja == False:
                                   entry['dateNbreIns'].append(
                                         {
                                        'date':getEtdsInscrireJours[i].date,
                                        'nbreInscrire':1
                              }
                                   )
                                   
                                        
                                    
                                        
                                   
                          
                              
                              

          return Response({
               'data':results
          })
          
          



@api_view(['GET'])
def getEnseignantAvecMatiereNbreHeureView(request):
     if request.method == 'GET':
          seosson=Seasson.objects.filter(status=True)
          getEnsgHours=AbscenceTeacher.objects.filter(seasson=seosson[0].name)
          results=[]
          duplicate=set()
          for i in range(len(getEnsgHours)):
               nbreHeureMatiere=MatierePrixHeure.objects.filter(enseignant=getEnsgHours[i].teacher.id , matiere=getEnsgHours[i].matiere.nameOfMatiere, level=getEnsgHours[i].level.name)
               if getEnsgHours[i].teacher.id   not in duplicate :
                    a = {
                         'teacherId':getEnsgHours[i].teacher.id,
                         'teacherName':getEnsgHours[i].teacher.fullname,
                         'details':[
                              {
                                        'matiere':getEnsgHours[i].matiere.nameOfMatiere,
                                        'level':getEnsgHours[i].level.name,
                                        'nbreHeure':getEnsgHours[i].hours,
                                        'prixHeure':nbreHeureMatiere[0].prixHeure
                              }
                         ]
                      

                    }
                    duplicate.add((getEnsgHours[i].teacher.id ))
                    results.append(a)
               else :
                    for entry in results :
                         if entry['teacherId'] ==  getEnsgHours[i].teacher.id  :
                              notrouve=True
                              for j in  entry['details'] :
                                   if j['matiere'] ==getEnsgHours[i].matiere.nameOfMatiere and  j['level'] == getEnsgHours[i].level.name and  j['prixHeure']==nbreHeureMatiere[0].prixHeure :
                                        j['nbreHeure'] +=getEnsgHours[i].hours
                                        print("Flase       ")
                                        notrouve=False
                              if notrouve :
                                
                            
                                   entry['details'].append({
                                         'matiere':getEnsgHours[i].matiere.nameOfMatiere,
                                        'level':getEnsgHours[i].level.name,
                                        'nbreHeure':getEnsgHours[i].hours,
                                        'prixHeure':nbreHeureMatiere[0].prixHeure
                                   })
                                   
                             
                                   
                              
               


                    
               

          return Response({
               'data':results
          })

@api_view(['GET'])
def dataHeureTeacherView(request , branch, name):
     if request.method == 'GET':
          seasson=Seasson.objects.filter(status=True).first()
          if not seasson:
                return Response({'data':'Session Fermer'} , status=status.HTTP_404_NOT_FOUND)
          branch_exist=Branch.objects.filter(nameBranch=branch).first()
          if not branch_exist:
               return Response({'data':'Branch No trouver'} , status=status.HTTP_404_NOT_FOUND)
               
          teacher=Teacher.objects.filter(fullname=name).first()
          if not teacher:
                return Response({'data':'Teacher  Not found '} ,status=status.HTTP_404_NOT_FOUND)
          
          verifyProfBranch=TeacherBranch.objects.filter(branchName=branch_exist.nameBranch ,teacherId=teacher.id).first()
          if not verifyProfBranch:
                return Response({'data':'Teacher   Not found in Branch '} ,status=status.HTTP_404_NOT_FOUND)

       
          findHoursFromTeacher=AbscenceTeacher.objects.filter(teacher=teacher.id , seasson=seasson.name , branch=branch_exist.nameBranch)
          nbreHeureMatiereD=MatierePrixHeure.objects.filter(teacherBranch=verifyProfBranch.id)

        
      
          print(len(findHoursFromTeacher))
          results=[]
          duplicate=set()
          for i in range(len(findHoursFromTeacher)):
                for m in range(len(nbreHeureMatiereD)):
                  if   nbreHeureMatiereD[m].matiere.nameOfMatiere==findHoursFromTeacher[i].matiere.nameOfMatiere and nbreHeureMatiereD[m].level.name ==findHoursFromTeacher[i].level.name:
                    if findHoursFromTeacher[i].teacher.id not in duplicate:
                        a= {
                            'teacherId':findHoursFromTeacher[i].teacher.id,
                            'teacher':findHoursFromTeacher[i].teacher.fullname,
                            'details':[
                                {
                                            'matiere':findHoursFromTeacher[i].matiere.nameOfMatiere,
                                            'level':findHoursFromTeacher[i].level.name,
                                            'nbreHeure':findHoursFromTeacher[i].hours,
                                            'prixHeure': nbreHeureMatiereD[m].prixHeure
                                }
                            ]

                        }
                        results.append(a)
                        duplicate.add(findHoursFromTeacher[i].teacher.id)
                    else :
                        for entry in results :
                            if entry['teacherId'] == findHoursFromTeacher[i].teacher.id :
                                notrouve=True
                                for j in  entry['details'] :
                                    if j['matiere'] ==findHoursFromTeacher[i].matiere.nameOfMatiere and  j['level'] == findHoursFromTeacher[i].level.name and  j['prixHeure']==nbreHeureMatiereD[m].prixHeure :
                                            j['nbreHeure'] +=findHoursFromTeacher[i].hours
                                            print("Flase       ")
                                            notrouve=False
                                if notrouve :
                                    
                                
                                    entry['details'].append({
                                            'matiere':findHoursFromTeacher[i].matiere.nameOfMatiere,
                                            'level':findHoursFromTeacher[i].level.name,
                                            'nbreHeure':findHoursFromTeacher[i].hours,
                                            'prixHeure': nbreHeureMatiereD[m].prixHeure
                                    })
            

          for k in results :
             
                      k['totalPrix'] = np.sum([ i['nbreHeure']* i['prixHeure']  for i in k['details']])
                      
                
                             


    
          return  Response({
                'data':results
            })


def dataHeureTeacherViews(teacher , branch , seasson):
    
          findHoursFromTeacher=AbscenceTeacher.objects.filter(teacher=teacher , branch=branch ,seasson=seasson)
          results=[]
          if len(findHoursFromTeacher) >0:
            
            duplicate=set()
            for i in range(len(findHoursFromTeacher)):
                nbreHeureMatiere=MatierePrixHeure.objects.filter( matiere=findHoursFromTeacher[i].matiere.nameOfMatiere, level=findHoursFromTeacher[i].level.name)

                if findHoursFromTeacher[i].teacher.id not in duplicate:
                        a= {
                            'teacherId':findHoursFromTeacher[i].teacher.id,
                            'teacher':findHoursFromTeacher[i].teacher.fullname,
                            'details':[
                                {
                                            'matiere':findHoursFromTeacher[i].matiere.nameOfMatiere,
                                            'level':findHoursFromTeacher[i].level.name,
                                            'nbreHeure':findHoursFromTeacher[i].hours,
                                            'prixHeure':nbreHeureMatiere[0].prixHeure
                                }
                            ]

                        }
                        results.append(a)
                        duplicate.add(findHoursFromTeacher[i].teacher.id)
                else :
                        for entry in results :
                            if entry['teacherId'] == findHoursFromTeacher[i].teacher.id :
                                notrouve=True
                                for j in  entry['details'] :
                                    if j['matiere'] ==findHoursFromTeacher[i].matiere.nameOfMatiere and  j['level'] == findHoursFromTeacher[i].level.name and  j['prixHeure']==nbreHeureMatiere[0].prixHeure :
                                            j['nbreHeure'] +=findHoursFromTeacher[i].hours
                                            print("Flase       ")
                                            notrouve=False
                                if notrouve :
                                    
                                
                                    entry['details'].append({
                                            'matiere':findHoursFromTeacher[i].matiere.nameOfMatiere,
                                            'level':findHoursFromTeacher[i].level.name,
                                            'nbreHeure':findHoursFromTeacher[i].hours,
                                            'prixHeure':nbreHeureMatiere[0].prixHeure
                                    })
                    


            print(findHoursFromTeacher)
            return  Response({
               'data':results
              })

@api_view(['GET'])
def payesProfesseurView(request , name , branch):
     if request.method == 'GET':
          seasson=Seasson.objects.filter(status=True).first()
          if not  seasson:
                return Response({'data':'Session Fermer'} , status=status.HTTP_404_NOT_FOUND)
          branchEx=Branch.objects.filter(nameBranch=branch).first()
         
          if not  branchEx:
                return Response({'data':'Branch  Not found '} ,status=status.HTTP_404_NOT_FOUND)
          teacher=Teacher.objects.filter(fullname=name).first()
          if not teacher:
                return Response({'data':'Teacher  Not found '} ,status=status.HTTP_404_NOT_FOUND)
          
          verifyProfBranch=TeacherBranch.objects.filter(branchName=branchEx.nameBranch ,teacherId=teacher.id).first()
          if not verifyProfBranch:
                return Response({'data':'Teacher   Not found in Branch '} ,status=status.HTTP_404_NOT_FOUND)

          verifyPayes=ResultsEnseignantPayes.objects.filter(seasson=seasson.name , teacherBranch=verifyProfBranch.id ).first()
          if  verifyPayes:
                return Response({'data':'Deja  Payee'} ,status=status.HTTP_404_NOT_FOUND)    
               
          budget=Budget.objects.filter(seasson=seasson.name ,branch=branchEx.nameBranch).first() 
          if not  budget:
                return Response({'data':'Budget  Not found '} ,status=status.HTTP_404_NOT_FOUND)

        #   retrer=RetreBudget.objects.filter(budget=budget.id ).aggregate(Sum('retrer'))['retrer__sum']  or 0
          retrer_total = RetreBudget.objects.filter(budget=budget.id).aggregate(total=Sum('retrer'))['total'] or 0
          
          a=dataHeureTeacherViews(teacher.id , branchEx.nameBranch , seasson.name)
          res=a.data
          total=0
          if 'data' in res:
           for i in res['data']:
             for j in i['details'] :
                total+=j['nbreHeure'] * j['prixHeure']
          else:
                return Response({'data':'Hours   Not found '} ,status=status.HTTP_404_NOT_FOUND)

                
          
          new_total = retrer_total + total

          if budget.prix >= new_total:  # Vérification du budget disponible
            # Créer le paiement du professeur
            payment_data = {
                'teacherBranch': verifyProfBranch.id,
                'seasson': seasson.name,
                'prix': total,
                'date': timezone.now().date()
            }

            serializer_payer_prof = PayerProfFixeSerializer(data=payment_data)
            if serializer_payer_prof.is_valid():
                payment_instance = serializer_payer_prof.save()

                # Ajouter une ligne de retrait du budget
                note = f"Payer le professeur {teacher.fullname}"
                retrer_data = {
                    'budget': budget.id,  # Correction: utiliser l'ID du budget
                    'retrer': payment_instance.prix,
                    'date': timezone.now().date(),
                    'note': note
                }

                serializer_retrer_budget = RetreBudgetSerializer(data=retrer_data)
                if serializer_retrer_budget.is_valid():
                    serializer_retrer_budget.save()
                    return Response({'data': 'Paiement effectué avec succès'}, status=status.HTTP_200_OK)
                else:
                    payment_instance.delete()
                    return Response({'data': 'Erreur lors du paiement du professeur'}, status=status.HTTP_400_BAD_REQUEST)
            return Response(serializer_payer_prof.errors, status=status.HTTP_400_BAD_REQUEST)

          return Response({'data': 'Budget insuffisant pour payer le professeur'}, status=status.HTTP_400_BAD_REQUEST)
                    


               
                
@api_view(['GET'])
def verifieEnsPayesOuPas(request , name , branch):
     if request.method == 'GET':
            teacher=Teacher.objects.filter(fullname=name).first()

            if not teacher:
                    return Response({'data':'Teacher   Not found '} ,status=status.HTTP_404_NOT_FOUND)
            branch_exist=Branch.objects.filter(nameBranch=branch).first()
            if not branch_exist:
                    return Response({'data':'Branch  Not found '} ,status=status.HTTP_404_NOT_FOUND)
            
            prof_exsit_branch=TeacherBranch.objects.filter(branchName=branch_exist.nameBranch, teacherId=teacher.id).first()
            if not prof_exsit_branch:
                    return Response({'data':'Teacher   Not found In Branch '} ,status=status.HTTP_404_NOT_FOUND)
            seasson=Seasson.objects.filter(status=True).first()
            if not seasson:
                    return Response({'data':'No Session  Open '} ,status=status.HTTP_404_NOT_FOUND)
            deja_prof_payee=ResultsEnseignantPayes.objects.filter(teacherBranch=prof_exsit_branch.id , seasson=seasson.name).first()
            if not deja_prof_payee:
                    return Response({'data':False} )
            return Response({'data':True})


                 


                 

         
                 
from django.db.models import Sum               
@api_view(['GET'])
def budgetInSession(request):
     if request.method == 'GET':
          seasson = Seasson.objects.filter(status=True).first()  

          if seasson:
             sumBudget = Paiement.objects.filter(seasson=seasson.name).aggregate(Sum('prix'))['prix__sum'] or 0
          else:
            sumBudget = 0  

          print(sumBudget)
        
          return  Response({
               'data':sumBudget
          })
                     
       

@api_view(['GET'])
def verifyTeacherExistOUpas(request , name , branch) :
     if request.method == 'GET':
          if name and branch :
            branchExist=Branch.objects.filter(nameBranch=branch).first()
            if not branchExist:
                    return Response({'data': 'Branch not found '}, status=status.HTTP_404_NOT_FOUND)

                    
            teacher=Teacher.objects.filter(fullname=name).first()
            if not teacher:
                    return Response({'data': 'Teacher not found '}, status=status.HTTP_404_NOT_FOUND)
            
            teacherBranch=TeacherBranch.objects.filter(branchName=branchExist.nameBranch , teacherId=teacher.id).first()
            if not teacherBranch:
                        return Response({'data': 'Teacher Not Found in This Branch '}, status=status.HTTP_404_NOT_FOUND)
            

            return Response( {
                        'data': "OUI exsit"
                })
               

@api_view(['GET'])
def SumBudget(request):
     total=Paiement.objects.filter(seasson='S02').aggregate(Sum('prix'))['prix__sum']
     budget=Budget.objects.filter(seasson='S02').first()
     if budget:
                            budget.prix=total
                            budget.save()

     return Response({
          'data':total
     })
          
@api_view(['GET'])
def Retrer(request):
          
          total=RetreBudget.objects.filter(budget=1).aggregate(Sum('retrer'))['retrer__sum']
          return Response( {
               'data':total
          })

     
          
                     
@api_view(['GET'])
def BudgetRetrer(request):
     totalBuget=Paiement.objects.filter(seasson='S02').aggregate(Sum('prix'))['prix__sum']
     totalRetrer=RetreBudget.objects.filter(budget=1).aggregate(Sum('retrer'))['retrer__sum']
     a={
          'totalBuget':totalBuget,
          'totalRetrer':totalRetrer

     }
     return Response({
          'data':a
     }) 



@api_view(['GET'])
def getRetierWithDetails(request):
     if request.method == 'GET':
          afficheAllRetier=RetreBudget.objects.all()
          results =[]
          for i in range(len(afficheAllRetier)):
               a= {
                    'retre':afficheAllRetier[i].retrer,
                    'note':afficheAllRetier[i].note,
               }
               results.append(a)
          return Response({
               'data':results
          })
         


from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Count
from .serializers import BranchSerializer

@api_view(['GET'])

@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def allBranchView(request, session , branch):
    if request.method == 'GET':
        # Vérifier si la session existe
        season = Seasson.objects.filter(name=session , branch=branch).first()
        if not season:
            return Response({'message': 'Aucune session ouverte'}, status=status.HTTP_404_NOT_FOUND)

        # Récupérer toutes les branches
        all_branches = Branch.objects.filter(nameBranch=branch)

        # Compter le nombre d'inscriptions par branche
        inscriptions_count = (
            LanguageLevelSeassonEtudiant.objects
            .filter(seasson=season)
            .values('idcodeInscrire__branch__nameBranch')
            .annotate(totalInscrire=Count('id'))
        )

        # Convertir les résultats en dictionnaire {branch_name: count}
        count_dict = {item['idcodeInscrire__branch__nameBranch']: item['totalInscrire'] for item in inscriptions_count}

        # Construire la réponse avec toutes les branches, même celles sans inscriptions
        results = [
            {
                'branch': branch.nameBranch,
                'totalInscrire': count_dict.get(branch.nameBranch, 0)
            }
            for branch in all_branches
        ]

        return Response({'data': results}, status=status.HTTP_200_OK)

# @api_view(['GET'])   
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated])
# def DetailsInscrireInBranchView(request , name , session):
#      if request.method == 'GET':
#           if name:
#                seasson=Seasson.objects.filter(name=session).first()
#                if not seasson:
#                     return Response({'data':'No Session Ouvert'})
#                getEtdsInscrireJours=LanguageLevelSeassonEtudiant.objects.filter(seasson=seasson.id ,idcodeInscrire__branch__nameBranch=name )
#                print(getEtdsInscrireJours)
#                results=[]
#                duplicate=set()
#                for i in range(len(getEtdsInscrireJours)):
#                   paiememtDate=Paiement.objects.filter(seasson=seasson.id ,idInscrire=getEtdsInscrireJours[i].idcodeInscrire.id , date=getEtdsInscrireJours[i].date)
#                 #   print(paiememtDate[0].prix)
#                   prix = paiememtDate.first().prix if paiememtDate else 0
#                   if getEtdsInscrireJours[i].idcodeInscrire.branch.nameBranch not in duplicate:
#                         a= {
#                             'branch':getEtdsInscrireJours[i].idcodeInscrire.branch.nameBranch,
                            
#                             'dateNbreIns':[
#                                 {
#                                     'date':getEtdsInscrireJours[i].date,
#                                     'nbreInscrire':1,
#                                     'prxiTotal':prix # paiememtDate[0].prix
#                                 }
#                             ],
#                         }
#                         results.append(a)
#                         duplicate.add((getEtdsInscrireJours[i].idcodeInscrire.branch.nameBranch))
#                   else :

#                         for entry in results :
#                             if entry['branch'] == getEtdsInscrireJours[i].idcodeInscrire.branch.nameBranch  :
#                                 existDeja=False
#                                 for j in  entry['dateNbreIns'] :
#                                     if j['date'] == getEtdsInscrireJours[i].date :
#                                             j['nbreInscrire'] +=1
#                                             j['prxiTotal']+= prix # paiementDate[0].prix
#                                             existDeja=True
#                                             break
#                                 if existDeja == False:
#                                     entry['dateNbreIns'].append(
#                                             {
#                                             'date':getEtdsInscrireJours[i].date,
#                                             'nbreInscrire':1 ,
#                                              'prxiTotal': prix # paiementDate[0].prix

#                                 }
#                                     ) 

#                return Response({
#                     'data':results
#                 })


@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def DetailsInscrireInBranchView(request, name, session):
    if request.method == 'GET':
        if not name:
            return Response({'error': 'Branch name is required'}, status=400)

        seasson = Seasson.objects.filter(name=session).first()
        if not seasson:
            return Response({'data': 'No Session Ouvert'}, status=404)

        inscriptions = LanguageLevelSeassonEtudiant.objects.filter(
            seasson=seasson.id,
            idcodeInscrire__branch__nameBranch=name
        )
        totalPrix=0

        results = {}

        for etudiant in inscriptions:
            branch = etudiant.idcodeInscrire.branch.nameBranch
            date = etudiant.date

            # Vérifier le paiement
            paiement_sum = Paiement.objects.filter(
                seasson=seasson.id,
                idInscrire=etudiant.idcodeInscrire.id
             ).aggregate(total=Sum('prix'))['total'] or 0

            prix = paiement_sum
            totalPrix += prix


            # prix = paiement.prix if paiement else 0
            # totalPrix += prix

            # Si la branche n'existe pas encore
            if branch not in results:
                results[branch] = {
                    'branch': branch,
                    'dateNbreIns': []
                }

            # Vérifier si la date existe déjà dans dateNbreIns
            date_entry = next((item for item in results[branch]['dateNbreIns'] if item['date'] == date), None)

            if date_entry:
                date_entry['nbreInscrire'] += 1
                date_entry['prxiTotal'] += prix
            else:
                results[branch]['dateNbreIns'].append({
                    'date': date,
                    'nbreInscrire': 1,
                    'prxiTotal': prix
                })

        print(totalPrix)
        return Response({'data': list(results.values())})

               

@api_view(['GET'])
def getAllEnseigant (request):
     if request.method == 'GET':
          seasson=Seasson.objects.filter(status=True).first()
          if not seasson:
               return Response({'data':'No Session Ouvert' })
          
          teachers=Teacher.objects.filter(active=True)
          serializerTeacher=TeacherAddSerializer(teachers , many=True)
          return Response(serializerTeacher.data)
     
     
@api_view(['GET'])
def DetalisEtudiantInscrireParJour(request , branchName , dateName , session):
     if request.method == 'GET':
          seasson=Seasson.objects.filter(name=session).first()
          if not seasson:
               return Response({'data':'No Session Ouvert '})
          allStdInBranch = LanguageLevelSeassonEtudiant.objects.filter(
            date=dateName,
            idcodeInscrire__branch__nameBranch=branchName,
            seasson=seasson.name
                )
          results=[]
          duplicate=set()
          for i in range(len(allStdInBranch)):
               if allStdInBranch[i].idcodeInscrire.etudiant.id not in duplicate :
                    a= {
                         'name':allStdInBranch[i].idcodeInscrire.etudiant.firstName,
                         'class': allStdInBranch[i].classOflearning.code_class,
                         'level': allStdInBranch[i].classOflearning.level.name,

                    }
                    duplicate.add((allStdInBranch[i].idcodeInscrire.etudiant.id))
                    results.append(a)
          return Response (
                 {
                      'data':results
                 }
            )
                

from django.db.models import Q, F, Subquery, OuterRef


@api_view(['GET'])
def etdPaiementEffectuerTotal(request):
    if request.method == 'GET':
        seasson=Seasson.objects.filter(status=True).first()
        if not seasson:
             return Response({'data':'No session Ouvert Trouver'})
        # Sous-requête pour récupérer le prix requis selon la branche et la session
        prix_requis_subquery = PrixPaiementBranchSession.objects.filter(
            branch=OuterRef('idInscrire__branch'),  
            seasson=OuterRef('seasson')  # Correction ici, on prend la session directement de Paiement
        ).values('prix')[:1]  # Prend uniquement le premier résultat

        # Filtrer les paiements non complétés (prix payé < prix requis)
        paiementNotComp = Paiement.objects.annotate(
            prix_requis=Subquery(prix_requis_subquery)
        ).filter(prix__lt=F('prix_requis') , seasson=seasson.name)  # Comparaison dynamique

        # Construire la réponse JSON
        data = [
            {
                "id": p.id,
                "branch": p.idInscrire.branch.nameBranch,
                "seasson": p.seasson.name,  # Ajout du nom de la session pour plus de clarté
                "prix": p.prix,
                "prix_requis": p.prix_requis,
                "nameStd": p.idInscrire.etudiant.firstName,
                "code": p.idInscrire.code,
            }
            for p in paiementNotComp
        ]

        return Response({"paiements_non_effectues": data})
    


from django.db.models import Sum, Q
from .models import Paiement, RetreBudget

from rest_framework.response import Response
from rest_framework.decorators import api_view
from .models import Paiement, RetreBudget
from rest_framework.response import Response
from rest_framework.decorators import api_view
from django.db.models import Sum
from .models import Paiement, RetreBudget

from django.db.models import Sum
from .models import Paiement, RetreBudget
from rest_framework.response import Response
from rest_framework.decorators import api_view
from django.db.models import Sum
from .models import Paiement, RetreBudget



@api_view(['GET'])
def entreSortieParJourView(request):
    if request.method == 'GET':
        # Récupérer la session (par exemple 'S02') à partir de la requête GET
        seasson=Seasson.objects.filter(status=True).first()
        if not seasson:
             return Response({'data':'No session Ouvert Trouver'})   # Assurez-vous d'extraire correctement la session

        # Effectuer une requête pour récupérer les paiements et retraits par jour pour la session donnée
        paiements = Paiement.objects.filter(seasson__name=seasson.name)
        retraits = RetreBudget.objects.filter(budget__seasson__name=seasson.name)

        # Créer une liste finale pour afficher les données par jour
        details_par_jour = []

        # Récupérer toutes les dates uniques des paiements et retraits
        jours = set([p.date for p in paiements] + [r.date for r in retraits])
        jours = sorted(list(jours))  # Trier les jours

        # Itérer sur chaque jour
        for jour in jours:
            # Récupérer les paiements pour ce jour
            paiements_jour = paiements.filter(date=jour)
            retraits_jour = retraits.filter(date=jour)

            # Créer une liste des paiements pour ce jour
            liste_entrer = [
                {'prix': p.prix, 'date': p.date , 'etudiant':p.etudiant.firstName if p.etudiant else 'N/A',}
                for p in paiements_jour
            ]

            # Créer une liste des retraits pour ce jour
            liste_sortir = [
                {'budget': r.budget.seasson.name, 'retrait': r.retrer, 'note': r.note, 'date': r.date}
                for r in retraits_jour
            ]

            # Calculer le total des paiements (totalEntre)
            total_entrer = paiements_jour.aggregate(total=Sum('prix'))['total'] or 0

            # Calculer le total des retraits (totalSortie)
            total_sortir = retraits_jour.aggregate(total=Sum('retrer'))['total'] or 0

            details_par_jour.append({
                'date': jour,
                'totalEntre': total_entrer,  # Total des paiements pour ce jour
                'totalSortie': total_sortir,  # Total des retraits pour ce jour
                'entrer': liste_entrer,  # Liste des entrées (paiements)
                'sortir': liste_sortir,  # Liste des sorties (retraits)
            })

        # Retourner la réponse en JSON via Response
        return Response({
            'data': details_par_jour
        })




from rest_framework.response import Response
from rest_framework.decorators import api_view
from django.db.models import Sum
from .models import Paiement, RetreBudget

@api_view(['GET'])
def entreSortieParJourSansDetailsView(request):
    if request.method == 'GET':
        # Récupérer la session (par exemple 'S02') à partir de la requête GET
        session = Seasson.objects.filter(status=True).first()
        if not session:  # Assurez-vous d'extraire correctement la session
             return Response({
                  'data':'No Session Trouver'
             })

        # Effectuer une requête pour récupérer les paiements et retraits par jour pour la session donnée
        paiements = Paiement.objects.filter(seasson__name=session.name)
        retraits = RetreBudget.objects.filter(budget__seasson__name=session.name)

        # Créer une liste finale pour afficher les données par jour
        details_par_jour = []

        # Récupérer toutes les dates uniques des paiements et retraits
        jours = set([p.date for p in paiements] + [r.date for r in retraits])
        jours = sorted(list(jours))  # Trier les jours

        # Itérer sur chaque jour
        for jour in jours:
            # Récupérer les paiements pour ce jour
            paiements_jour = paiements.filter(date=jour)
            retraits_jour = retraits.filter(date=jour)

            # Calculer le total des paiements (totalEntre)
            total_entrer = paiements_jour.aggregate(total=Sum('prix'))['total'] or 0

            # Calculer le total des retraits (totalSortie)
            total_sortir = retraits_jour.aggregate(total=Sum('retrer'))['total'] or 0

            details_par_jour.append({
                'date': jour,
                'totalEntre': total_entrer,  # Total des paiements pour ce jour
                'totalSortie': total_sortir,  # Total des retraits pour ce jour
            })

        # Retourner la réponse en JSON via Response
        return Response({
            'data': details_par_jour
        })



@api_view(['GET'])
def entreSortieParJourSpecifiqueView(request, jour):
    if request.method == 'GET':
        # Filtrer les paiements et les retraits pour la session 'S02' et la date spécifiée
        paiements = Paiement.objects.filter(seasson__name='S02', date=jour)
        retraits = RetreBudget.objects.filter(budget__seasson__name='S02', date=jour)

        # Calculer le total des paiements pour ce jour
        total_entrer = paiements.aggregate(total=Sum('prix'))['total'] or 0

        # Calculer le total des retraits pour ce jour
        total_sortir = retraits.aggregate(total=Sum('retrer'))['total'] or 0

        # Créer la liste des paiements pour ce jour
        liste_entrer = [
            {'prix': p.prix, 'date': p.date, 'etudiant': p.etudiant.firstName if p.etudiant else 'N/A'}
            for p in paiements
        ]

        # Créer la liste des retraits pour ce jour
        liste_sortir = [
            {'budget': r.budget.seasson.name, 'retrait': r.retrer, 'note': r.note, 'date': r.date}
            for r in retraits
        ]

        # Retourner la réponse avec les totaux et les détails
        return Response({
            'date': jour,
            'totalEntre': total_entrer,
            'totalSortie': total_sortir,
            'entrerDetails': liste_entrer,  # Détails des paiements (entrées)
            'sortirDetails': liste_sortir,  # Détails des retraits (sorties)
        })
    



from django.db.models import Sum
from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import Teacher, Branch, TeacherBranch, EnseignantFixe, Seasson, ResultsEnseignantPayes, Budget, RetreBudget
from .serializers import PayerProfFixeSerializer, RetreBudgetSerializer

@api_view(['POST'])
def payerProfFixeView(request, branch):
    if request.method == 'POST':
        teacher_name = request.data.get('name')
        print(teacher_name)

        # Vérifier l'existence du professeur
        teacher = Teacher.objects.filter(fullname=teacher_name).first()
        if not teacher:
            return Response({'data': 'Teacher not found'}, status=status.HTTP_404_NOT_FOUND)

        # Vérifier l'existence de la branche
        branch_obj = Branch.objects.filter(nameBranch=branch).first()
        if not branch_obj:
            return Response({'data': 'Branch not found'}, status=status.HTTP_404_NOT_FOUND)

        # Vérifier si le professeur appartient à cette branche
        teacher_branch = TeacherBranch.objects.filter(branchName=branch_obj.nameBranch, teacherId=teacher.id).first()
        if not teacher_branch:
            return Response({'data': 'Teacher not found in Branch'}, status=status.HTTP_404_NOT_FOUND)

        # Vérifier si c'est un professeur fixe
        ensgf = EnseignantFixe.objects.filter(teacherBranch=teacher_branch.id).first()
        if not ensgf:
            return Response({'data': 'EnseignantFixe not found for this teacher'}, status=status.HTTP_404_NOT_FOUND)

        # Vérifier s'il y a une saison ouverte
        season = Seasson.objects.filter(status=True).first()
        if not season:
            return Response({'data': 'No open season found'}, status=status.HTTP_404_NOT_FOUND)

        # Vérifier si le professeur a déjà été payé pour cette saison
        already_paid = ResultsEnseignantPayes.objects.filter(teacherBranch=teacher_branch.id, seasson=season.name).exists()
        if already_paid:
            return Response({'data': f'Teacher has already been paid for season {season.name}'}, status=status.HTTP_400_BAD_REQUEST)

        # Vérifier le budget disponible pour cette saison et branche
        budget = Budget.objects.filter(seasson=season.name, branch=branch_obj.nameBranch).first()
        if not budget:
            return Response({'data': f'No budget found for season {season.name}'}, status=status.HTTP_400_BAD_REQUEST)

        # Calculer le total des retraits de ce budget
        retrer_total = RetreBudget.objects.filter(budget=budget.id).aggregate(total=Sum('retrer'))['total'] or 0
        new_total = retrer_total + ensgf.prix

        if budget.prix >= new_total:  # Vérification du budget disponible
            # Créer le paiement du professeur
            payment_data = {
                'teacherBranch': teacher_branch.id,
                'seasson': season.name,
                'prix': ensgf.prix,
                'date': timezone.now().date()
            }

            serializer_payer_prof = PayerProfFixeSerializer(data=payment_data)
            if serializer_payer_prof.is_valid():
                payment_instance = serializer_payer_prof.save()

                # Ajouter une ligne de retrait du budget
                note = f"Payer le professeur {teacher_name}"
                retrer_data = {
                    'budget': budget.id,  # Correction: utiliser l'ID du budget
                    'retrer': payment_instance.prix,
                    'date': timezone.now().date(),
                    'note': note
                }

                serializer_retrer_budget = RetreBudgetSerializer(data=retrer_data)
                if serializer_retrer_budget.is_valid():
                    serializer_retrer_budget.save()
                    return Response({'data': 'Paiement effectué avec succès'}, status=status.HTTP_200_OK)
                else:
                    payment_instance.delete()
                    return Response({'data': 'Erreur lors du paiement du professeur'}, status=status.HTTP_400_BAD_REQUEST)
            return Response(serializer_payer_prof.errors, status=status.HTTP_400_BAD_REQUEST)

        return Response({'data': 'Budget insuffisant pour payer le professeur'}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def verifySiInfoTeacher(request, branch):
     if request.method == 'POST':
          teacher_name = request.data.get('name')

        # Vérifier l'existence du professeur
          teacher = Teacher.objects.filter(fullname=teacher_name).first()
          if not teacher:
            return Response({'data': 'Teacher not found'}, status=status.HTTP_404_NOT_FOUND)

        # Vérifier l'existence de la branche
          branch_obj = Branch.objects.filter(nameBranch=branch).first()
          if not branch_obj:
            return Response({'data': 'Branch not found'}, status=status.HTTP_404_NOT_FOUND)

        # Vérifier si le professeur appartient à cette branche
          teacher_branch = TeacherBranch.objects.filter(branchName=branch_obj.nameBranch, teacherId=teacher.id).first()
          if not teacher_branch:
            return Response({'data': 'Teacher not found in Branch'}, status=status.HTTP_404_NOT_FOUND)

        # Vérifier si c'est un professeur fixe
          ensgf = EnseignantFixe.objects.filter(teacherBranch=teacher_branch.id).first()
          if not ensgf:
            return Response({'data': 'EnseignantFixe not found for this teacher'}, status=status.HTTP_404_NOT_FOUND)
          resutls={
                    'nom':ensgf.teacherBranch.teacherId.fullname,
                    'prix':ensgf.prix,
                    'branch':branch_obj.nameBranch,
               }
          
          return Response({
               'data':resutls
          })
          
     
        

          


# @api_view(['GET'])
# def afficheRestBudgetView(request):
#      if request.method == 'GET':
#           budegt=Budget.objects.filter(seasson='S02').first()
#           if not  budegt:
#             return Response({'data':' No budget Trouver '})  
#           retrer=RetreBudget.objects.filter(budget__seasson__name='S02').aggregate(Sum('retrer'))['retrer__sum'] or 0
#           respos=Responsable.objects.all()
#           res=[
#                {
#                     'budegt':budegt.prix,
#                     'retrer':retrer,
#                     'rest':budegt.prix-retrer,
#                     'resp':[
#                          {
#                               'name':i.nom,
#                               'pourcentage':i.pourcentage,
#                               'prix':(budegt.prix-retrer)*(i.pourcentage/100)
#                          }
#                          for i in respos
#                     ]

#                }
#           ]
#           return Response({
#                'data':res
#           })
           

from django.utils import timezone
from django.db.models import Sum
from rest_framework.decorators import api_view
from rest_framework.response import Response
from decimal import ROUND_DOWN, Decimal
from decimal import Decimal, ROUND_HALF_DOWN

from decimal import Decimal, ROUND_HALF_EVEN
from django.db.models import Sum
from rest_framework.response import Response
from rest_framework.decorators import api_view
from django.utils import timezone
from .models import Seasson, Branch, ResponsableBranch, PaiementResponsable, Budget, RetreBudget
from .serializers import PaiementResponsableSerializer, RetreBudgetSerializer
# views.py
from django.utils import timezone
from django.db.models import Sum
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from decimal import Decimal, ROUND_HALF_EVEN
from .models import *
from .serializers import *

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def payerResponsableView(request, branch, session):
    if request.method == 'GET':
        # Vérification de la session
        session_obj = Seasson.objects.filter(name=session , branch=branch).first()
        if not session_obj:
            return Response({'data': 'Aucune session ouverte'}, status=status.HTTP_400_BAD_REQUEST)

        # Vérification de la branche
        branch_exist = Branch.objects.filter(nameBranch=branch).first()
        if not branch_exist:
            return Response({'data': 'Branche non trouvée'}, status=status.HTTP_404_NOT_FOUND)

        # Récupération des responsables
        responsables = ResponsableBranch.objects.filter(branch=branch_exist, active=True)
        if not responsables.exists():
            return Response({'data': 'Aucun responsable actif'}, status=status.HTTP_404_NOT_FOUND)

        # Vérification des paiements existants
        respo_ids = responsables.values_list('id', flat=True)
        # if PaiementResponsable.objects.filter(seasson=session_obj.id, respoBranch__in=respo_ids).exists():
        #     return Response({'data': 'Paiements déjà effectués'}, status=status.HTTP_400_BAD_REQUEST)

        # Récupération du budget
        budget = Budget.objects.filter(seasson=session_obj.id, branch=branch_exist.nameBranch).first()
        if not budget:
            return Response({'data': 'Budget non trouvé'}, status=status.HTTP_404_NOT_FOUND)

        # Calcul des montants avec gestion décimale
        budget_prix = Decimal(budget.prix).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        
        total_retrait = RetreBudget.objects.filter(budget=budget.id)\
            .aggregate(total=Sum('retrer'))['total'] or Decimal('0.00')
        total_retrait = total_retrait.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        
        montant_disponible = (budget_prix - total_retrait).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)

        # Gestion des micro-erreurs d'arrondi
        if montant_disponible < Decimal('0.00'):
            if abs(montant_disponible) > Decimal('0.009'):
                return Response({'data': 'Budget insuffisant'}, status=status.HTTP_400_BAD_REQUEST)
            montant_disponible = Decimal('0.00')

        # Validation du montant disponible
        if montant_disponible <= Decimal('0.00'):
            return Response({'data': 'Aucun budget disponible'}, status=status.HTTP_400_BAD_REQUEST)

        # Traitement des paiements
        paiements = []
        retraits = []
        erreurs = []

        for responsable in responsables:
            try:
                # Calcul du montant avec arrondi
                pourcentage = Decimal(responsable.pourcentage).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
                montant_paye = (montant_disponible * (pourcentage))\
                    .quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)

                # Création du paiement
                paiement = PaiementResponsable.objects.create(
                    respoBranch=responsable,
                    prix=montant_paye,
                    date=timezone.now().date(),
                    seasson=session_obj
                )
                paiements.append(paiement)

                # Création du retrait
                retrait = RetreBudget.objects.create(
                    budget=budget,
                    retrer=montant_paye,
                    date=timezone.now().date(),
                    note=f'Paiement à {responsable.respo.nom}'
                )
                retraits.append(retrait)

            except Exception as e:
                erreurs.append(str(e))
                # Rollback en cas d'erreur
                for p in paiements:
                    p.delete()
                for r in retraits:
                    r.delete()
                return Response(
                    {'data': 'Erreur de traitement', 'errors': erreurs},
                    status=status.HTTP_400_BAD_REQUEST
                )

        return Response(
            {'data': 'Paiements effectués avec succès', 'montant_total': str(montant_disponible)},
            status=status.HTTP_200_OK
        )









from django.shortcuts import get_object_or_404

@api_view(['GET', 'POST'])
def responsableDetail(request):
    
    if request.method == 'GET':
        respo = Responsable.objects.all()
        serializerResp = ResponsableSerializer(respo, many=True)
        return Response(serializerResp.data)

    elif request.method == 'POST':
        serializer = ResponsableSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET', 'PUT', 'DELETE'])
def responsableDetails(request, pk):
    """
    Gère un responsable spécifique via son ID (GET, PUT, DELETE).
    """
    responsable = get_object_or_404(Responsable, pk=pk)

    if request.method == 'GET':
        serializer = ResponsableSerializer(responsable)
        return Response(serializer.data)

    elif request.method == 'PUT':
        serializer = ResponsableSerializer(responsable, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        responsable.delete()
        return Response({'message': 'Responsable supprimé avec succès'}, status=status.HTTP_204_NO_CONTENT)

     

@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def ajoutRetrait(request , session , branch):
     if request.method == 'POST':
          seasson=Seasson.objects.filter(name=session , branch=branch).first()
          if not seasson:
               return Response({'data':'No session trouver est Ouvert'})
          branch_Exsit=Branch.objects.filter(nameBranch=request.data.get('branch')).first()
          if not branch_Exsit:
                return Response({'data': 'Branch Not Found'}, status=status.HTTP_404_NOT_FOUND)

          budget=Budget.objects.filter(seasson=seasson.id , branch=branch_Exsit.nameBranch).first()
          if not budget:
               return Response({'data':'No Budget trouver OU Error Lors de Recuperation de Budget'}, status=status.HTTP_404_NOT_FOUND)
          
          retrer=RetreBudget.objects.filter(budget=budget.id).aggregate(Sum('retrer'))['retrer__sum'] or 0
        #   print(retrer)
          a=retrer+request.data.get('prix')
          print(budget.prix)
          print(a)
          if budget.prix - a <0:
               return Response({'data':'No Budget Suffissant'} , status=status.HTTP_404_NOT_FOUND)
          data= {
               'budget':budget.id,
               'retrer':request.data.get('prix'),
               'note':request.data.get('detail'),
               'branch':branch_Exsit.nameBranch,
               'date':timezone.now().date(),
          }
          serializerRetrait=RetreBudgetSerializer(data=data)
          if serializerRetrait.is_valid():
               serializerRetrait.save()
               return Response({'data':'Succes'})
          return Response({'data':'Error Lors De insertion se Retrait '}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def donnnePrixHeureMatiereAuProf(request):
    if request.method == 'POST':
        if not request.data.get('enseignant'):
            return Response({'data': 'Enseignant requis'}, status=status.HTTP_400_BAD_REQUEST)

        branch = Branch.objects.filter(nameBranch=request.data.get('branch')).first()
        if not branch:
            return Response({'data': 'Branch Not Found'}, status=status.HTTP_404_NOT_FOUND)
        
        verifyProf = Teacher.objects.filter(fullname=request.data.get('enseignant'),email=request.data.get('email')).first()
        if not verifyProf:
            return Response({'data': 'Enseignant inexistant'}, status=status.HTTP_404_NOT_FOUND)

        branch_prof_exs = TeacherBranch.objects.filter(branchName=branch.nameBranch, teacherId=verifyProf.id).first()
        if not branch_prof_exs:
            return Response({'data': 'Teacher Not Found in Branch'}, status=status.HTTP_404_NOT_FOUND)

        matieres = request.data.get('matieres', [])
        if not isinstance(matieres, list) or not matieres:
            return Response({'data': 'Liste des matières manquante ou invalide'}, status=status.HTTP_400_BAD_REQUEST)

        errors = []
        success = []

        for item in matieres:
            nom_matiere = item.get('matiere')
            niveau = item.get('niveau')
            prix = item.get('prix')

            if not (nom_matiere and niveau and prix):
                errors.append(f"Matière invalide : {item}")
                continue

            matiere = Matiere.objects.filter(nameOfMatiere=nom_matiere).first()
            level = Level.objects.filter(name=niveau).first()

            if not matiere or not level:
                errors.append(f"Matière ou niveau introuvable : {item}")
                continue

            exist = MatierePrixHeure.objects.filter(
                teacherBranch=branch_prof_exs.id,
                matiere=matiere.nameOfMatiere,
                level=level.name
            ).first()

            if exist:
                errors.append(f"Déjà existant : {nom_matiere} - {niveau}")
                continue

            data = {
                'matiere': matiere.nameOfMatiere,
                'teacherBranch': branch_prof_exs.id,
                'level': level.name,
                'prixHeure': prix
            }

            serializer = MatierePrixHeureSerializer(data=data)
            if serializer.is_valid():
                serializer.save()
                success.append(f"Ajouté : {nom_matiere} - {niveau}")
            else:
                errors.append({f"Erreur validation {nom_matiere}-{niveau}": serializer.errors})

        return Response({
            'success': success,
            'errors': errors
        }, status=status.HTTP_200_OK)

@api_view(['DELETE'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def deletePrixHeureMatiereAuProf(request , pk):
     if request.method =='DELETE':
          getTeacher=MatierePrixHeure.objects.filter(id=pk).first()
          if not getTeacher :
               return Response({'data': 'liaison entre enseigant et matiere nest pas trouver ou erreur lors de recherche '}, status=status.HTTP_400_BAD_REQUEST)
          getTeacher.delete()
          
          return Response({'data': 'Suppresion avec succes  '})

@api_view(['DELETE'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def deleteTeacherFixe(request , pk):
     if request.method =='DELETE':
          getTeacher=EnseignantFixe.objects.filter(id=pk).first()
          if not getTeacher :
               return Response({'data': '  enseigant     trouver ou erreur lors de recherche '}, status=status.HTTP_400_BAD_REQUEST)
          getTeacher.delete()
          
          return Response({'data': 'Suppresion avec succes  '})



          
               

@api_view(['PUT'])
def updateTeacherFixe(request):
     if request.method == 'PUT':
        if request.data.get('email') and request.data.get('enseigant') and  request.data.get('branch') and  request.data.get('id')  and request.data.get('prixFixe')  :  #and request.data.get('type')=='prix_fixe'
             ensg_exsit=Teacher.objects.filter(fullname=request.data.get('enseigant') , email= request.data.get('email')).first()
             if not ensg_exsit:
               return Response({'data': 'Enseignant n\'existe pas ou erreur lors de la recherche'}, status=status.HTTP_404_NOT_FOUND)
             branch_ex=Branch.objects.filter(nameBranch=request.data.get('branch')).first()
             if not branch_ex:
                    return Response({'data': 'Branch n\'existe pas ou erreur lors de la recherche'}, status=status.HTTP_404_NOT_FOUND)

                  
             eng_branch=TeacherBranch.objects.filter(teacherId=ensg_exsit.id , branchName=branch_ex.nameBranch).first()
             if not eng_branch:
                            return Response({'data': f'Enseignant n\'existe pas dans  Branch  {branch_ex.nameBranch} ou erreur lors de la recherche'}, status=status.HTTP_404_NOT_FOUND)
             ens_fixe_exist=EnseignantFixe.objects.filter(id=request.data.get('id') , teacherBranch=eng_branch.id).first()
             if not ens_fixe_exist:
                    return Response({'data': f'Enseignant  n\'existe pas    ou erreur lors de la recherche'}, status=status.HTTP_404_NOT_FOUND)
             ens_fixe_exist.prix=request.data.get('prixFixe') 
             ens_fixe_exist.save()
             return Response({'data':'Succes'})
             


                  

                  
             
             

          
     

@api_view(['PUT'])
def updatePrixHeureMatiereAuProf(request):
    if request.method == 'PUT':
        if request.data.get('email') and request.data.get('enseigant') and  request.data.get('branch') and  request.data.get('id') and request.data.get('matiere') and   request.data.get('prixHeure') and request.data.get('level')  :  # request.data.get('prixHeure') and  request.data.get('type')=='par_heure' and 
             ensg_exsit=Teacher.objects.filter(fullname=request.data.get('enseigant') , email= request.data.get('email')).first()
             if not ensg_exsit:
               return Response({'data': 'Enseignant n\'existe pas ou erreur lors de la recherche'}, status=status.HTTP_404_NOT_FOUND)
             
             branch_ex=Branch.objects.filter(nameBranch=request.data.get('branch') ).first()
             if not branch_ex:
                    return Response({'data': 'Branch n\'existe pas ou erreur lors de la recherche'}, status=status.HTTP_404_NOT_FOUND)

                  
             eng_branch=TeacherBranch.objects.filter(teacherId=ensg_exsit.id , branchName=branch_ex.nameBranch).first()
             if not eng_branch:
                    return Response({'data': f'Enseignant n\'existe pas dans  Branch  {branch_ex.nameBranch} ou erreur lors de la recherche'}, status=status.HTTP_404_NOT_FOUND)
             matiereExits=Matiere.objects.filter(nameOfMatiere=request.data.get('matiere') ).first()
             if not matiereExits:
                    return Response({'data': f'Matiere n\'existe pas dans  ou erreur lors de la recherche'}, status=status.HTTP_404_NOT_FOUND)
             level_exist=Level.objects.filter(name=request.data.get('level')).first()
             if not level_exist:
                    return Response({'data': f'Level n\'existe pas dans  ou erreur lors de la recherche'}, status=status.HTTP_404_NOT_FOUND)

            
             ens_fixe_exist=MatierePrixHeure.objects.filter(id=request.data.get('id') , teacherBranch=eng_branch.id , matiere=matiereExits.nameOfMatiere , level=level_exist.name).first()
             if not ens_fixe_exist:
                    return Response({'data': f'Enseignant  n\'existe pas    ou erreur lors de la recherche'}, status=status.HTTP_404_NOT_FOUND)
             ens_fixe_exist.prixHeure=request.data.get('prixHeure') 
             ens_fixe_exist.save()
             return Response({'data':'Succes'})
            
           
       
       

         
         


@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def donnnePrixFixeMatiereAuProf(request):
     if request.method == 'POST':
          branch=Branch.objects.filter(nameBranch=request.data.get('branch')).first()
          if not branch:
               return Response({'data':'Branch Not Found  '} ,status=status.HTTP_404_NOT_FOUND)
          verifyProf=Teacher.objects.filter(id=request.data.get('enseigant')).first()
          if not verifyProf:
               return Response({'data':'Enseignant Nexist pas OU une Error est Produit Lors de rechreche'}, status=status.HTTP_404_NOT_FOUND)
          branch_prof_exs=TeacherBranch.objects.filter(branchName=branch.nameBranch ,teacherId=verifyProf.id).first()
          if not branch_prof_exs:
               return Response({'data':'Teacher Not Found in Branch '} ,status=status.HTTP_404_NOT_FOUND)
        
          ensgExist=EnseignantFixe.objects.filter(teacherBranch=branch_prof_exs.id).first()
          if  ensgExist:
               return Response({'data': ' Enseigant Deja Exist'} , status=status.HTTP_404_NOT_FOUND)
          data = {
               'teacherBranch':branch_prof_exs.id,
               'prix':request.data.get('prixFixe')
          }
          serializer=EnseignantFixeSerializer(data=data)
          if serializer.is_valid():
               serializer.save()
               return Response({'data': 'Succes'})
          else:
               return Response({'data': '  Error Lors De insertion'} , status=status.HTTP_404_NOT_FOUND)

               



@api_view(['PUT'])
def donnnePrixFixeMatiereAuProfModifier(request):
    if request.method == 'PUT':
        # Vérifier si l'enseignant existe dans la base de données
        verifyProf = Teacher.objects.filter(fullname=request.data.get('name')).first()
        if not verifyProf:
            return Response({'data': 'Enseignant n\'existe pas'})
        
        # Vérifier si l'enseignant a déjà un prix fixe
        ensgExist = EnseignantFixe.objects.filter(enseigant=verifyProf.id).first()
        
        if ensgExist:
            # Si l'enseignant existe déjà, on met à jour son prix
            ensgExist.prix = request.data.get('prixFixe')  # Mettre à jour le prix
            ensgExist.save()  # Sauvegarder la mise à jour
            return Response({'data': 'Prix mis à jour avec succès'})
        else:
            # Si l'enseignant n'a pas encore de prix fixe, on l'ajoute
            return Response({'data': 'Nexist Pas'})
            

               

@api_view(['GET'])
def listEnseignantDonneSalirefixe(request):
     if request.method == 'GET':
          allTeacher=EnseignantFixe.objects.all()
          serializerList=EnseignantFixeListSerializer(allTeacher , many=True)
          return  Response(serializerList.data)     
     


@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def entrerSortieBranchDistincView(request, session , branch):
    if request.method == 'GET':
        seasson = Seasson.objects.filter(name=session , branch=branch).first()
        if not seasson:
            return Response({'data': 'No Session Ouvert'}, status=400)
        
        branches_data = (
            Budget.objects.filter(seasson=seasson , branch=branch)
            .values('branch__nameBranch', 'prix' , 'branch' ,'seasson' )  # Récupérer le budget tel quel
            .annotate(total_retrer=Sum('retrebudget__retrer'))  # Regrouper les retraits
        )
        print(branches_data)
        if branches_data:
            return Response({'data': list(branches_data)})
        else:
             return Response({'data':'No Budget Found From  Session'} , status=400)

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def entrerSortieBranchDetails(request , branch ,session):
    if request.method == 'GET':
        seasson = Seasson.objects.filter(name=session , branch=branch).first()
        print(seasson)
        if not seasson:
            return Response({'data': 'No Session Ouvert '}, status=400)
        
        paiements = Paiement.objects.filter(seasson=seasson.id , idInscrire__branch__nameBranch=branch)
        print(paiements)
        retraits = RetreBudget.objects.filter(budget__branch__nameBranch=branch ,budget__seasson=seasson)
        print(retraits)
        ajouteAuBudget=UpdateBudget.objects.filter(budget__seasson=seasson) 
        print(ajouteAuBudget)
        # Créer une liste finale pour afficher les données par jour
        details_par_jour = []

        # Récupérer toutes les dates uniques des paiements et retraits
        jours = set([p.date for p in paiements] + [r.date for r in retraits] + [a.date for a in ajouteAuBudget])
        jours = sorted(list(jours))  # Trier les jours

        # Itérer sur chaque jour
        for jour in jours:
            # Récupérer les paiements pour ce jour
            paiements_jour = paiements.filter(date=jour)
            retraits_jour = retraits.filter(date=jour)
            ajouteAuBudge_jours=ajouteAuBudget.filter(date=jour)

            # Calculer le total des paiements (totalEntre)
            total_entrer = paiements_jour.aggregate(total=Sum('prix'))['total'] or 0
            tatotal_ajoute=ajouteAuBudge_jours.aggregate(total=Sum('prix'))['total'] or 0
            totalEntrerJour=total_entrer+tatotal_ajoute
            # Calculer le total des retraits (totalSortie)
            total_sortir = retraits_jour.aggregate(total=Sum('retrer'))['total'] or 0

            details_par_jour.append({
                'date': jour,
                'totalEntre': totalEntrerJour,  # Total des paiements pour ce jour
                'totalSortie': total_sortir,  # Total des retraits pour ce jour
            })

        # Retourner la réponse en JSON via Response
        return Response({
            'data': details_par_jour
        })

        # branches_data = (
        #     Budget.objects.filter(seasson=seasson)
        #     .values('branch__nameBranch', 'prix')  # Récupérer le budget tel quel
        #     .annotate(total_retrer=Sum('retrebudget__retrer'))  # Regrouper les retraits
        # )

        # return Response({'data': list(branches_data)})


@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def DetailsEntrerSortieDansBranchJour(request , branch , date , session):
      if request.method == 'GET':
        paiements = Paiement.objects.filter(seasson__name=session,idInscrire__branch__nameBranch=branch , date=date)
        retraits = RetreBudget.objects.filter(budget__seasson__name=session,budget__branch__nameBranch=branch , date=date)
        updateBudget=UpdateBudget.objects.filter(budget__seasson__name=session ,budget__branch__nameBranch=branch ,date=date )
       
        # Calculer le total des paiements pour ce jour
        total_entrer = paiements.aggregate(total=Sum('prix'))['total'] or 0
        totalUpdateBudget=updateBudget.aggregate(total=Sum('prix'))['total'] or 0
        # Calculer le total des retraits pour ce jour
        total_sortir = retraits.aggregate(total=Sum('retrer'))['total'] or 0

        # Créer la liste des paiements pour ce jour
        liste_entrer = [
            {'prix': p.prix, 'date': p.date, 'etudiant': p.details if p.etudiant else 'N/A'}
            for p in paiements
        ]

        # Créer la liste des retraits pour ce jour
        liste_sortir = [
            {'budget': r.budget.seasson.name, 'retrait': r.retrer, 'note': r.note, 'date': r.date}
            for r in retraits
        ]
        liste_entrerUpdateBudget = [
            {'prix': u.prix, 'date': u.date, 'etudiant': u.note  }
            for u in updateBudget
        ]

        # Retourner la réponse avec les totaux et les détails
        return Response({
            # 'date': jour,
            'totalEntre': total_entrer+totalUpdateBudget,
            'totalSortie': total_sortir,
            'entrerDetails': liste_entrer+liste_entrerUpdateBudget,  # Détails des paiements (entrées)
            'sortirDetails': liste_sortir,  # Détails des retraits (sorties)
        })
           



@api_view(['GET'])
def getAllBranchView(request):
     if request.method == 'GET':
          allBranch=Branch.objects.all()
          serializerBranch=BranchSerializer(allBranch , many=True)
          return Response(serializerBranch.data)
@api_view(['GET'])
def verifyBranchEsxitOUPas(request, branch):
     if request.method == 'GET':
          branchEx=Branch.objects.filter(nameBranch=branch).first()
          if branchEx:
               return Response({'data':'exist'})
          else :
               return Response({'data':'nexist'})
               












@api_view(['GET'])
def  BudgetAllBranchDistincView(request):
     if request.method == 'GET':
          allPaiement=Paiement.objects.filter(seasson='S02')
          results=[]
          duplicate=set()
          for i in range(len(allPaiement)):
               if allPaiement[i].idInscrire.branch.nameBranch not in duplicate:
                    a= {
                        'branch':allPaiement[i].idInscrire.branch.nameBranch,
                        'budget':allPaiement[i].prix,
                        're':[
                             allPaiement[i].prix
                        ]
                    }
                    results.append(a)
                    duplicate.add((allPaiement[i].idInscrire.branch.nameBranch))
               else :
                    for entry in results:
                         if entry['branch'] == allPaiement[i].idInscrire.branch.nameBranch:
                              entry['budget']+=allPaiement[i].prix
                              entry['re'].append(allPaiement[i].prix)
          return Response({
                 'data':results
            })



     

from django.db.models import Count
@api_view(['GET'])
def getallEnseignantBranchDetails(request):
    if request.method == 'GET':
        allBranches = Branch.objects.all()
        results = []

        for branch in allBranches:
            # Récupération des IDs des enseignants pour cette branche
            allTeacherFromBra = TeacherBranch.objects.filter(branchName=branch.nameBranch).values_list('id', flat=True)
            
            # Comptage des enseignants ayant un paiement par heure et un prix fixe
            totalPayerParHeure = MatierePrixHeure.objects.filter(teacherBranch__in=allTeacherFromBra).count()
            totalPrixFixe = EnseignantFixe.objects.filter(teacherBranch__in=allTeacherFromBra).count()

            # Création du dictionnaire de résultat
            results.append({
                'branch': branch.nameBranch,
                'totalPayerParHeure': totalPayerParHeure,
                'totalPrixFixe': totalPrixFixe,
                
            })

        return Response({'data': results})


@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def enseignatDontSalaryfixe(request , branch):
     if request.method == 'GET':
          branch_axsit=Branch.objects.filter(nameBranch=branch).first()
          if not branch_axsit:
               return Response({'data':'Branch Not found '} ,status=status.HTTP_404_NOT_FOUND)
          teachetBranch=TeacherBranch.objects.filter(branchName=branch_axsit.nameBranch).values_list('id', flat=True)
          ensFixe=EnseignantFixe.objects.filter(teacherBranch__in=teachetBranch)
          results=[
               {
                    'teacher':ensFixe[i].teacherBranch.teacherId.fullname,
                    'email':ensFixe[i].teacherBranch.teacherId.email,
                    'id':ensFixe[i].id,
                    'prixFixe':ensFixe[i].prix
               }
               for i in range(len(ensFixe))


          ]
          
          return Response({
               'data':results
          })
     
@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def enseignatDontSalaryParHeure(request , branch):
     if request.method == 'GET':
          branch_exsit=Branch.objects.filter(nameBranch=branch).first()
          if not branch_exsit:
                return Response({'data':'Branch Not found '} ,status=status.HTTP_404_NOT_FOUND)
       
               
          teachetBranch=TeacherBranch.objects.filter(branchName=branch_exsit.nameBranch).values_list('id', flat=True)
          ensHeure=MatierePrixHeure.objects.filter(teacherBranch__in=teachetBranch)
          results=[
               {
                    'teacher':ensHeure[i].teacherBranch.teacherId.fullname,
                    'email':ensHeure[i].teacherBranch.teacherId.email,
                    'id':ensHeure[i].id,
                    'prixHeure':ensHeure[i].prixHeure,
                    'matiere':ensHeure[i].matiere.nameOfMatiere,
                    'level':ensHeure[i].level.name,
               }
               for i in range(len(ensHeure))


          ]
          return Response({
               'data':results
          })
               


@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def getResponsableFromBranchView(request , branch):
     if request.method == 'GET':
          branch_exsit=Branch.objects.filter(nameBranch=branch).first()
          if not branch_exsit:
               return Response({'data':'Branch Not Found '}, status=status.HTTP_404_NOT_FOUND)
          getallResponable=ResponsableBranch.objects.filter(branch=branch_exsit.nameBranch , active=True ).all() 
          print(getallResponable)
                  #   responsable=Responsable.objects.filter(id__in=getallResponable)
          serializersResp=ResponsableBranchDeatilsSerializer(getallResponable, many=True)
          return Response(serializersResp.data)

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Sum
from .models import Branch, Responsable, ResponsableBranch
from .serializers import ResponsableSerializer, ResponsableBranchSerializer

@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def creeResponableauBranchView(request): 
    if request.method == 'POST':
        nom = request.data.get('nom')
        branch_name = request.data.get('branch')
        pourcentage = request.data.get('pourcentage')
        phone = request.data.get('phone')

        if not (nom and branch_name and pourcentage):
            return Response({'data': 'Missing data'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            pourcentage = float(pourcentage)
        except ValueError:
            return Response({'data': 'Pourcentage invalide'}, status=status.HTTP_400_BAD_REQUEST)

        # Vérifie si la branche existe
        branch_exist = Branch.objects.filter(nameBranch=branch_name).first()
        if not branch_exist:
            return Response({'data': 'Branch Not Found'}, status=status.HTTP_404_NOT_FOUND)

        # Vérifie si le responsable existe déjà
        repo_exist = Responsable.objects.filter(nom=nom).first()
        if repo_exist:
            return Response({'data': 'Déjà existant'}, status=status.HTTP_400_BAD_REQUEST)

        # Calcul du total déjà existant
        total_pourcentage = ResponsableBranch.objects.filter(
        branch=branch_exist , active=True
          ).aggregate(total=Sum('pourcentage'))['total'] or 0

        if (total_pourcentage + pourcentage) > 1:
          return Response(
            {'data': 'Le total des pourcentages ne peut pas dépasser 100%'}, 
            status=status.HTTP_400_BAD_REQUEST
        )

        # Création du responsable
        serializer_respo = ResponsableSerializer(data={'nom': nom, 'phone': phone})
        if serializer_respo.is_valid():
            instance_respo = serializer_respo.save()

            data_branch = {
                'respo': instance_respo.id,
                'branch': branch_exist.nameBranch,
                'pourcentage': pourcentage,
                'active': True
            }

            serializer_respo_branch = ResponsableBranchSerializer(data=data_branch)
            if serializer_respo_branch.is_valid():
                serializer_respo_branch.save()
                return Response({'data': 'Succès'}, status=status.HTTP_201_CREATED)
            else:
                instance_respo.delete()  # rollback
                return Response(serializer_respo_branch.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response(serializer_respo.errors, status=status.HTTP_400_BAD_REQUEST)



        #   getallResponable=ResponsableBranch.objects.filter(branch=branch_exsit.nameBranch).values_list('respo', flat=True)
        #   responsable=Responsable.objects.filter(id__in=getallResponable)
        #   serializersResp=ResponsableSerializer(responsable, many=True)
        #   return Response(serializersResp.data)


from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from decimal import Decimal
from django.db.models import Sum

@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def ajouterResponsableFromBranchView(request):
    branch_name = request.data.get('branch')
    nom = request.data.get('nom')
    pourcentage = request.data.get('pourcentage')

    if not (branch_name and nom and pourcentage):
        return Response({'data': 'Données incomplètes'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        pourcentage = (float(pourcentage))
    except:
        return Response({'data': 'Pourcentage invalide'}, status=status.HTTP_400_BAD_REQUEST)

    # Vérifier branche
    branch = Branch.objects.filter(nameBranch=branch_name).first()
    if not branch:
        return Response({'data': 'Branch Not Found'}, status=status.HTTP_404_NOT_FOUND)

    # Vérifier responsable
    responsable = Responsable.objects.filter(nom=nom).first()
    if not responsable:
        return Response({'data': 'Responsable Not Exist'}, status=status.HTTP_404_NOT_FOUND)

    # Vérifier si déjà associé à cette branche
    if ResponsableBranch.objects.filter(respo=responsable.id, branch=branch.nameBranch).exists():
        return Response({'data': 'Responsable déjà existant dans cette branche'}, status=status.HTTP_400_BAD_REQUEST)

    # Calcul du total actuel
    total = ResponsableBranch.objects.filter(branch=branch.nameBranch , active=True).aggregate(
        total=Sum('pourcentage')
    )['total'] or 0

    if total + pourcentage >1:
        return Response({'data': 'Le total des pourcentages dépasse 100%'}, status=status.HTTP_400_BAD_REQUEST)

    # Création du lien
    dataBranch = {
        'respo': responsable.id,
        'branch': branch.nameBranch,
        'pourcentage': pourcentage,
        'active': True
    }

    serializer = ResponsableBranchSerializer(data=dataBranch)
    if serializer.is_valid():
        serializer.save()
        return Response({'data': 'Succès'})
    else:
        return Response({'errors': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

          

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from decimal import Decimal
from django.db.models import Sum

@api_view(['PUT'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def modifierPourcentageResponsableFromBranchView(request):
    branch_name = request.data.get('branch')
    new_nom = request.data.get('nom')  # le nouveau nom
    id_respo_branch = request.data.get('id')
    pourcentage = request.data.get('pourcentage')

    if not (branch_name and new_nom and id_respo_branch and pourcentage):
        return Response({'data': 'Données incomplètes'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        new_pourcentage = (float(pourcentage))
    except Exception:
        return Response({'data': 'Pourcentage invalide'}, status=status.HTTP_400_BAD_REQUEST)

    # Vérifier que la branche existe
    branch = Branch.objects.filter(nameBranch=branch_name).first()
    if not branch:
        return Response({'data': 'Branche introuvable'}, status=status.HTTP_404_NOT_FOUND)

    # Chercher l'association ResponsableBranch
    resp_branch = ResponsableBranch.objects.filter(
        id=id_respo_branch,
        branch=branch.nameBranch
    ).first()
    if not resp_branch:
        return Response({'data': 'Association Responsable-Branch non trouvée'}, status=status.HTTP_404_NOT_FOUND)

    # Récupérer le responsable lié
    responsable = resp_branch.respo

    # Vérifier si un autre responsable a déjà ce nom
    if Responsable.objects.exclude(id=responsable.id).filter(nom=new_nom).exists():
        return Response({'data': 'Ce nom est déjà utilisé par un autre responsable'}, status=status.HTTP_400_BAD_REQUEST)

    # Vérifier la somme totale de pourcentage
    total_others = ResponsableBranch.objects.filter(
        branch=branch.nameBranch , active=True
    ).exclude(id=resp_branch.id).aggregate(
        total=Sum('pourcentage')
    )['total'] or 0

    if total_others + new_pourcentage > 1:
        return Response({'data': 'Le total des pourcentages dépasse 100%'}, status=status.HTTP_400_BAD_REQUEST)

    # Mise à jour du nom et pourcentage
    responsable.nom = new_nom
    responsable.save()

    resp_branch.pourcentage = new_pourcentage
    resp_branch.save()

    return Response({'data': 'Responsable mis à jour avec succès'})






@api_view(['DELETE'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def desactiverResponsableInBranch(request , pk):
     if request.method == 'DELETE':
               
               
                exsitInBranch=ResponsableBranch.objects.filter(id=pk).first()
                if not exsitInBranch:
                        return Response({'data':'Responable Not Found'}, status=status.HTTP_404_NOT_FOUND)
                exsitInBranch.active=False
                exsitInBranch.delete()
                return Response({'data':'  Deleted '})







from django.db.models import Sum
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def connaissanceBudgetRespoView(request, branch, session):
    if request.method == 'GET':
        # Vérification de la session
        session_obj = Seasson.objects.filter(name=session).first()
        if not session_obj: 
            return Response({'data': 'Session non trouvée'}, status=status.HTTP_404_NOT_FOUND)

        # Vérification de la branche
        branch_exist = Branch.objects.filter(nameBranch=branch).first()
        if not branch_exist:
            return Response({'data': 'Branche non trouvée'}, status=status.HTTP_404_NOT_FOUND)

        # Récupération des responsables actifs de la branche
        responsables_branch = ResponsableBranch.objects.filter(branch=branch_exist, active=True)
        if not responsables_branch.exists():
            return Response({'data': 'Aucun responsable actif trouvé dans cette branche'}, status=status.HTTP_404_NOT_FOUND)

        # Vérification du budget de la branche
        budget_branch = Budget.objects.filter(seasson=session_obj.id, branch=branch_exist).first()
        if not budget_branch:
            return Response({'data': 'Aucun budget trouvé'}, status=status.HTTP_404_NOT_FOUND)

        # Calcul du total des retraits du budget
        total_retrait = RetreBudget.objects.filter(budget=budget_branch.id).aggregate(Sum('retrer'))['retrer__sum'] or 0
        print(total_retrait)
        montant_restant = float(budget_branch.prix) - float(total_retrait)
        print(montant_restant)

        # Construction de la réponse
        data = {
            'branch': branch_exist.nameBranch,
            'budget': budget_branch.prix,
            'retrer': total_retrait,
            'rest': montant_restant,
            'repos': [
                {
                    'nom': responsable.respo.nom,
                    'pourcentage': responsable.pourcentage,
                    'prix': montant_restant*responsable.pourcentage
                }
                for responsable in responsables_branch
            ]
        }

        return Response(data, status=status.HTTP_200_OK)

               
          
          

               






from django.db.models import Sum
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.utils.timezone import now
from .serializers import PayerProfFixeSerializer, RetreBudgetSerializer
from .models import Teacher, Branch, TeacherBranch, ResultsEnseignantPayes, AbscenceTeacher, MatierePrixHeure, Budget, RetreBudget

@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def testPaiementHeure(request , branch , teacher, session):
    
    if branch and teacher :
         

        debut = request.data.get('debut')
        fin = request.data.get('fin')

        if debut and fin:
            try:
                debut = datetime.strptime(debut, "%Y-%m-%d").date()
                fin = datetime.strptime(fin, "%Y-%m-%d").date()
            except ValueError:
                return Response({'data': 'Format de date invalide'}, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({'data': 'Les dates de début et de fin sont obligatoires.'}, status=status.HTTP_400_BAD_REQUEST)


        # Vérifier l'existence du professeur
        teacher = Teacher.objects.filter(fullname=teacher).first()
        if not teacher:
            return Response({'data': 'Teacher not found'}, status=status.HTTP_404_NOT_FOUND)

        # Vérifier l'existence de la branche
        branch_obj = Branch.objects.filter(nameBranch=branch).first()
        if not branch_obj:
            return Response({'data': 'Branch not found'}, status=status.HTTP_404_NOT_FOUND)
        session_exs=Seasson.objects.filter(name=session).first()
        if not session_exs:
                return Response({'data': 'Session not found'}, status=status.HTTP_404_NOT_FOUND)

        # Vérifier si le professeur appartient à cette branche
        teacher_branch = TeacherBranch.objects.filter(
            branchName=branch_obj.nameBranch, teacherId=teacher.id
        ).first()

        if not teacher_branch:
            return Response({'data': 'Teacher not found in Branch'}, status=status.HTTP_404_NOT_FOUND)

    
        last_payment = ResultsEnseignantPayes.objects.filter(
            teacherBranch=teacher_branch, seasson=session_exs.id
        ).order_by('-date').first()
 
        if last_payment:
            datePayer = last_payment.date
            if datePayer < debut :
                findHoursFromTeacher = AbscenceTeacher.objects.filter(
                teacher=teacher, seasson=session_exs.id, jours__gte=debut,  jours__lte=fin,branch=branch_obj.nameBranch
            ).select_related('matiere', 'level', 'teacher')
            elif datePayer >= debut:
                    return Response({'data': f'Date  que tu veut Payer est Deja Payer  {debut}'}, status=status.HTTP_404_NOT_FOUND)

                 
        else:
            findHoursFromTeacher = AbscenceTeacher.objects.filter(
                teacher=teacher, seasson=session_exs.id, branch=branch_obj.nameBranch , jours__gte=request.data.get('debut') , jours__lte=request.data.get('fin')
            ).select_related('matiere', 'level', 'teacher')

        # Récupérer les prix des heures du professeur
        nbreHeureMatiereD = MatierePrixHeure.objects.filter(teacherBranch=teacher_branch)
        totalPrix = 0
        details = []

        for absence in findHoursFromTeacher:
            for matiere_prix in nbreHeureMatiereD:
                if (matiere_prix.matiere.nameOfMatiere == absence.matiere.nameOfMatiere and
                    matiere_prix.level.name == absence.level.name):

                    # Vérifier si la matière existe déjà dans details
                    details_exist = next(
                        (d for d in details
                        if d['matiere'] == absence.matiere.nameOfMatiere and
                        d['level'] == absence.level.name and
                        d['prixHeure'] == matiere_prix.prixHeure),
                        None
                    )

                    if details_exist:
                        details_exist['nbreHeure'] += absence.hours
                    else:
                        details.append({
                            'matiere': absence.matiere.nameOfMatiere,
                            'level': absence.level.name,
                            'nbreHeure': absence.hours,
                            'prixHeure': matiere_prix.prixHeure
                        })

        # Calcul du totalPrix
        totalPrix = sum(d['nbreHeure'] * d['prixHeure'] for d in details)

        # Vérifier si le professeur a des heures à payer
        if totalPrix == 0:
            return Response({'data': 'Aucune heure trouvée, paiement non effectué.'}, status=status.HTTP_400_BAD_REQUEST)

        # Vérifier le budget disponible
        budget = Budget.objects.filter(seasson=session_exs.id, branch=branch_obj.nameBranch).first()
        if not budget:
            return Response({'data': 'Budget not found'}, status=status.HTTP_404_NOT_FOUND)

        retrer_total = RetreBudget.objects.filter(budget=budget.id).aggregate(total=Sum('retrer'))['total'] or 0

        # Vérifier si le budget est suffisant
        if budget.prix < (retrer_total + totalPrix):
            return Response({'data': 'Budget insuffisant pour effectuer ce paiement'}, status=status.HTTP_400_BAD_REQUEST)

        # Génération des données pour le paiement
        note = f"Payer le professeur {teacher.fullname}"
        payment_data = {
            'teacherBranch': teacher_branch.id,
            'seasson': session_exs.id,
            'date': fin,
            'prix': totalPrix,
            'date_debut': debut,
            'date_fin': fin
        }

        serializerPayer = PayerProfFixeSerializer(data=payment_data)
        if serializerPayer.is_valid():
            payment_instance = serializerPayer.save()

            # Ajouter une ligne de retrait du budget
            retrer_data = {
                'budget': budget.id,
                'retrer': payment_instance.prix,
                'date': now().date(),
                'note': note
            }

            serializer_retrer_budget = RetreBudgetSerializer(data=retrer_data)
            if serializer_retrer_budget.is_valid():
                serializer_retrer_budget.save()
                return Response({'data': 'Paiement effectué avec succès'}, status=status.HTTP_200_OK)
            else:
                payment_instance.delete()
                return Response({'data': 'Erreur lors du paiement du professeur'}, status=status.HTTP_400_BAD_REQUEST)

        return Response({'data': serializerPayer.errors}, status=status.HTTP_400_BAD_REQUEST)




from datetime import datetime

@api_view(['GET'])
def testPaiementProfFixe(request , branch , teacher , session):
    
    if branch and teacher:

        # Vérifier l'existence du professeur
        
        teacher = Teacher.objects.filter(fullname=teacher).first()
        if not teacher:
            return Response({'data': 'Teacher not found'}, status=status.HTTP_404_NOT_FOUND)

        # Vérifier l'existence de la branche
        # branch = request.data.get('branch')  # Prendre la branche depuis la requête
        branch_obj = Branch.objects.filter(nameBranch=branch).first()
        if not branch_obj:
            return Response({'data': 'Branch not found'}, status=status.HTTP_404_NOT_FOUND)

        # Vérifier si le professeur appartient à cette branche
        teacher_branch = TeacherBranch.objects.filter(branchName=branch_obj.nameBranch, teacherId=teacher.id).first()
        if not teacher_branch:
            return Response({'data': 'Teacher not found in Branch'}, status=status.HTTP_404_NOT_FOUND)

        # Vérifier si c'est un professeur fixe
        ensgf = EnseignantFixe.objects.filter(teacherBranch=teacher_branch.id).first()
        if not ensgf:
            return Response({'data': 'EnseignantFixe not found for this teacher'}, status=status.HTTP_404_NOT_FOUND)
        seasson = Seasson.objects.filter(name=session).first()
        if not seasson:
            return Response({'data': 'Session not found for this teacher'}, status=status.HTTP_404_NOT_FOUND)

        # Calculer le mois et l'année actuels
        current_month = now().month
        current_year = now().year
        month_year = f"{current_year}-{current_month:02d}"  # Format : "2025-03"

        # Vérifier si le professeur a déjà été payé pour ce mois
        already_paid = ResultsEnseignantPayes.objects.filter(
            teacherBranch=teacher_branch.id, date__year=current_year, date__month=current_month , seasson=seasson.id
        ).exists()

        if already_paid:
            return Response({'data': f'Teacher has already been paid for {month_year}'}, status=status.HTTP_400_BAD_REQUEST)

        
        budget = Budget.objects.filter(seasson=seasson.id   , branch=branch_obj.nameBranch).first()
        if not budget:
            return Response({'data': f'No budget found for season {seasson.name}'}, status=status.HTTP_400_BAD_REQUEST)

        # Calculer le total des retraits de ce budget
        retrer_total = RetreBudget.objects.filter(budget=budget.id).aggregate(total=Sum('retrer'))['total'] or 0
        new_total = retrer_total + ensgf.prix

        if budget.prix >= new_total:  # Vérification du budget disponible
            # Créer le paiement du professeur
            payment_data = {
                'teacherBranch': teacher_branch.id,
                'seasson': seasson.id,  # Vous pouvez aussi mettre le mois ici si vous ne l’utilisez pas
                'prix': ensgf.prix,
                'date': now().date()  # Date du jour
            }

            serializer_payer_prof = PayerProfFixeSerializer(data=payment_data)
            if serializer_payer_prof.is_valid():
                payment_instance = serializer_payer_prof.save()

                # Ajouter une ligne de retrait du budget
                note = f"Payer le professeur {teacher.fullname} pour le mois {month_year}"
                retrer_data = {
                    'budget': budget.id,  # Correction: utiliser l'ID du budget
                    'retrer': payment_instance.prix,
                    'date': now().date(),
                    'note': note
                }

                serializer_retrer_budget = RetreBudgetSerializer(data=retrer_data)
                if serializer_retrer_budget.is_valid():
                    serializer_retrer_budget.save()
                    return Response({'data': 'Paiement effectué avec succès'}, status=status.HTTP_200_OK)
                else:
                    payment_instance.delete()
                    return Response({'data': 'Erreur lors du paiement du professeur'}, status=status.HTTP_400_BAD_REQUEST)
            return Response(serializer_payer_prof.errors, status=status.HTTP_400_BAD_REQUEST)

        return Response({'data': 'Budget insuffisant pour payer le professeur'}, status=status.HTTP_400_BAD_REQUEST)

     



# @api_view(['GET'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated])
# def testHeureProfPlusPaiement(request, branch, name, seosson):
#     teacher = Teacher.objects.filter(fullname=name).first()
#     if not teacher:
#         return Response({'data': 'Teacher not found'}, status=status.HTTP_404_NOT_FOUND)

#     branch_obj = Branch.objects.filter(nameBranch=branch).first()
#     if not branch_obj:
#         return Response({'data': 'Branch not found'}, status=status.HTTP_404_NOT_FOUND)

#     teacher_branch = TeacherBranch.objects.filter(
#         branchName=branch_obj.nameBranch, teacherId=teacher.id
#     ).first()
#     if not teacher_branch:
#         return Response({'data': 'Teacher not found in Branch'}, status=status.HTTP_404_NOT_FOUND)

#     seasson = Seasson.objects.filter(name=seosson).first()
#     if not seasson:
#         return Response({'data': 'Session not found '}, status=status.HTTP_404_NOT_FOUND)

#     # Récupérer le dernier paiement
#     last_payment = ResultsEnseignantPayes.objects.filter(
#         teacherBranch=teacher_branch.id, seasson=seasson.id
#     ).order_by('-date').first()

#     last_payment_date = last_payment.date if last_payment else None

#     def calculer_heures(absences):
#         details = []
#         nbreHeureMatiereD = MatierePrixHeure.objects.filter(teacherBranch=teacher_branch.id)
        
#         for absence in absences:
#             for matiere_prix in nbreHeureMatiereD:
#                 if (matiere_prix.matiere.nameOfMatiere == absence.matiere.nameOfMatiere and
#                         matiere_prix.level.name == absence.level.name):

#                     details_exist = next(
#                         (d for d in details
#                          if d['matiere'] == absence.matiere.nameOfMatiere and
#                          d['level'] == absence.level.name and
#                          d['prixHeure'] == matiere_prix.prixHeure),
#                         None
#                     )

#                     if details_exist:
#                         details_exist['nbreHeure'] += absence.hours
#                         details_exist['totalPrix'] += absence.hours * matiere_prix.prixHeure
#                     else:
#                         details.append({
#                             'matiere': absence.matiere.nameOfMatiere,
#                             'level': absence.level.name,
#                             'nbreHeure': absence.hours,
#                             'prixHeure': matiere_prix.prixHeure,
#                             'totalPrix': absence.hours * matiere_prix.prixHeure
#                         })

#         totalPrix = sum(d['totalPrix'] for d in details)
#         return details, totalPrix

#     # Récupérer les absences en une seule requête
#     filtres = {
#         "teacher": teacher.id,
#         "branch": branch_obj.nameBranch,
#         "seasson": seasson.id
#     }
    
#     absences = AbscenceTeacher.objects.filter(**filtres)
#     print(absences)
#     # Séparer les heures déjà payées et celles en attente
#     if last_payment_date:
#         absences_deja_paye = absences.filter(jours__lte=last_payment_date)
#         absences_pas_encore_paye = absences.filter(jours__gt=last_payment_date)
#         print(absences_pas_encore_paye)
#     else:
#         absences_deja_paye = []
#         absences_pas_encore_paye = absences

#     detailsHoursDejaPaye, totalPrixDejaPaye = calculer_heures(absences_deja_paye)
#     detailsHoursPasEncorePaye, totalPrixPasEncorePaye = calculer_heures(absences_pas_encore_paye)

#     totalPrixGlobal = totalPrixDejaPaye + totalPrixPasEncorePaye

#     return Response({
#         'data': {
#             'teacher': teacher.fullname,
#             'totalPrixGlobal': totalPrixGlobal,
#             'totalPrixDejaPaye': totalPrixDejaPaye,
#             'totalPrixPasEncorePaye': totalPrixPasEncorePaye,
#             'detailsHoursDejaPaye': detailsHoursDejaPaye,
#             'detailsHoursPasEncorePaye': detailsHoursPasEncorePaye,
#             'dateDernierPaiement': last_payment_date.strftime('%Y-%m-%d') if last_payment_date else None
#         }
#     }, status=status.HTTP_200_OK)


import json

# @api_view(['GET'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated])
# def testHeureProfPlusPaiement(request, branch, name, seosson):
#     # Récupération des objets de base
#     teacher = Teacher.objects.filter(fullname=name).first()
#     if not teacher:
#         return Response({'error': 'Enseignant non trouvé'}, status=status.HTTP_404_NOT_FOUND)

#     branch_obj = Branch.objects.filter(nameBranch=branch).first()
#     if not branch_obj:
#         return Response({'error': 'Filiale non trouvée'}, status=status.HTTP_404_NOT_FOUND)

#     teacher_branch = TeacherBranch.objects.filter(
#         branchName=branch_obj.nameBranch, 
#         teacherId=teacher.id
#     ).first()
#     if not teacher_branch:
#         return Response({'error': 'Enseignant non trouvé dans cette filiale'}, status=status.HTTP_404_NOT_FOUND)

#     seasson = Seasson.objects.filter(name=seosson).first()
#     if not seasson:
#         return Response({'error': 'Session non trouvée'}, status=status.HTTP_404_NOT_FOUND)

#     # Récupération de l'historique complet des paiements
#     payment_history = ResultsEnseignantPayes.objects.filter(
#         teacherBranch=teacher_branch.id,
#         seasson=seasson.id
#     ).order_by('-date')

#     # Calcul des heures travaillées et non payées
#     def calculate_hours_and_payments(absences_qs, payment_period=None):
#         matiere_prix_qs = MatierePrixHeure.objects.filter(teacherBranch=teacher_branch.id)
#         details = []
        
#         for absence in absences_qs:
#             matiere_prix = matiere_prix_qs.filter(
#                 matiere=absence.matiere,
#                 level=absence.level
#             ).first()
            
#             if matiere_prix:
#                 detail = next(
#                     (d for d in details if 
#                      d['matiere'] == absence.matiere.nameOfMatiere and
#                      d['level'] == absence.level.name),
#                     None
#                 )
                
#                 if detail:
#                     detail['hours'] += absence.hours
#                     detail['amount'] += absence.hours * matiere_prix.prixHeure
#                 else:
#                     details.append({
#                         'matiere': absence.matiere.nameOfMatiere,
#                         'level': absence.level.name,
#                         'hours': absence.hours,
#                         'hourly_rate': matiere_prix.prixHeure,
#                         'amount': absence.hours * matiere_prix.prixHeure
#                     })
        
#         total_amount = sum(d['amount'] for d in details)
        
#         if payment_period:
#             for d in details:
#                 d['period_start'] = payment_period['start']
#                 d['period_end'] = payment_period['end']
        
#         return {
#             'details': details,
#             'total_amount': total_amount
#         }

#     # Toutes les absences pour cette session
#     all_absences = AbscenceTeacher.objects.filter(
#         teacher=teacher.id,
#         branch=branch_obj.nameBranch,
#         seasson=seasson.id
#     ).order_by('jours')

#     # Préparation de la réponse
#     response_data = {
#         'teacher': teacher.fullname,
#         'branch': branch_obj.nameBranch,
#         'seasson': seasson.name,
#         'total_earned': 0,
#         'total_paid': 0,
#         'balance_due': 0,
#         'payment_history': [],
#         'unpaid_periods': []
#     }

#     # Traitement des paiements existants
#     last_payment_end = None
#     for payment in payment_history:
#         paid_absences = all_absences.filter(
#             jours__gte=payment.date_debut,
#             jours__lte=payment.date_fin
#         )
        
#         calculation = calculate_hours_and_payments(
#             paid_absences,
#             {'start': payment.date_debut, 'end': payment.date_fin}
#         )
        
#         response_data['payment_history'].append({
#             'payment_date': payment.date,
#             'amount': payment.prix,
#             'period_start': payment.date_debut,
#             'period_end': payment.date_fin,
#             'details': calculation['details'],
#             'calculated_amount': calculation['total_amount'],
#             'payment_id': payment.id
#         })
        
#         response_data['total_paid'] += payment.prix
#         last_payment_end = max(last_payment_end, payment.date_fin) if last_payment_end else payment.date_fin

#     # Calcul des périodes non payées
#     if last_payment_end:
#         unpaid_absences = all_absences.filter(jours__gt=last_payment_end)
#     else:
#         unpaid_absences = all_absences

#     if unpaid_absences.exists():
#         first_unpaid_date = unpaid_absences.earliest('jours').jours
#         last_unpaid_date = unpaid_absences.latest('jours').jours
        
#         unpaid_calculation = calculate_hours_and_payments(unpaid_absences, {
#             'start': first_unpaid_date,
#             'end': last_unpaid_date
#         })
        
#         response_data['unpaid_periods'].append({
#             'period_start': first_unpaid_date,
#             'period_end': last_unpaid_date,
#             'details': unpaid_calculation['details'],
#             'amount_due': unpaid_calculation['total_amount']
#         })
        
#         response_data['balance_due'] = unpaid_calculation['total_amount']

#     response_data['total_earned'] = response_data['total_paid'] + response_data['balance_due']
#     print(response_data['total_earned'])

#     return Response({'data': response_data}, status=status.HTTP_200_OK)



@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def testHeureProfPlusPaiement(request, branch, name, seosson):
    # Récupération des objets de base
    teacher = Teacher.objects.filter(fullname=name).first()
    if not teacher:
        return Response({'error': 'Enseignant non trouvé'}, status=status.HTTP_404_NOT_FOUND)

    branch_obj = Branch.objects.filter(nameBranch=branch).first()
    if not branch_obj:
        return Response({'error': 'Filiale non trouvée'}, status=status.HTTP_404_NOT_FOUND)

    teacher_branch = TeacherBranch.objects.filter(
        branchName=branch_obj.nameBranch, 
        teacherId=teacher.id
    ).first()
    if not teacher_branch:
        return Response({'error': 'Enseignant non trouvé dans cette filiale'}, status=status.HTTP_404_NOT_FOUND)

    seasson = Seasson.objects.filter(name=seosson).first()
    if not seasson:
        return Response({'error': 'Session non trouvée'}, status=status.HTTP_404_NOT_FOUND)

    # Récupération de l'historique complet des paiements
    payment_history = ResultsEnseignantPayes.objects.filter(
        teacherBranch=teacher_branch.id,
        seasson=seasson.id
    ).order_by('-date')

    # Calcul des heures travaillées et non payées
    def calculate_hours_and_payments(absences_qs, payment_period=None):
        matiere_prix_qs = MatierePrixHeure.objects.filter(teacherBranch=teacher_branch.id)
        details = []
        
        for absence in absences_qs:
            matiere_prix = matiere_prix_qs.filter(
                matiere=absence.matiere,
                level=absence.level
            ).first()
            
            if matiere_prix:
                detail = next(
                    (d for d in details if 
                     d['matiere'] == absence.matiere.nameOfMatiere and
                     d['level'] == absence.level.name),
                    None
                )
                
                if detail:
                    detail['hours'] += absence.hours
                    detail['amount'] += absence.hours * matiere_prix.prixHeure
                else:
                    details.append({
                        'matiere': absence.matiere.nameOfMatiere,
                        'level': absence.level.name,
                        'hours': absence.hours,
                        'hourly_rate': matiere_prix.prixHeure,
                        'amount': absence.hours * matiere_prix.prixHeure
                    })
        
        total_amount = sum(d['amount'] for d in details)
        
        if payment_period:
            for d in details:
                d['period_start'] = payment_period['start']
                d['period_end'] = payment_period['end']
        
        return {
            'details': details,
            'total_amount': total_amount
        }

    # Toutes les absences pour cette session
    all_absences = AbscenceTeacher.objects.filter(
        teacher=teacher.id,
        branch=branch_obj.nameBranch,
        seasson=seasson.id
    ).select_related('matiere', 'level').order_by('jours')

    # Préparation de la réponse
    response_data = {
        'teacher': teacher.fullname,
        'branch': branch_obj.nameBranch,
        'seasson': seasson.name,
        'total_earned': 0,
        'total_paid': 0,
        'balance_due': 0,
        'payment_history': [],
        'unpaid_periods': []
    }

    # Traitement des paiements existants
    last_payment_end = None
    for payment in payment_history:
        paid_absences = all_absences.filter(
            jours__range=(payment.date_debut, payment.date_fin)
        )
        
        calculation = calculate_hours_and_payments(
            paid_absences,
            {'start': payment.date_debut, 'end': payment.date_fin}
        )
        
        response_data['payment_history'].append({
            'payment_date': payment.date,
            'amount': payment.prix,
            'period_start': payment.date_debut,
            'period_end': payment.date_fin,
            'details': calculation['details'],
            'calculated_amount': calculation['total_amount'],
            'payment_id': payment.id
        })
        
        response_data['total_paid'] += payment.prix
        last_payment_end = max(last_payment_end, payment.date_fin) if last_payment_end else payment.date_fin

    # Calcul des périodes non payées
    if last_payment_end:
        unpaid_absences = all_absences.filter(jours__gt=last_payment_end)
    else:
        unpaid_absences = all_absences

    if unpaid_absences.exists():
        first_unpaid_date = unpaid_absences.earliest('jours').jours
        last_unpaid_date = unpaid_absences.latest('jours').jours
        
        unpaid_calculation = calculate_hours_and_payments(unpaid_absences, {
            'start': first_unpaid_date,
            'end': last_unpaid_date
        })
        
        response_data['unpaid_periods'].append({
            'period_start': first_unpaid_date,
            'period_end': last_unpaid_date,
            'details': unpaid_calculation['details'],
            'amount_due': unpaid_calculation['total_amount']
        })
        
        response_data['balance_due'] = unpaid_calculation['total_amount']

    response_data['total_earned'] = response_data['total_paid'] + response_data['balance_due']

    return Response({'data': response_data}, status=status.HTTP_200_OK)

@api_view(['GET'])
def testDeatailsHistoriquePaimentProfFixe(request, branch, name , session):
    teacher = Teacher.objects.filter(fullname=name).first()
    if not teacher:
        return Response({'data': 'Teacher not found'}, status=status.HTTP_404_NOT_FOUND)

    branch_obj = Branch.objects.filter(nameBranch=branch).first()
    if not branch_obj:
        return Response({'data': 'Branch not found'}, status=status.HTTP_404_NOT_FOUND)

    teacher_branch = TeacherBranch.objects.filter(branchName=branch_obj.nameBranch, teacherId=teacher.id).first()
    if not teacher_branch:
        return Response({'data': 'Teacher not found in Branch'}, status=status.HTTP_404_NOT_FOUND)

    ensgf = EnseignantFixe.objects.filter(teacherBranch=teacher_branch.id).first()
    if not ensgf:
        return Response({'data': 'EnseignantFixe not found for this teacher'}, status=status.HTTP_404_NOT_FOUND)
    seasson = Seasson.objects.filter(name=session).first()
    if not seasson:
        return Response({'data': ' error lors de las recuperation de session '}, status=status.HTTP_404_NOT_FOUND)

    payments = ResultsEnseignantPayes.objects.filter(teacherBranch=teacher_branch.id, seasson=seasson.id)

    if not payments.exists():
        return Response({'data': 'No payment history found'}, status=status.HTTP_404_NOT_FOUND)

    # Structurer les données du paiement
    payment_details = []
    for payment in payments:
        payment_details.append({
            'date_paiement': payment.date.strftime('%Y-%m-%d'),
            'montant': payment.prix,
            
        })

    return Response({
        'data': {
            'teacher': teacher.fullname,
            'branch': branch_obj.nameBranch,
            'historique_paiements': payment_details
        }
    }, status=status.HTTP_200_OK)

         


     
@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def sessionCourrantView(request , branch):
     if request.method == 'GET':
          seasson=Seasson.objects.filter(status=True , branch =branch).first()
          if not seasson:
               return Response({'data':'Session Not Found'} , status=status.HTTP_404_NOT_FOUND )
          serializer=SeassonSerializers(seasson , many=False)
          return Response(serializer.data)
     
@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])    
def choisirsession(request):
     if request.method == 'POST':
          date_debut=request.data.get('date_debut')
          print(date_debut)
          date_fin=request.data.get('date_fin')
          print(date_fin)
          seasson=Seasson.objects.filter(date_debut=date_debut , date_fin=date_fin , branch=request.data.get('branch')).first()
          if not seasson:
               return Response({'data':'Session Not Found'} , status=status.HTTP_404_NOT_FOUND )
          serializer=SeassonSerializers(seasson , many=False)
          return Response(serializer.data)
          


@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])   
def choisirsessionView(request , session):
     if request.method == 'GET':
          seasson=Seasson.objects.filter(name=session).first()
          if not seasson:
               return Response({'data':'Session Not Found'} , status=status.HTTP_404_NOT_FOUND )
          return Response({'data':seasson.name})
     
@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])   
def afficheParDatePresenceTeacher(request , branch, name , session):
     teacher = Teacher.objects.filter(fullname=name).first()
     if not teacher:
        return Response({'data': 'Teacher not found'}, status=status.HTTP_404_NOT_FOUND)

     branch_obj = Branch.objects.filter(nameBranch=branch).first()
     if not branch_obj:
        return Response({'data': 'Branch not found'}, status=status.HTTP_404_NOT_FOUND)

     teacher_branch = TeacherBranch.objects.filter(
        branchName=branch_obj.nameBranch, teacherId=teacher.id
       ).first()
     if not teacher_branch:
        return Response({'data': 'Teacher not found in Branch'}, status=status.HTTP_404_NOT_FOUND)

     seasson = Seasson.objects.filter(name=session).first()
     if not seasson :
        return Response({'data': 'Session not found '}, status=status.HTTP_404_NOT_FOUND)
     getallPresenceteacher=AbscenceTeacher.objects.filter(branch=branch_obj.nameBranch , teacher=teacher.id , seasson=seasson.id)

     serializer=AbscenceTeacherSerializer(getallPresenceteacher, many=True)
     return Response(serializer.data)

     
@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])   
def ajouterBudgetaBranchView(request):
     if request.method == 'POST':
          if request.data.get('branch') and request.data.get('session') and request.data.get('prix') and request.data.get('details'):
               branch=request.data.get('branch')
               session=request.data.get('session')
               prix=int(request.data.get('prix'))
               print(prix)
               note=request.data.get('details')
               get_branch=Branch.objects.filter(nameBranch=branch).first()
               if not get_branch:
                  return Response({'data': 'Branch not found '}, status=status.HTTP_404_NOT_FOUND)
               seasson = Seasson.objects.filter(name=session).first()
               if not seasson :
                  return Response({'data': 'Session not found '}, status=status.HTTP_404_NOT_FOUND)
          
             
               budget=Budget.objects.filter(seasson=seasson.id , branch=get_branch.nameBranch).first()
               if not budget:
                  return Response({'data': 'Budget  not found '}, status=status.HTTP_404_NOT_FOUND)
               budget.prix+=prix
               budget.save()
               data= {
                  'budget':budget.id,
                  'date':now().date(),
                  'prix':prix,
                  'note':note
               }
               ajouterBudgetSerializer=UpdateBudgetSerializer(data=data)
               if ajouterBudgetSerializer.is_valid():
                  ajouterBudgetSerializer.save()
                  return Response({'data': 'Budget ajouté avec succès'}, status=status.HTTP_200_OK)
                  
               else:
                  budget.prix-=prix
                  budget.save()
                  return Response(ajouterBudgetSerializer.errors, status=status.HTTP_400_BAD_REQUEST)
        #  
          else:
            return Response({'data': 'Data No Completed'}, status=status.HTTP_404_NOT_FOUND)
                  



from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from datetime import datetime
from django.db.models import Sum
from .models import AbscenceTeacher, MatierePrixHeure, Branch, Seasson

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])  
def details_nombre_heures_paye_pendant(request, branch, name, session, debut, fin):
    if request.method == 'GET':
        # Vérification et conversion des dates
        try:
            debut = datetime.strptime(debut, "%Y-%m-%d").date()
            fin = datetime.strptime(fin, "%Y-%m-%d").date()
            if debut > fin:
                return Response({'error': 'La date de début doit être antérieure à la date de fin'}, status=status.HTTP_400_BAD_REQUEST)
        except ValueError:
            return Response({'error': 'Format de date invalide (YYYY-MM-DD requis)'}, status=status.HTTP_400_BAD_REQUEST)

        # Vérifier si la branche et la session existent
        branch_obj = Branch.objects.filter(nameBranch=branch).first()
        season_obj = Seasson.objects.filter(name=session).first()
        if not branch_obj or not season_obj:
            return Response({'error': 'Branche ou session introuvable'}, status=status.HTTP_404_NOT_FOUND)

        # Récupérer les présences avec total des heures
        presences = AbscenceTeacher.objects.filter(
            jours__range=(debut, fin),
            branch=branch_obj,
            teacher__fullname=name,
            seasson=season_obj
        ).values('matiere__nameOfMatiere', 'level__name').annotate(
            total_heures=Sum('hours')
        )

        print("Présences récupérées:", list(presences))  # Debug

        # Récupérer les tarifs
        tarifs = MatierePrixHeure.objects.filter(
            teacherBranch__branchName=branch,
            teacherBranch__teacherId__fullname=name
        ).values('matiere__nameOfMatiere', 'level__name', 'prixHeure')

        print("Tarifs récupérés:", list(tarifs))  # Debug

        # Préparer les résultats sous forme de dictionnaire
        results_map = {
            (tarif['matiere__nameOfMatiere'], tarif['level__name']): {
                'matiere': tarif['matiere__nameOfMatiere'],
                'level': tarif['level__name'],
                'prixHeure': tarif['prixHeure'],
                'nombreHeure': 0,
                'prixTotal': 0
            }
            for tarif in tarifs
        }

        # Ajouter les heures travaillées
        for presence in presences:
            key = (presence['matiere__nameOfMatiere'], presence['level__name'])
            if key in results_map:
                if presence['total_heures']:  # Vérifier si ce n'est pas None
                    results_map[key]['nombreHeure'] += presence['total_heures']
                    results_map[key]['prixTotal'] += presence['total_heures'] * results_map[key]['prixHeure']

        # Construire la réponse finale
        if not results_map:
            return Response({'message': 'Aucune donnée trouvée pour ces critères'}, status=status.HTTP_404_NOT_FOUND)

        return Response({'data': list(results_map.values())}, status=status.HTTP_200_OK)

         


        

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])  
def getAllEnseignatBranchAssocieAuDate(request, branch):
    if request.method == 'GET':
        # Vérifier si la branche existe
        branch_exist = Branch.objects.filter(nameBranch=branch).first()
        if not branch_exist:
            return Response({'data': "Branch Not Found"}, status=status.HTTP_404_NOT_FOUND)

        # Récupérer tous les enseignants associés à cette branche
        all_teachers = TeacherBranch.objects.filter(branchName=branch_exist)
        if not all_teachers.exists():
            return Response({'data': "Aucun enseignant dans cette branch"}, status=status.HTTP_404_NOT_FOUND)

        # Récupérer les IDs des enseignants
        teacher_ids = set(all_teachers.values_list('id', flat=True))

        # Récupérer les enseignants fixes
        fixed_teachers = set(EnseignantFixe.objects.filter(teacherBranch__in=teacher_ids).values_list('teacherBranch', flat=True))
        print(fixed_teachers)
        # Récupérer les enseignants payés par heure
        hourly_teachers = set(MatierePrixHeure.objects.filter(teacherBranch__in=teacher_ids).values_list('teacherBranch', flat=True))
        print(fixed_teachers)
        # Trouver les enseignants qui ne sont ni fixes ni payés par heure
        remaining_teacher_ids = teacher_ids - fixed_teachers - hourly_teachers
        print(remaining_teacher_ids)
        # Récupérer les enseignants correspondants
        remaining_teachers = TeacherBranch.objects.filter(id__in=remaining_teacher_ids)

        # Sérialiser les résultats
        teacher_data = TeacherBranchDetailSerializer(remaining_teachers, many=True).data
        print(teacher_data)

        return Response({'data': teacher_data}, status=status.HTTP_200_OK)




@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])  
def teachersView(request , pk):
     if request.method == 'GET':
          teacher=Teacher.objects.filter(id=pk).first()
          if not teacher:
              return Response({'data': "Teacher  Not Found"}, status=status.HTTP_404_NOT_FOUND) 
          serializerTecher=TeacherSerializer(teacher)
          return Response(serializerTecher.data)
           


@api_view(['GET'])
def verifierSessionOuverte(request):
     if request.method =='GET':
            session=Seasson.objects.filter(status=True).first()
            if not session:
                 return Response({'data':False}, status=status.HTTP_404_NOT_FOUND)
            serializerSession=SeassonSerializers(session)
            return Response(serializerSession.data)


@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])  
def fermerSession(request):
     if request.method== 'GET':
          session=Seasson.objects.filter(status=True , branch=request.user.branch).first()
          if not session:
               return Response({'data':'Session Not Found'}, status=status.HTTP_404_NOT_FOUND)
          sessionWithstatusFetatTrue=Seasson.objects.filter(status=False, etat=True,branch=request.user.branch).exclude(id=session.id)
          if sessionWithstatusFetatTrue.exists():
               return Response({'data':'Vous Avez Deja Une Session Fermer Avec Etat True '}, status=status.HTTP_404_NOT_FOUND)
          session.status=False
          session.save()
          return Response({'data':'Session Fermer Avec Succes '})
     



@api_view(['POST'])

def ajouterPrixSesionBranch(request):
     if request.method == 'POST':
          if request.data.get('branch') and request.data.get('prix') and request.data.get('debutSesion') and request.data.get('finSession') :
               branch=request.data.get('branch')
               prix=request.data.get('prix')
               debutSesion=request.data.get('debutSesion')
               finSession=request.data.get('finSession')
               session=Seasson.objects.filter(date_debut=debutSesion , date_fin=finSession).first()
               if not session :
                    return Response({'data':f'Session no trouver dans le le date {debutSesion}   {finSession}'} , status=status.HTTP_404_NOT_FOUND)
               branch_exsit=Branch.objects.filter(nameBranch=branch).first()
               if not branch_exsit:
                    return Response({'data':f'Branch {branch} no trouver '} , status=status.HTTP_404_NOT_FOUND)
               
               data= {
                    'branch':branch_exsit.nameBranch,
                    'seasson':session.name,
                    'prix':prix
               }
               ajouterPrixSession=PrixPaiementBranchSessionSerializer(data=data)
               if ajouterPrixSession.is_valid():
                    ajouterPrixSession.save()
                    return Response({'data':'Prix Ajouter Avec Succes'})
               else:
                     return Response(ajouterPrixSession.errors)
          return Response({'data':f'information  est incomplet '} , status=status.HTTP_404_NOT_FOUND)
                    
                                          


@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsAdminUserRole])
def creeLanguageView(request):
     if request.method== 'POST':
          if request.data.get('languagename'):
               data ={
                    'name':request.data.get('languagename')
               }
               serializersLanguage=LanguageSerializer(data=data)
               if serializersLanguage.is_valid():
                    serializersLanguage.save()
                    return Response({'data':'language ajouter avec Succes .... '})
               else :
                    return Response(serializersLanguage.errors, status=status.HTTP_404_NOT_FOUND)
          return Response({'data':'inforation no complet.... '})
               

@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsAdminUserRole])
def creeMatireView(request):
     if request.method == 'POST':
          
            if not request.data.get('nameOfMatiere') or not request.data.get('language'):
                  return Response(
                      {'data': 'Le nom de la matière et la langue sont obligatoires'},  
                         status=status.HTTP_400_BAD_REQUEST
                   )

            langueExist=Language.objects.filter(name=request.data.get('language')).first()
            if not langueExist:
                    return Response({'data': 'Langue introuvable'} , status=status.HTTP_404_NOT_FOUND) 
            data = {
                 'nameOfMatiere':request.data.get('nameOfMatiere'),
                 'language':langueExist.name
            }
            serializerAddMatiere=MatiereSerializer(data=data)
            if serializerAddMatiere.is_valid():
                serializerAddMatiere.save()
                return Response({'data':'Matiere ajouter avec succes '})
            else:
                return Response(serializerAddMatiere.errors, status=status.HTTP_404_NOT_FOUND) 
            
@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def departementBranchView(request):
      if request.method == 'POST':
           if request.data.get('deptname'):
                branch_exist=Branch.objects.filter(nameBranch=request.user.branch).first()
                if not branch_exist:
                    return Response({'Branch nest pas trouver ou error lors de recuperation ...'} , status=status.HTTP_404_NOT_FOUND)
                data = {
                    'departementName':request.data.get('deptname'),
                    'branch':branch_exist.nameBranch
                } 
                serializersDepartement=SerializersDepartement(data=data)
                if serializersDepartement.is_valid():
                        serializersDepartement.save()
                        return Response({'data':'Departement Ajouter avec Succes .... '})
                else:
                    return Response(serializersDepartement.errors , status=status.HTTP_404_NOT_FOUND)    

           return Response({'data':'information no complet '} , status=status.HTTP_404_NOT_FOUND)  
      

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def cvTeacherView(request, pk):
    found_teacher = Teacher.objects.filter(id=pk).first()
    if not found_teacher:
        return Response({'data': 'Information not complete'}, status=status.HTTP_404_NOT_FOUND)
    
    # Serve the CV file
    file_path = found_teacher.cv.path
    return FileResponse(open(file_path, 'rb'), content_type='application/pdf')



from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.authentication import JWTAuthentication

from .models import Classes, Seasson, ExamResult
from .serializers import ExamResultSerializer  # Assure-toi d’avoir ce serializer

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def ClassExaman(request , sessionId):
    # if not classname:
    #     return Response({'data': "No data envoyée"}, status=status.HTTP_400_BAD_REQUEST)

    seasson = Seasson.objects.filter(id=sessionId , branch=request.user.branch).first()
    if not seasson:
        return Response({'data': "Session n’est pas ouverte"}, status=status.HTTP_400_BAD_REQUEST)

    noteStudents = ExamResult.objects.filter(
    seasson=seasson.id
).values('class_name__id' , 'class_name__code_class').distinct()

    # serializer = ExamResultSerializer(noteStudents, many=True)
    return Response({'data': noteStudents}, status=status.HTTP_200_OK)

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def ClassExamanSession(request , session):
    
    seasson = Seasson.objects.filter(id=session).first()
    if not seasson:
        return Response({'data': "Session n’est pas trouver"}, status=status.HTTP_400_BAD_REQUEST)

    noteStudents = ExamResult.objects.filter(
    seasson=seasson.id
).values('class_name__code_class' , 'class_name__id').distinct()

    return Response({'data': noteStudents}, status=status.HTTP_200_OK)

     



@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def resultsClassExaman(request , classe , sessionId):
     if not classe:
        return Response({'data': "No data envoyée"}, status=status.HTTP_400_BAD_REQUEST)

     seasson = Seasson.objects.filter(id=sessionId, branch=request.user.branch).first()
     if not seasson:
         return Response({'data': "Session n’est pas ouverte"}, status=status.HTTP_400_BAD_REQUEST)

     classFound = Classes.objects.filter(
        id=classe,
        departement__branch__nameBranch=request.user.branch, 
     ).first()
     print(classFound)

     if not classFound:
        return Response({'data': "Classe non trouvée"}, status=status.HTTP_400_BAD_REQUEST)

  
     noteStudents=ExamResult.objects.filter(seasson=seasson.id ,class_name=classFound.id)
     serializer = ExamResulClasstSerializer(noteStudents, many=True)
     print(serializer.data)
     return Response(serializer.data, status=status.HTTP_200_OK)

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def resultsClassSessionExaman(request, classes ,session):
     print("IM in ...")
     if not classes and not session:
        return Response({'data': "No data envoyée"}, status=status.HTTP_400_BAD_REQUEST)

     seasson = Seasson.objects.filter(id=session).first()
     if not seasson:
         return Response({'data': "Session n’est pas ouverte"}, status=status.HTTP_400_BAD_REQUEST)

     classFound = Classes.objects.filter(
        id=classes,
        departement__branch__nameBranch=request.user.branch
     ).first()
     print(classFound)

     if not classFound:
        return Response({'data': "Classe non trouvée"}, status=status.HTTP_400_BAD_REQUEST)

  
     noteStudents=ExamResult.objects.filter(seasson=seasson.id ,class_name=classFound.id)
     serializer = ExamResulClasstSerializer(noteStudents, many=True)
     print(serializer.data)
     return Response(serializer.data, status=status.HTTP_200_OK)
     

@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def matiereClassMoyenneValider(request):
     matiere=Matiere.objects.filter(nameOfMatiere=request.data.get('matiere')).first()
     if not matiere:
         return Response({'data': "matiere  n’est pas trouver  "}, status=status.HTTP_400_BAD_REQUEST)
     teacher=Teacher.objects.filter(fullname=request.user.username).first()  
     if not teacher:
         return Response({'data': "teacher  n’est pas trouver  "}, status=status.HTTP_400_BAD_REQUEST)  
     teacherMatiere=TeacherMatiere.objects.filter(matiere=matiere.nameOfMatiere ,branchteacher__teacherId=teacher.id).first()
     if not teacherMatiere:
         return Response({'data': " Matiere  n’est pas Ensieger par vous "}, status=status.HTTP_400_BAD_REQUEST) 
     
     classe=Classes.objects.filter(id=request.data.get('classOflearning')).first()
     if not classe:
         return Response({'data': " classe  n’est pas  Trouver "}, status=status.HTTP_400_BAD_REQUEST) 
     MatiereClass=MatiereLevel.objects.filter(matiere=matiere.nameOfMatiere ,level=classe.level).first()
     if not MatiereClass:
         return Response({'data': " Matiere   n’est pas enseiger dans Cette class "}, status=status.HTTP_400_BAD_REQUEST) 

     classFound = GroupClassAssocieAuTeacher.objects.filter(
     className=request.data.get('classOflearning'),
     teacher=teacher.id
             ).first()
     print(classFound)
     if not classFound:
         return Response({'data': " Class    n’est pas Associe au Vous "}, status=status.HTTP_400_BAD_REQUEST) 

     data={
        'matiere':matiere.nameOfMatiere,
        'classOflearning':classFound.className.id,
        'moyennValidate':request.data.get('moyennValidate')
     }
     print(data)
     serializer=TeacherMatiereClassLevelMoyenneValidateSerializer(data=data)
     if serializer.is_valid():
          serializer.save()
          return Response({'data':"ajouter avec Succes"})
     else:
          return Response(serializer.errors , status=status.HTTP_400_BAD_REQUEST)
          


@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def ajouterMatierEnseignat(request):
     teacher=Teacher.objects.filter(fullname=request.data.get('teacher')).first()
     if not teacher:
         return Response({'data': "teacher n’est pas trouver"}, status=status.HTTP_400_BAD_REQUEST)
     matiere=Matiere.objects.filter(nameOfMatiere=request.data.get('matiere')).first()
     if not matiere:
         return Response({'data': "matiere n’est pas trouver"}, status=status.HTTP_400_BAD_REQUEST)
     branch=Branch.objects.filter(nameBranch=request.user.branch).first()
     if not branch:
         return Response({'data': "branch n’est pas trouver"}, status=status.HTTP_400_BAD_REQUEST)
     teacherBranch=TeacherBranch.objects.filter(branchName=branch.nameBranch ,teacherId=teacher.id ).first()
     if not teacherBranch:
         return Response({'data': "teacher  n’est pas trouver dans le Branch "}, status=status.HTTP_400_BAD_REQUEST)
   
     
     data ={
          'teacher':teacher.id,
            'matiere':matiere.nameOfMatiere,
            'branchteacher':teacherBranch.id
     }
     serializer=TeacherMatiereSerializer(data=data)
     if serializer.is_valid():
          serializer.save()
          return Response({'data':"ajouter avec Succes"})
     else:
          return Response(serializer.errors)
     



@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole | IsTeacherUserRole])
def getMatiereFromTeacher(request):
     taecher=Teacher.objects.filter(fullname=request.user.username).first()
     if not taecher:
         return Response({'data': "teacher  n’est pas trouver  "}, status=status.HTTP_400_BAD_REQUEST)
     matiers=TeacherMatiere.objects.filter(branchteacher__teacherId=taecher.id)
     serialiser=TeacherMatiereSerializer(matiers , many=True)
     return Response(serialiser.data)


@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsAdminUserRole])
def ajouterLevelMatiere(request):
     matiere=Matiere.objects.filter(nameOfMatiere=request.data.get('matiere')).first()
     if not matiere:
         return Response({'data': "matiere  n’est pas trouver  "}, status=status.HTTP_400_BAD_REQUEST)
     level=Level.objects.filter(name=request.data.get('level') , language__name=matiere.language.name).first()
     if not level:
         return Response({'data': "level  n’est pas trouver  "}, status=status.HTTP_400_BAD_REQUEST)
     levelMatiere=MatiereLevel.objects.filter(matiere=matiere , level=level).first()
     if levelMatiere:
          return Response({'data': "Matiere est deja asscoie a ce nouveau "}, status=status.HTTP_400_BAD_REQUEST)
     data = {
          'matiere':matiere.nameOfMatiere,
          'level':level.name
     }
     print(data)
     serializer=LevelMatiereSerializer(data=data)
     if serializer.is_valid():
          serializer.save()
          return Response({'data':"Ajouter Avec Succes"})
     else :
          return Response(serializer.errors)
          
     
     


from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from .models import MatiereLevel, Matiere, Level
from .serializers import LevelMatiereSerializer

# Liste des MatiereLevel
@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole |IsAdminUserRole])
def get_matiere_levels(request):
    matiere_levels = MatiereLevel.objects.all()
    serializer = LevelMatiereSerializer(matiere_levels, many=True)
    return Response(serializer.data)

# Ajouter une MatiereLevel
# from permissions import IsAdminUserRole



@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated, IsAdminUserRole])
def add_matiere_level(request):
    print(request.data)
    serializer = LevelMatiereSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({'message': 'MatiereLevel added successfully'}, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# Modifier une MatiereLevel
@api_view(['PUT'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated, IsAdminUserRole])
def update_matiere_level(request, pk):
    try:
        matiere_level = MatiereLevel.objects.get(pk=pk)
    except MatiereLevel.DoesNotExist:
        return Response({'error': 'MatiereLevel not found'}, status=status.HTTP_404_NOT_FOUND)

    # Extraire les nouveaux champs
    new_level = request.data.get('level')
    new_matiere = request.data.get('matiere')

    # Vérifier s'il existe déjà une autre association avec les mêmes valeurs
    exists = MatiereLevel.objects.filter(level=new_level, matiere=new_matiere).exclude(pk=pk).exists()
    if exists:
        return Response({'error': 'Cette matière est déjà associée à ce niveau'}, status=status.HTTP_400_BAD_REQUEST)

    serializer = LevelMatiereSerializer(matiere_level, data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({'message': 'MatiereLevel updated successfully'})
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)




@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated  , IsScolariteUserRole |IsAdminUserRole])
def getLevelMatere(request , pk):
      try:
        matiere_level = MatiereLevel.objects.get(pk=pk)
      except MatiereLevel.DoesNotExist:
        return Response({'error': 'MatiereLevel not found'}, status=status.HTTP_404_NOT_FOUND)
      serializer = LevelMatiereSerializer(matiere_level)
      return Response(serializer.data)


@api_view(['DELETE'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated  , IsAdminUserRole])
def deletdLevelMatier(request , pk):
      try:
        matiere_level = MatiereLevel.objects.get(pk=pk)
      except MatiereLevel.DoesNotExist:
        return Response({'error': 'MatiereLevel not found'}, status=status.HTTP_404_NOT_FOUND)
      matiere_level.delete()

      return Response({'data':"deleted Succes"})




from rest_framework.pagination import PageNumberPagination

class LanguagePagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsAdminUserRole | IsScolariteUserRole])
def getLaguagesView(request):
    languages = Language.objects.all()
    
    # Filtrage
    search = request.query_params.get('search', None)
    if search is not None:
        languages = languages.filter(name__icontains=search)
    
    # Pagination
    paginator = LanguagePagination()
    result_page = paginator.paginate_queryset(languages, request)
    serializer = LanguageSerializer(result_page, many=True)
    
    return paginator.get_paginated_response(serializer.data)

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated ,IsScolariteUserRole |IsAdminUserRole])
def getLanguage(request ):
    if request.method == 'GET':
        language = Language.objects.all()
        serializer = LanguageSerializer(language, many=True)
        return Response(serializer.data)


from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework import status

class MatierePagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole | IsAdminUserRole])
def getmatieresView(request):
    matieres = Matiere.objects.all()
    
    # Filtrage par recherche
    search = request.query_params.get('search', None)
    if search:
        matieres = matieres.filter(
            Q(nameOfMatiere__icontains=search) | 
            Q(language__name__icontains=search)
        )
    
    # Pagination
    paginator = MatierePagination()
    result_page = paginator.paginate_queryset(matieres, request)
    serializer = MatiereSerializer(result_page, many=True)
    
    return paginator.get_paginated_response(serializer.data)


@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole | IsAdminUserRole])
def getmatieresWithoutPaginationView(request):
    matieres = Matiere.objects.all()
    
    # Filtrage par recherche
    # search = request.query_params.get('search', None)
    # if search:
    #     matieres = matieres.filter(
    #         Q(nameOfMatiere__icontains=search) | 
    #         Q(language__name__icontains=search)
    #     )
    
    # Pagination
    # paginator = MatierePagination()
    # result_page = paginator.paginate_queryset(matieres, request)
    serializer = MatiereSerializer(matieres, many=True)
    
    return Response(serializer.data)




class DepartementPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def getdepartementsView(request):
    departements = DepartementOfBranch.objects.filter(branch=request.user.branch)
    
    # Filtrage par recherche
    search = request.query_params.get('search', None)
    if search:
        departements = departements.filter(
            Q(departementName__icontains=search) |
            Q(branch__name__icontains=search)
        )
    
    # Pagination
    paginator = DepartementPagination()
    result_page = paginator.paginate_queryset(departements, request)
    serializer = SerializersDepartement(result_page, many=True)
    
    return paginator.get_paginated_response(serializer.data)

@api_view(['DELETE'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def deleteDepartement(request , id) :
     try:
        departement = DepartementOfBranch.objects.get(departementName=id)
     except DepartementOfBranch.DoesNotExist:
        return Response({'error': 'MatiereLevel not found'}, status=status.HTTP_404_NOT_FOUND)
     departement.delete()

     return Response({'data':"deleted Succes"})


@api_view(['DELETE'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def deleteMatiere(request , id) :
     try:
        departement = Matiere.objects.get(pk=id)
     except Matiere.DoesNotExist:
        return Response({'error': 'MatiereLevel not found'}, status=status.HTTP_404_NOT_FOUND)
     departement.delete()

     return Response({'data':"deleted Succes"})

@api_view(['DELETE'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsAdminUserRole])
def deleteLanguage(request , id) :
     try:
        language = Language.objects.get(pk=id)
     except Language.DoesNotExist:
        return Response({'error': 'MatiereLevel not found'}, status=status.HTTP_404_NOT_FOUND)
     language.delete()
     return  Response({'data':"deleted Succes"})

@api_view(['DELETE'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsAdminUserRole])
def deleteLevel(request , level) :
     try:
        levell = Level.objects.get(name=level)
     except Language.DoesNotExist:
        return Response({'error': 'MatiereLevel not found'}, status=status.HTTP_404_NOT_FOUND)
     levell.delete()


     return Response({'data':"deleted Succes"})
@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated ])
def getBranch(request):
     getBranch=Branch.objects.all()
     serializer=BranchSerializer(getBranch , many=True)
     return  Response(serializer.data)

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsAdminUserRole | IsScolariteUserRole])
def getLanguages(request):
     allLanguage=Language.objects.all()
     serialzer=LanguageSerializer(allLanguage , many=True)
     return Response(serialzer.data)
     

          



@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def generate_student_list(request , sessionId):
    data = request.data
    try:
        class_code = data.get('class_code')
        start_date_str = data.get('start_date')
        end_date_str = data.get('end_date')
        # matiere_name = data.get('matiere')

        start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        
        if end_date < start_date:
            return Response(
                {"error": "La date de fin doit être après la date de début"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        selected_class = Classes.objects.get(code_class=class_code , departement__branch__nameBranch=request.user.branch)
        # matiere = Matiere.objects.get(nameOfMatiere=matiere_name)
        active_season = Seasson.objects.get(id=sessionId ,branch=request.user.branch)
        
        student_records = LanguageLevelSeassonEtudiant.objects.filter(
            classOflearning=selected_class,
            seasson=active_season
        ).select_related('idcodeInscrire__etudiant')
        
        # students = [record.idcodeInscrire.etudiant for record in student_records]
        student_serializer = EtudiantGenererListAbsSerializer(student_records, many=True)
        
        date_list = []
        current_date = start_date
        while current_date <= end_date:
            date_list.append(current_date.strftime('%Y-%m-%d'))
            current_date += timedelta(days=1)
        
        response_data = {
            'class': selected_class.code_class,
            'language':selected_class.level.language.name,
            # 'matiere': matiere.nameOfMatiere,
            'start_date': start_date_str,
            'end_date': end_date_str,
            'students': student_serializer.data,
            'dates': date_list,
        }
        
        return Response(response_data)
        
    except Exception as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )    






from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Classes, Matiere, LanguageLevelSeassonEtudiant, Etudiant, InscrireEtudiantLanguage

@api_view(['GET'])
def get_students_for_attendance(request):
    class_code = request.GET.get('class')
    matiere_name = request.GET.get('matiere')
    date = request.GET.get('date')
    
    # Get students in this class
    class_students = LanguageLevelSeassonEtudiant.objects.filter(
        classOflearning__code_class=class_code
    ).select_related('idcodeInscrire__etudiant')
    
    students_data = []
    for record in class_students:
        students_data.append({
            'id': record.idcodeInscrire.etudiant.id,
            'username': record.idcodeInscrire.etudiant.username,
            'firstName': record.idcodeInscrire.etudiant.firstName,
            'inscriptionId': record.idcodeInscrire.id
        })
    
    return Response({
        'students': students_data,
        'class': class_code,
        'matiere': matiere_name,
        'date': date
    })





@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def matieresClases (request , classes):
     classes=Classes.objects.filter(code_class=classes).first()
     matiereLevel=MatiereLevel.objects.filter(level=classes.level)
     serializers=LevelMatiereSerializer(matiereLevel , many=True)
     return Response(serializers.data)
     




@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def retirerClassTeacher(request):
     if request.method == 'POST':
          teacher=Teacher.objects.filter(fullname=request.data.get('teacher')).first()
          if not teacher:
               return Response({'data':"Teacher Not Found .." } , status=status.HTTP_404_NOT_FOUND
               )
          branch=Branch.objects.filter(nameBranch=request.user.branch).first()
          if not branch:
               return Response({'data':"Branch Not Found .." } , status=status.HTTP_404_NOT_FOUND)
          teacherBranch=TeacherBranch.objects.filter(teacherId=teacher.id ,branchName=branch.nameBranch).first()
          if not teacherBranch:
                    return Response({'data':" Teacher not found in Branch .." } , status=status.HTTP_404_NOT_FOUND)
          classe=Classes.objects.filter(id=request.data.get('classe') , departement__branch__nameBranch=branch.nameBranch).first()
          if not classe:
                    return Response({'data':" Class not found in Branch .." } , status=status.HTTP_404_NOT_FOUND)
          classAssocieTeacher=GroupClassAssocieAuTeacher.objects.filter(className=classe.id ,teacher=teacher.id ).first()
          if not classAssocieTeacher:
                        return Response({'data':" Teacher nest pas Associe au Claases ...." } , status=status.HTTP_404_NOT_FOUND)
          classAssocieTeacher.delete()
          return Response({'data':"Retirer Avec Suuces"})
     




@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated, IsScolariteUserRole])
def retiererCompteTeacher(request):
    if request.method == 'POST':
        # Validate required field
        if not request.data.get('teacher'):
            return Response(
                {'data': 'Teacher name is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Find teacher
        teacher = Teacher.objects.filter(fullname=request.data.get('teacher')).first()
        if not teacher:
            return Response(
                {'data': 'Teacher Not Found'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Verify branch
        branch = Branch.objects.filter(nameBranch=request.user.branch).first()
        if not branch:
            return Response(
                {'data': 'Branch Not Found'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Check if teacher belongs to branch
        teacher_branch = TeacherBranch.objects.filter(
            teacherId=teacher.id,
            branchName=branch.nameBranch
        ).first()
        
        if not teacher_branch:
            return Response(
                {'data': 'Teacher not found in your branch'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Check if teacher has assigned classes
        has_classes = GroupClassAssocieAuTeacher.objects.filter(teacher=teacher.id).exists()
        if has_classes:
            return Response(
                {'data': 'Cannot delete teacher account - teacher still has assigned classes'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Find and deactivate/delete account
        teacher_account = CustomUser.objects.filter(email=teacher.email).first()
        if not teacher_account:
            return Response(
                {'data': 'No account found for this teacher'},
                status=status.HTTP_404_NOT_FOUND
            )

        if not teacher_account.is_active:
            return Response(
                {'data': 'Account is already deactivated'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Deactivate instead of delete to maintain referential integrity
        teacher_account.delete() 
        

        return Response(
            {'data': 'Teacher account has been deactivated successfully'},
            status=status.HTTP_200_OK
        )
          
     
          


@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def getClassesFromTeacherInBrannch(request , teacher):
     teacher=Teacher.objects.filter(fullname=teacher).first()
     if not teacher:
            return Response({'data':"Teacher Not Found .." } , status=status.HTTP_404_NOT_FOUND
              )
     branch=Branch.objects.filter(nameBranch=request.user.branch).first()
     if not branch:
            return Response({'data':"Branch Not Found .." } , status=status.HTTP_404_NOT_FOUND)
     teacherBranch=TeacherBranch.objects.filter(teacherId=teacher.id ,branchName=branch.nameBranch).first()
     if not teacherBranch:
            return Response({'data':" Teacher not found in Branch .." } , status=status.HTTP_404_NOT_FOUND)
     
     classAssocieTeacher=GroupClassAssocieAuTeacher.objects.filter(teacher=teacher.id , className__departement__branch__nameBranch=branch.nameBranch)
     serilaizerClassTeacher=SerializerTecherClass(classAssocieTeacher , many=True)
     print(serilaizerClassTeacher.data)
     return Response(serilaizerClassTeacher.data)





@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def getStudentFromBranch(request):
     getStudent=Etudiant.objects.filter(firstName=request.data.get('teacher')).first()
     pass







@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def ajouterAbscenceEtudaint(request , sessionId):
    listStudents = request.data.get('listStudents', [])
    if not listStudents:
        return Response({'data': "Pas de Student Envoyer"}, status=status.HTTP_404_NOT_FOUND)
    
    # Récupération de la saison active
    branch= Branch.objects.filter(nameBranch=request.user.branch).first()
    if not branch:
             return Response({'data': "Branch   no  trouvée"}, status=status.HTTP_404_NOT_FOUND)   
    current_season = Seasson.objects.filter(id=sessionId , branch=branch.nameBranch).first()
    if not current_season:
        return Response({'data': "Aucune saison active trouvée"}, status=status.HTTP_404_NOT_FOUND)
    
    class_obj = Classes.objects.filter(code_class=listStudents[0]['class']).first()
    if not class_obj:
                 return Response({'data': "class  nest pas trouver "}, status=status.HTTP_404_NOT_FOUND)
                
    
    created_absences = []
    errors = []
    
    for student_data in listStudents:
        try:
            # Récupération des objets nécessaires
            matiere = Matiere.objects.filter(nameOfMatiere=student_data['matiere']).first()
            if not matiere:
                errors.append(f"Matière non trouvée: {student_data['matiere']}")
                continue
            
            
            inscrire_etd = InscrireEtudiantLanguage.objects.filter(
                code=student_data['etudiant'],
                language=matiere.language,
                branch=branch.nameBranch,
            ).first()
            if not inscrire_etd:
                errors.append(f"Inscription non trouvée pour l'étudiant {inscrire_etd.code}")
                continue
            
            
            
            
            
            # Conversion de la date
            try:
                date_obj = datetime.strptime(student_data['date'], '%Y-%m-%d').date()
                datetime_obj = datetime.combine(date_obj, datetime.min.time())
            except ValueError:
                errors.append(f"Format de date invalide: {student_data['date']}")
                continue
            
            # Création de l'absence
            absence, created = AbscenceEtudiant.objects.get_or_create(
                etudiant=inscrire_etd.etudiant,
                codeInscrireEtd=inscrire_etd,
                seasson=current_season,
                matiere=matiere,
                branch=branch,
                jours=datetime_obj,
                className=class_obj,
                defaults={
                    'abscence': student_data['abscence']
                }
            )
            
            if not created:
                absence.abscence = student_data['abscence']
                absence.save()
            
            created_absences.append({
                'id': absence.id,
                'etudiant': inscrire_etd.code,
                'matiere': matiere.nameOfMatiere,
                'date': student_data['date'],
                'abscence': absence.abscence,
                'classe': class_obj.code_class
            })
            
        except Exception as e:
            errors.append(f"Erreur pour {student_data.get('etudiant', '?')}: {str(e)}")
            continue
    
    response_data = {
        'created_count': len(created_absences),
        'success': True if created_absences else False
    }
    
    if created_absences:
        response_data['created_absences'] = created_absences
    
    if errors:
        response_data['error_count'] = len(errors)
        response_data['errors'] = errors
    
    status_code = status.HTTP_200_OK if created_absences else status.HTTP_400_BAD_REQUEST
    return Response(response_data, status=status_code)



@api_view(['GET'])    
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def getTeacherBranch(request) :
     teacherBranch=TeacherBranch.objects.filter(branchName=request.user.branch)
     serializer=TeacherBSerializer(teacherBranch , many=True)
     return Response(serializer.data)








        



    
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication

from .models import (
    Classes, Seasson, LanguageLevelSeassonEtudiant, MatiereLevel,
    MatiereFusionDetail, ResultsOfMatiere, ExamResult,
    TeacherMatiereClassLevelMoyenneValidate, ObservationValidation
)


from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication

from .models import (
    Classes, Seasson, LanguageLevelSeassonEtudiant, MatiereLevel,
    MatiereFusionDetail, ResultsOfMatiere, ExamResult,
    TeacherMatiereClassLevelMoyenneValidate, ObservationValidation
)






@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def getTpMatiereLevel(request):
     GetTpsMatiers=TpMatiereLevl.objects.all()
     serializer=TpMatiereSerializer(GetTpsMatiers , many=True)
     return Response(serializer.data)

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def getTpMatiere(request , pk):
     GetTpMatier=TpMatiereLevl.objects.filter(id =pk).first()
     if not GetTpMatier:
          return Response ({'data':'No trouver'} , status=status.HTTP_404_NOT_FOUND)
     serializer=TpMatiereSerializer(GetTpMatier , many=True)
     return Response(serializer.data)

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def getlevels(request):
     levels=Level.objects.all()
     serializers=SerializerLevel(levels , many=True)
     return Response(serializers.data)


@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def getLevelMatiere(request , level):
      matiereLevl=MatiereLevel.objects.filter(level=level)
      if not matiereLevl.exists():
        return Response({'error': 'MatiereLevel not found'}, status=status.HTTP_404_NOT_FOUND)
      print(matiereLevl)
      serializer = MatiereFromLevlSerializer(matiereLevl , many=True)
      return Response(serializer.data)

# @api_view(['GET'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated])
# def fetchMatieFromeLevelTeacher (request , level , teacherId):
     
     


# @api_view(['POST'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated])
# def createTpMatiereLevel(request):
#      if request.method == 'POST': 
#         getTpLevel=TpMatiereLevl.objects.filter(level=request.data.get('level'))
#         if getTpLevel.exists():
#              matiere_in=getTpLevel.filter(matiere=request.data.get('matiere')).first()
#              if matiere_in:
#                   return Response({'data':'matiere deja a une note '} , status=status.HTTP_404_NOT_FOUND)
#              sumTp=Sum(getTpLevel.tp)
#         serializer=TpLevelMatiereSerializer(data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data)
#         else:
#           return Response(serializer.errors)

from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Sum
from .models import TpMatiereLevl
from .serializers import TpLevelMatiereSerializer
from rest_framework.permissions import IsAuthenticated

@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsAdminUserRole])
def createTpMatiereLevel(request):
    level_id = request.data.get('level')
    matiere_id = request.data.get('matiere')

    if not level_id or not matiere_id:
        return Response({'error': 'Le champ level et matiere sont requis.'}, status=status.HTTP_400_BAD_REQUEST)

    existing_tp = TpMatiereLevl.objects.filter(level=level_id)

    if existing_tp.filter(matiere=matiere_id).exists():
        return Response({'error': 'Cette matière a déjà une note TP pour ce niveau.'}, status=status.HTTP_400_BAD_REQUEST)

    total_note_tp = existing_tp.aggregate(total=Sum('noteTp'))['total'] or 0

    if total_note_tp +request.data.get('noteTp') > 1:
        return Response({'error': 'La somme des notes TP dépasse 1.'}, status=status.HTTP_400_BAD_REQUEST)

    serializer = TpLevelMatiereSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    else:
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        
@api_view(['PUT', 'DELETE'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsAdminUserRole])
def updateTpMatiereLevel(request, pk):
    if request.method == 'PUT': 
        obj = TpMatiereLevl.objects.filter(id=pk).first()
        if not obj:
            return Response({'error': 'Objet non trouvé'}, status=404)

        new_level = request.data.get('level')
        new_matiere = request.data.get('matiere')
        new_noteTp = float(request.data.get('noteTp', 0))

        # ❌ Vérifie si la matière existe déjà pour ce niveau (sauf ce pk)
        if TpMatiereLevl.objects.filter(level=new_level, matiere=new_matiere).exclude(id=pk).exists():
            return Response({'error': 'Cette matière existe déjà pour ce niveau.'}, status=400)

        # ✅ Calcul la somme des autres noteTp
        total_autres = TpMatiereLevl.objects.filter(level=new_level).exclude(id=pk).aggregate(
            total=Sum('noteTp')
        )['total'] or 0

        if total_autres + new_noteTp > 1:
            return Response({'error': 'La somme des notes TP dépasse 1 pour ce niveau.'}, status=400)

        # ✅ Sauvegarde
        serializer = TpLevelMatiereSerializer(obj, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        else:
            return Response(serializer.errors, status=400)

    elif request.method == 'DELETE':
        obj = TpMatiereLevl.objects.filter(id=pk).first()
        if not obj:
            return Response({'error': 'Objet non trouvé'}, status=404)
        obj.delete()
        return Response({'data': 'DELETED Success'})


@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def addGroupMatiere(request) :
     serializer=SerializerAddGroupMatiere(data=request.data)
     if serializer.is_valid () :
          serializer.save()
          return Response(serializer.data)
     else :
          return Response(serializer.errors , status=status.HTTP_404_NOT_FOUND)



@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def getGroupMatiere(request) :
      groupMatiere=MatiereFusionGroup.objects.all()
      
      serializer = SerializerAddGroupMatiere(groupMatiere , many=True)
      return Response(serializer.data)


@api_view(['PUT' , 'DELETE'])
def updateGroupMatiere(request , pk):
     if request.method == 'PUT': 
        obj=MatiereFusionGroup.objects.filter(id=pk).first()

        serializer=SerializerAddGroupMatiere(obj , data=request.data )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        else:
          
          return Response(serializer.errors , status=status.HTTP_400_BAD_REQUEST)
     elif request.method == 'DELETE':
           obj=MatiereFusionGroup.objects.filter(id=pk).first()
           obj.delete()
           return Response({'data':'DELETED Succes'})



@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def  getMatiereFromLevelGroup(request , pk) :
     getGroup=MatiereFusionGroup.objects.filter(id=pk).first()
     if not  getGroup :
          return Response({'data':'Not Groups Found'})
     matiere=MatiereLevel.objects.filter(level=getGroup.level.name)
     serializer=LevelMatiereSerializer(matiere , many=True)
     return Response(serializer.data)


from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Sum
from .models import MatiereFusionDetail
from .serializers import MatiereFusionDetailSerializer
from rest_framework.permissions import IsAuthenticated

@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated ,IsAdminUserRole ])
def AddDetailMatiere(request):
    group_id = request.data.get('group')
    matiere_id = request.data.get('matiere')
    pourcentage = request.data.get('pourcentage')

    if not group_id or not matiere_id or pourcentage is None:
        return Response({'error': 'Tous les champs sont requis.'}, status=status.HTTP_400_BAD_REQUEST)

    # ✅ Vérifie si la matière est déjà ajoutée au groupe
    if MatiereFusionDetail.objects.filter(group_id=group_id, matiere_id=matiere_id).exists():
        return Response({'error': 'Cette matière est déjà présente dans ce groupe.'}, status=status.HTTP_400_BAD_REQUEST)

    # ✅ Calcule la somme actuelle des pourcentages
    total_pourcentage = MatiereFusionDetail.objects.filter(group_id=group_id).aggregate(
        total=Sum('pourcentage')
    )['total'] or 0

    if total_pourcentage + float(pourcentage) > 1.0:
        return Response({'error': 'La somme des pourcentages dépasse 1.0 (100%).'}, status=status.HTTP_400_BAD_REQUEST)

    # ✅ Sauvegarde si tout est valide
    serializer = MatiereFusionDetailSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({'data': 'Ajouté avec succès.'}, status=status.HTTP_201_CREATED)
    else:
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



@api_view(['GET' , 'PUT' , 'DELETE'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])    
def detailsGroupFussion(request , pk):
     if request.method == 'GET':
        dates=MatiereFusionDetail.objects.filter(group=pk)
        serializer=MatiereFusionDetailSerializer(dates, many=True)

        return  Response(serializer.data)
     elif  request.method == 'PUT':
          try:
             detail = MatiereFusionDetail.objects.get(pk=pk)
          except MatiereFusionDetail.DoesNotExist:
                return Response({'error': 'Détail non trouvé.'}, status=404)

          group_id = detail.group.id
          new_pourcentage = float(request.data.get('pourcentage', 0))
          new_matiere_id = request.data.get('matiere')

    # 🔁 Si on change de matière, on vérifie qu'elle n'existe pas déjà dans ce groupe
          if new_matiere_id and new_matiere_id != detail.matiere.nameOfMatiere:
              if MatiereFusionDetail.objects.filter(group_id=group_id, matiere_id=new_matiere_id).exclude(pk=pk).exists():
                 return Response({'error': 'Cette matière est déjà dans le groupe.'}, status=400)

    # 🔢 Calcul du total des pourcentages (en excluant l’ancien)
          total_autres = MatiereFusionDetail.objects.filter(group_id=group_id).exclude(pk=pk).aggregate(
             total=Sum('pourcentage')
                  )['total'] or 0

          if total_autres + new_pourcentage > 1:
            return Response({'error': 'Le total des pourcentages dépasse 1.'}, status=400)

    # ✅ Sauvegarde
          serializer = MatiereFusionDetailSerializer(detail, data=request.data, partial=True)
          if serializer.is_valid():
               serializer.save()
               return Response(serializer.data)
          return Response(serializer.errors, status=400)
     elif  request.method == 'DELETE':
          dates=MatiereFusionDetail.objects.filter(id=pk).first()
          dates.delete()
          return  Response({'data':'Succes'})
          
               
          

   






from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .models import ObservationValidation, Level
from .serializers import ObservationValidationSerializer

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.core.paginator import Paginator
from .models import ObservationValidation
from .serializers import ObservationValidationSerializer


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated , IsAdminUserRole])
def observation_validation_list(request):
    if request.method == 'GET':
        # Récupération des paramètres de requête
        page = request.query_params.get('page', 1)
        per_page = request.query_params.get('per_page', 10)
        level_id = request.query_params.get('level_id')
        search = request.query_params.get('search')

        # Construction de la queryset de base
        observations = ObservationValidation.objects.all().select_related('level').order_by('level__name')

        # Application des filtres
        if level_id:
            observations = observations.filter(level_id=level_id)
        
        if search:
            observations = observations.filter(
                Q(level__name__icontains=search) |
                Q(dicision__icontains=search)
            )

        # Pagination
        paginator = Paginator(observations, per_page)
        try:
            current_page = paginator.page(page)
        except:
            current_page = paginator.page(1)

        serializer = ObservationValidationSerializer(current_page, many=True)
        
        # Construction de la réponse paginée
        return Response({
            'data': serializer.data,
            'total': paginator.count,
            'page': current_page.number,
            'per_page': int(per_page),
            'total_pages': paginator.num_pages
        })

    elif request.method == 'POST':
        serializer = ObservationValidationSerializer(data=request.data)
        if serializer.is_valid():
            # Validation des bornes
            borne_inf = serializer.validated_data['borneInferieur']
            borne_sup = serializer.validated_data['borneSuperieur']
            
            if borne_inf >= borne_sup:
                return Response(
                    {"error": "La borne inférieure doit être strictement inférieure à la borne supérieure"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Vérification des chevauchements
            level_id = serializer.validated_data['level'].name
            overlapping = ObservationValidation.objects.filter(
                level_id=level_id,
                borneInferieur__lt=borne_sup,
                borneSuperieur__gt=borne_inf
            ).exists()
            
            if overlapping:
                return Response(
                    {"error": "Les bornes se chevauchent avec une autre observation pour ce niveau"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def observation_validation_detail(request, pk):
    try:
        observation = ObservationValidation.objects.get(pk=pk)
    except ObservationValidation.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = ObservationValidationSerializer(observation)
        return Response(serializer.data)

    elif request.method == 'PUT':
        serializer = ObservationValidationSerializer(observation, data=request.data)
        if serializer.is_valid():
            # Validation des bornes
            borne_inf = serializer.validated_data['borneInferieur']
            borne_sup = serializer.validated_data['borneSuperieur']
            
            if borne_inf >= borne_sup:
                return Response(
                    {"error": "La borne inférieure doit être strictement inférieure à la borne supérieure"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Vérification des chevauchements (exclure l'instance actuelle)
            level_id = serializer.validated_data['level'].name
            overlapping = ObservationValidation.objects.filter(
                level_id=level_id,
                borneInferieur__lt=borne_sup,
                borneSuperieur__gt=borne_inf
            ).exclude(pk=pk).exists()
            
            if overlapping:
                return Response(
                    {"error": "Les bornes se chevauchent avec une autre observation pour ce niveau"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        observation.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)



class LevelPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100





@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def level_list(request):
    try:
        levels = Level.objects.all().order_by('name')  # Toujours spécifier un ordering
        
        # Filtrage par recherche
        search = request.query_params.get('search', None)
        if search:
            levels = levels.filter(
                Q(name__icontains=search) |
                Q(language__name__icontains=search)
            ).distinct()
        
        # Pagination
        paginator = LevelPagination()
        result_page = paginator.paginate_queryset(levels, request)
        serializer = LevelAddSerializer(result_page, many=True, context={'request': request})
        
        return paginator.get_paginated_response(serializer.data)
    
    except Exception as e:
        return Response({
            'error': str(e)
        }, status=500)


   
          

# @api_view(['POST'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated , IsScolariteUserRole])
# def calculate_exam_all_classes(request):
#     branch = request.user.branch
#     print(branch)
#     codes = [c['id'] for c in request.data]
#     print(codes)
#     classes = Classes.objects.filter(departement__branch__nameBranch=branch, id__in=codes)
#     print(classes)
#     seasson = Seasson.objects.filter(status=True , branch=branch).first()
    

#     if not seasson:
#         return Response({'error': 'Session active introuvable'}, status=status.HTTP_404_NOT_FOUND)
#     print(classes.id)
#     all_results = {}

#     for getClass in classes:
#         print(f"\n🔍 Classe en cours : {getClass.code_class}")
#         level = getClass.level
#         print(level.name)

#         inscriptions = LanguageLevelSeassonEtudiant.objects.filter(
#             classOflearning=getClass.id,
#             seasson=seasson.id
#         ).values_list('idcodeInscrire', flat=True)

#         print(f"📋 Inscriptions trouvées : {list(inscriptions)}")

#         if not inscriptions.exists():
#             print("❌ Aucun étudiant inscrit dans cette classe.")
#             continue

#         matieres = MatiereLevel.objects.filter(level=level)
#         print(matieres.values_list("id"))
#         if not matieres.exists():
#             print("❌ Aucune matière trouvée pour ce niveau.")
#             continue

#         matiere_names = matieres.values_list('matiere__nameOfMatiere', flat=True)

#         pocedeMatiereFusioner = MatiereFusionDetail.objects.filter(
#             matiere__in=matiere_names,
#             group__level__name=level.name
#         )
#         print(pocedeMatiereFusioner)

#         results = {}

#         for i in inscriptions:
#             noteEtudiantInMatiere = ResultsOfMatiere.objects.filter(
#                 idInscrireEtudiant=i,
#                 seasson=seasson.id,
#                 matiereLevel__in=matieres.values_list('id', flat=True)
#             )
#             print(f"📊 Notes trouvées pour l'étudiant {i}: {noteEtudiantInMatiere}")
#             code = None  # On initialise code ici pour l'utiliser hors de la boucle

#             for result in noteEtudiantInMatiere:
#                 code = result.idInscrireEtudiant.code
#                 student_id = result.idInscrireEtudiant.id

#                 if code not in results:
#                     results[code] = {
#                         'code': code,
#                         'idClass': getClass.id,
#                         'session': seasson.id,
#                         'idInscription': student_id,
#                         'etudiant': result.etudiant.firstName,
#                         'language': result.matiereLevel.matiere.language.name,
#                         'matiers': [],
#                         'matiere_fusion_mapping': {}
#                     }

#                 student = results[code]  # Assure toujours que student est disponible ici

#                 note_valide = True
#                 validate_config = TeacherMatiereClassLevelMoyenneValidate.objects.filter(
#                     matiere__nameOfMatiere=result.matiereLevel.matiere.nameOfMatiere,
#                     classOflearning=getClass
#                 ).first()

#                 if validate_config and result.noteDevoir is not None:
#                     note_valide = result.noteDevoir >= validate_config.moyennValidate

#                 student['matiers'].append({
#                     'matiere': result.matiereLevel.matiere.nameOfMatiere,
#                     'note': result.noteDevoir,
#                     'noteTp': result.note_tp or 0,
#                     'invalid': not note_valide  # pour afficher la flèche plus tard
#                 })



#             # Vérification des matières ici
#             if not code or code not in results:
#                 continue

#             student = results[code]

#             matieres_etudiant = [m['matiere'] for m in student['matiers']]
#             matieres_du_niveau = list(matiere_names)
#             print(f"\n📝 Vérification des matières pour l’étudiant {student['code']}:")

#             print(f"🗂️  Matières attendues pour le niveau '{level.name}':")
#             for matiere in matiere_names:
#                 print(f"    - {matiere}")

#             print(f"\n📋 Matières et notes de l’étudiant {student['code']}:")
#             for m in student['matiers']:
#                 print(f"    - {m['matiere']} → Note: {m['note']} | TP: {m['noteTp']} | Invalid: {m['invalid']}")

#             # Optionnel : check missing
#             missing_matieres = [m for m in matiere_names if m not in [x['matiere'] for x in student['matiers']]]
#             if missing_matieres:
#                 print(f"\n⚠️ Matières manquantes pour l’étudiant {student['code']}: {missing_matieres}")

#             if not all(m in matieres_etudiant for m in matieres_du_niveau):
#                 print(f"⚠️ Étudiant {student['code']} n'a pas toutes les matières du niveau. Skipped.")
#                 continue

#             # Calculs
#             print(f"➡️ Traitement de l'étudiant {student['code']}")
#             compute_tasks(getClass, student, pocedeMatiereFusioner)
#             print(f"fussion matiere {student['matiere_fusion_mapping'] }")

#             notes = [m['note'] for m in student['matiers'] if m['note'] is not None]
#             student['Moyenne'] = round(sum(notes), 2) if notes else 0

#             student['observation'] = get_observation(
#                 student['Moyenne'], getClass, student['matiers'], student
#             )
#             student.pop('noteValider', None)
#             print( f"student  {student} ")
#             ExamResult.objects.update_or_create(
#                 student_code=student['code'],
#                 level=level.name,
#                 language=student['language'],
#                 class_name=getClass,
#                 seasson=seasson,
#                 defaults={
#                     'student_name': student['etudiant'],
#                     'moyenne': student['Moyenne'],
#                     'observation': student['observation'],
#                     'matieres': student['matiers'],
#                     'valider': student['valider'],
#                 }
#             )

#             all_results[getClass.code_class ] = list(results.values())
#             # all_results[getClass.id ] = list(results.values())
#             print(f"✅ Résultats pour la classe {getClass.code_class} : {all_results[getClass.code_class]}")

#     return Response({'message': 'Calcul terminé', 'resultats': all_results}, status=status.HTTP_200_OK)




@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated, IsScolariteUserRole])
def calculate_exam_all_classes(request , sessionId):
    try:
        branch = request.user.branch
        logger.info(f"🔧 Branche de l'utilisateur : {branch}")

        codes = [c['id'] for c in request.data]
        logger.info(f"📥 Codes des classes reçus : {codes}")

        classes = Classes.objects.filter(departement__branch__nameBranch=branch, id__in=codes)
        logger.info(f"🔍 Classes filtrées : {[c.code_class for c in classes]}")

        seasson = Seasson.objects.filter(id=sessionId, branch=branch).first()
        if not seasson:
            logger.error("❌ Aucune session active trouvée pour cette branche.")
            return Response({'error': 'Session active introuvable'}, status=status.HTTP_404_NOT_FOUND)

        all_results = {}

        for getClass in classes:
            logger.info(f"\n➡️ Traitement de la classe : {getClass.code_class}")
            level = getClass.level
            logger.info(f"📘 Niveau de la classe : {level.name}")

            inscriptions = LanguageLevelSeassonEtudiant.objects.filter(
                classOflearning=getClass.id,
                seasson=seasson.id
            ).values_list('idcodeInscrire', flat=True)

            if not inscriptions.exists():
                logger.warning(f"⚠️ Aucun étudiant inscrit pour la classe {getClass.code_class}")
                continue

            matieres = MatiereLevel.objects.filter(level=level)
            if not matieres.exists():
                logger.warning(f"❌ Aucune matière trouvée pour le niveau {level.name}")
                continue

            matiere_names = matieres.values_list('matiere__nameOfMatiere', flat=True)

            pocedeMatiereFusioner = MatiereFusionDetail.objects.filter(
                matiere__in=matiere_names,
                group__level__name=level.name
            )
            logger.debug(f"📚 Matières fusionnées possibles : {pocedeMatiereFusioner}")

            results = {}

            for i in inscriptions:
                noteEtudiantInMatiere = ResultsOfMatiere.objects.filter(
                    idInscrireEtudiant=i,
                    seasson=seasson.id,
                    matiereLevel__in=matieres.values_list('id', flat=True)
                )

                logger.info(f"📊 Notes trouvées pour l'étudiant {i}: {noteEtudiantInMatiere}")

                code = None

                for result in noteEtudiantInMatiere:
                    code = result.idInscrireEtudiant.code
                    student_id = result.idInscrireEtudiant.id

                    if code not in results:
                        results[code] = {
                            'code': code,
                            'idClass': getClass.id,
                            'session': seasson.id,
                            'idInscription': student_id,
                            'etudiant':f'{result.etudiant.firstName}  {result.etudiant.username}',
                            'language': result.matiereLevel.matiere.language.name,
                            'matiers': [],
                            'matiere_fusion_mapping': {}
                        }

                    student = results[code]

                    note_valide = True
                    validate_config = TeacherMatiereClassLevelMoyenneValidate.objects.filter(
                        matiere__nameOfMatiere=result.matiereLevel.matiere.nameOfMatiere,
                        classOflearning=getClass
                    ).first()

                    if validate_config and result.noteDevoir is not None:
                        note_valide = result.noteDevoir >= validate_config.moyennValidate

                    student['matiers'].append({
                        'matiere': result.matiereLevel.matiere.nameOfMatiere,
                        'note': result.noteDevoir,
                        'noteTp': result.note_tp or 0,
                        'invalid': not note_valide
                    })

                if not code or code not in results:
                    continue

                student = results[code]

                matieres_etudiant = [m['matiere'] for m in student['matiers']]
                matieres_du_niveau = list(matiere_names)

                missing_matieres = [m for m in matiere_names if m not in matieres_etudiant]
                if missing_matieres:
                    logger.warning(f"⚠️ Matières manquantes pour {student['code']} : {missing_matieres}")
                    continue

                logger.info(f"✅ Étudiant {student['code']} a toutes les matières. Calcul en cours...")

                compute_tasks(getClass, student, pocedeMatiereFusioner)
                logger.debug(f"🔄 Fusion matières : {student['matiere_fusion_mapping']}")

                notes = [m['note'] for m in student['matiers'] if m['note'] is not None]
                student['Moyenne'] = round(sum(notes), 2) if notes else 0

                student['observation'] = get_observation(
                    student['Moyenne'], getClass, student['matiers'], student
                )
                student.pop('noteValider', None)

                ExamResult.objects.update_or_create(
                    student_code=student['code'],
                    level=level.name,
                    language=student['language'],
                    class_name=getClass,
                    seasson=seasson,
                    defaults={
                        'student_name': student['etudiant'],
                        'moyenne': student['Moyenne'],
                        'observation': student['observation'],
                        'matieres': student['matiers'],
                        'valider': student['valider'],
                    }
                )

                all_results[getClass.code_class] = list(results.values())
                logger.info(f"✅ Résultats sauvegardés pour {getClass.code_class}.")

        return Response({'message': 'Calcul terminé', 'resultats': all_results}, status=status.HTTP_200_OK)

    except Exception as e:
        logger.exception(f"❌ Erreur inattendue pendant le calcul des examens : {str(e)}")
        return Response({'error': 'Erreur serveur'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def testd7s(request):
    noteEtudiantInMatiere = ResultsOfMatiere.objects.filter(
                idInscrireEtudiant=3,
                seasson=3,
            ).values_list("etudiant", "matiereLevel__matiere" ,"idInscrireEtudiant__code", "noteDevoir" , "note_tp" , "seasson__name")
    return Response(noteEtudiantInMatiere)
    


def compute_tasks(level_obj, student, matiereFussioner):
    print(f"🧠 Appel de compute_tasks pour {student['code']}")
    student.setdefault('matiers', [])
    student.setdefault('matiere_fusion_mapping', {})
    level = level_obj.level.name

    matiere_names = [m['matiere'] for m in student['matiers']]
    if not matiere_names:
        print("⚠️ Aucune matière à traiter.")
        return

    # 1️⃣ TASKS
    pourcentageTPTasks = TpMatiereLevl.objects.filter(
        matiere__nameOfMatiere__in=matiere_names,
        level=level
    )
    print(pourcentageTPTasks.values_list('matiere' , flat=True))

    if pourcentageTPTasks.exists():
        Tasks = 0
        for i in student['matiers']:
            print(i)
            print(f"matiere is  {i['matiere']}")
            for j in pourcentageTPTasks:
                
                if i['matiere'] == j.matiere.nameOfMatiere and i.get('noteTp') is not None:
                    print(f"tp Matiere is  {j.matiere.nameOfMatiere}")
                    Tasks += j.noteTp * i['noteTp']

        student['matiers'].append({
            'matiere': 'TASKS',
            'note': round(Tasks, 2)
        })

    # 2️⃣ Fusion des matières
    if matiereFussioner.exists():
        grouped = {}
        for item in matiereFussioner:
            group_name = item.group.nom_fusion
            grouped.setdefault(group_name, []).append(item)

        for group_name, items in grouped.items():
            note = 0
            matieres_to_remove = []
            invalid_fusion = False  # 🔺 Ici

            for i in items:
                for j in student['matiers']:
                    if i.matiere.nameOfMatiere == j['matiere']:
                        note += j['note']
                        # note += j['note'] * i.pourcentage

                        if i.isPresent and j['note'] <= 0:
                            invalid_fusion = True  # ❗️matière obligatoire non validée

                        matieres_to_remove.append(j['matiere'])
                        break

            student['matiers'].append({
                'matiere': group_name,
                'note': round(note, 2),
                'invalid': invalid_fusion  # ✅ flèche sur la ligne fusionnée
            })

            # Supprimer les matières fusionnées individuelles
            student['matiers'] = [
                m for m in student['matiers'] if m['matiere'] not in matieres_to_remove
            ]

            student['matiere_fusion_mapping'][group_name] = matieres_to_remove



    # 3️⃣ Nettoyage
    for matiere in student['matiers']:
        matiere.pop('noteTp', None)


def get_observation(moyenne, codeClass, matieres, student_dict):
    

    matieres_non_validées = []
    matiere_fusion_mapping = student_dict.get('matiere_fusion_mapping', {})
    print(f"print students dfuss in obse  {matiere_fusion_mapping}")
    for group_name, matieress in matiere_fusion_mapping.items():
        chercherMatiereObliger = MatiereFusionDetail.objects.filter(
           matiere__in=matieress,
            group__nom_fusion=group_name ,
             isPresent=True # ou group__code, selon ton modèle
    )
        print(f"il esit {chercherMatiereObliger}")
        if chercherMatiereObliger.exists() :
             print("entrer ")
           
             for i in  chercherMatiereObliger:
                  getNoteMatiereObliger=ResultsOfMatiere.objects.filter(idInscrireEtudiant=student_dict['idInscription'] ,matiereLevel__matiere__nameOfMatiere=i.matiere.nameOfMatiere , seasson=student_dict['session']).first()
                  if getNoteMatiereObliger:
                       print("entrer ivi   ")
            
                       if i.matiere.nameOfMatiere==getNoteMatiereObliger.matiereLevel.matiere.nameOfMatiere:
                          print("entrer ivi  000 ")
                          if getNoteMatiereObliger.noteDevoir <= 0:
                            print("entrer ivi  000 ")
                            student_dict['valider'] = False
                            return "Failed"
                            
                       
    
    for matiere in matieres:
        matiere_name = matiere.get('matiere')
        matiere_note = matiere.get('note')

    
        
        moyenne_validate = TeacherMatiereClassLevelMoyenneValidate.objects.filter(
                matiere__nameOfMatiere=matiere_name,
                classOflearning__code_class=codeClass.code_class,
            ).first()
        print(moyenne_validate)

        if moyenne_validate and isinstance(matiere_note, (int, float)):
                if matiere_note < moyenne_validate.moyennValidate:
                    matieres_non_validées.append(matiere_name)
    print(matieres_non_validées)
    if  len(matieres_non_validées) == 0:
        print('no matiere nest pas valider')
        print(f"la moyenne  {moyenne} ")
        print(f"Level: {codeClass.level.name}, Moyenne: {moyenne} ({type(moyenne)})")
        all_obs = ObservationValidation.objects.filter(level="A")
        print(all_obs)
        obs = ObservationValidation.objects.filter(
        level=codeClass.level.name,
        borneInferieur__lte=moyenne,
        borneSuperieur__gte=moyenne
    ).first()
        print(f"Résultat forcé : {obs}")
        print(f'obs {obs}')
        if obs:
            student_dict['valider'] = True
            return obs.dicision

        student_dict['valider'] = False
        return "Failed"
    else :
          print('il exist matiere nest pas valider')
          student_dict['valider'] = False
          return "Failed"
   






     

     
        


# @api_view(['GET'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated])
# def detailsStudents(request):
#      branch=request.user.branch
#      seasson=Seasson.objects.filter(status=True).first()
#      if not seasson:
#           return Response({'data':'Session nest Pas Ouvert'})
#      allStudents=InscrireEtudiantLanguage.objects.filter(branch=branch)
#      allStudents=LanguageLevelSeassonEtudiant.objects.filter(seasson=seasson.id ,idcodeInscrire__in=allStudents.values_list('id' , flat=True)).select_related('idcodeInscrire')
#      serializer=SerializerDetailsStudents(allStudents , many=True)
#      return Response(serializer.data)



@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def studentDetail(request , pk , code , session , language):
     if pk:
        #   sesson=Seasson.objects.filter(status=True).first()
        #   if not sesson :
        #        return  Response({'data':'Session Nest Pas Trouver '} , status=status.HTTP_404_NOT_FOUND)
          std=Etudiant.objects.filter(id=pk).first()
          if not std :
               return  Response({'data':'Students Nest Pas Trouver '} , status=status.HTTP_404_NOT_FOUND)
          
          codeInscrire=InscrireEtudiantLanguage.objects.filter(language=language , branch=request.user.branch , code=code , etudiant=std.id).first()
          if not codeInscrire :
               return  Response({'data':'etudiant est na trouver inscrire ou erreur est produit lors de recherche '} , status=status.HTTP_404_NOT_FOUND)
          classes=LanguageLevelSeassonEtudiant.objects.filter(idcodeInscrire=codeInscrire.id  ,  seasson=session)
          print(classes)
          serializers=serializersStdDetailAc(classes , many=True)
          return Response(serializers.data)


# @api_view(['GET'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated])
# def detailsStudentSession(request , pk , code , session):
#      if pk:
#           sesson=Seasson.objects.filter(id=session).first()
#           if not sesson :
#                return  Response({'data':'Session Nest Pas Trouver '} , status=status.HTTP_404_NOT_FOUND)
#           std=Etudiant.objects.filter(id=pk).first()
#           if not std :
#                return  Response({'data':'Students Nest Pas Trouver '} , status=status.HTTP_404_NOT_FOUND)
          
#           codeInscrire=InscrireEtudiantLanguage.objects.filter(branch=request.user.branch , code=code , etudiant=std.id).first()
#           if not codeInscrire :
#                return  Response({'data':'etudiant est na trouver inscrire ou erreur est produit lors de recherche '} , status=status.HTTP_404_NOT_FOUND)
#         #   classes=LanguageLevelSeassonEtudiant.objects.filter(seasson=sesson.id , idcodeInscrire=codeInscrire.id )
#           classes=LanguageLevelSeassonEtudiant.objects.filter(idcodeInscrire=codeInscrire.id )
#           print(classes)
#           serializers=serializersStdDetail(classes , many=True)
#           return Response(serializers.data)
     



     


@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def detailsStudentSession(request, pk, code, session , language):
    # Validation des paramètres
    if not pk:
        return Response({'data': 'ID étudiant manquant'}, status=status.HTTP_400_BAD_REQUEST)

    # Vérification de la session
    session_obj = Seasson.objects.filter(id=session).first()
    if not session_obj:
        return Response({'data': 'Session non trouvée'}, status=status.HTTP_404_NOT_FOUND)

    # Récupération de l'étudiant
    student = Etudiant.objects.filter(id=pk).first()
    if not student:
        return Response({'data': 'Étudiant non trouvé'}, status=status.HTTP_404_NOT_FOUND)

    # Vérification de l'inscription
    registration = InscrireEtudiantLanguage.objects.filter(
        branch=request.user.branch,
        code=code,
        etudiant=student.id,
        language=language
    ).first()

    if not registration:
        return Response(
            {'data': 'Étudiant non inscrit ou erreur lors de la recherche'},
            status=status.HTTP_404_NOT_FOUND
        )

    # Récupération des classes avec optimisation des requêtes
    class_records = LanguageLevelSeassonEtudiant.objects.filter(
        idcodeInscrire=registration.id
    ).select_related(
        'idcodeInscrire__etudiant',
        'classOflearning',
        'classOflearning__time'
    )

    # Structure de réponse personnalisée
    response_data = {
        'student_info': {
            'id': student.id,
            'firstName': student.firstName,
            'surname': student.username,
            'dateOfBirth': student.dateofBirth,
            'gender': student.gender,
            'phone': student.phone,
            'profession': student.yourProfession,
            'address': student.livein,
            'medicalIssues': student.medicalissues,
            'photo': (student.photo) if student.photo else None,
            'signature': (student.condition) if student.condition else None,
            'date': student.date
        },
        'classes': [
            {
                'idLevelInscrire': record.id,
                'class': record.classOflearning.code_class if record.classOflearning else None,
                'time': record.classOflearning.time.codeTime if record.classOflearning and record.classOflearning.time else None,
                'session': session_obj.name
            }
            for record in class_records
        ],
        'code': code,
        'session_id': session
    }
    print(f"Response data: {response_data}")

    return Response(response_data)
from django.core.files.uploadedfile import InMemoryUploadedFile
from django.db import transaction


from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework import status
from django.db import transaction
from django.core.files.uploadedfile import InMemoryUploadedFile
from django.utils import timezone
from django.core.exceptions import ValidationError
import logging
from .models import Etudiant, LanguageLevelSeassonEtudiant, Classes
from .serializers import EtudiantSerializer, LanguageLevelSeassonEtudiantUpdateSerializer
from .utils import upload_to_bunnycdn

logger = logging.getLogger(__name__)

@api_view(['PUT'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated, IsScolariteUserRole])
def handelUpdateDetailsStudent(request):
    try:
        print("Données reçues:", request.data)
        print("Fichiers reçus:", request.FILES)

        # 1. Validation des champs obligatoires
        required_fields = ['id', 'firstName', 'username', 'dateofBirth', 'gender', 'phone']
        if any(field not in request.data for field in required_fields):
            return Response({'error': 'Champs obligatoires manquants'}, status=status.HTTP_400_BAD_REQUEST)

        # 2. Récupération de l'étudiant
        etudiant = Etudiant.objects.filter(id=request.data.get('id')).first()
        if not etudiant:
            return Response({'error': 'Étudiant non trouvé'}, status=status.HTTP_404_NOT_FOUND)

        # 3. Préparation des données
        data = {
            'firstName': request.data['firstName'],
            'username': request.data['username'],
            'dateofBirth': request.data['dateofBirth'],
            'gender': request.data['gender'],
            'phone': request.data['phone'],
            'time': request.data.get('time'),
            'yourProfession': request.data.get('yourProfession'),
            'livein': request.data.get('livein'),
            'medicalissues': request.data.get('medicalissues'),
        }

        # 4. Gestion de la photo
        try:
            photo_list = request.FILES.getlist('photo')
            if photo_list:
                photo_file = next((f for f in reversed(photo_list) if isinstance(f, InMemoryUploadedFile)), None)
                if photo_file:
                    print("Upload nouvelle photo...")
                    if etudiant.photo:
                        print("Suppression ancienne photo...")
                        # delete_from_bunnycdn(etudiant.photo)
                    photo_url = upload_to_bunnycdn(photo_file, folder='photos')
                    print("URL photo générée:", photo_url)
                    data['photo'] = photo_url
            elif isinstance(request.data.get('photo'), str):
                print("Photo fournie comme URL:", request.data.get('photo'))
                data['photo'] = request.data['photo']
            else:
                print("Conservation photo existante")
                data['photo'] = etudiant.photo
        except Exception as e:
            logger.error(f"Erreur photo: {str(e)}", exc_info=True)
            return Response({'error': f"Erreur photo: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        # 5. Gestion de la condition (signature)
        try:
            condition_list = request.FILES.getlist('condition')
            if condition_list:
                condition_file = next((f for f in reversed(condition_list) if isinstance(f, InMemoryUploadedFile)), None)
                if condition_file:
                    if not condition_file.name.lower().endswith('.png'):
                        return Response({'error': 'Le fichier condition doit être une image PNG'}, 
                                      status=status.HTTP_400_BAD_REQUEST)
                    print("Upload nouvelle condition...")
                    if etudiant.condition:
                        print("Suppression ancienne condition...")
                        # delete_from_bunnycdn(etudiant.condition)
                    condition_url = upload_to_bunnycdn(condition_file, folder='conditions')
                    print("URL condition générée:", condition_url)
                    data['condition'] = condition_url
            elif isinstance(request.data.get('condition'), str):
                print("Condition fournie comme URL:", request.data.get('condition'))
                data['condition'] = request.data['condition']
            else:
                print("Conservation condition existante")
                data['condition'] = etudiant.condition
        except Exception as e:
            logger.error(f"Erreur condition: {str(e)}", exc_info=True)
            return Response({'error': f"Erreur signature: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        # 6. Mise à jour transactionnelle
        with transaction.atomic():
            print("Mise à jour de l'étudiant...")
            serializer = EtudiantSerializer(etudiant, data=data, partial=True)
            if not serializer.is_valid():
                print("Erreurs de sérialisation:", serializer.errors)
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            
            etudiant = serializer.save()

            # 7. Mise à jour du niveau de langue
            print("Mise à jour du niveau...")
            level = LanguageLevelSeassonEtudiant.objects.filter(
                # idcodeInscrire__id=request.data.get('idInsrire'),
                id=request.data.get('idLevelInscrire')
            ).first()

            if not level:
                raise serializers.ValidationError('Niveau ou inscription non trouvé')
            
            classLanguage = level.classOflearning.level.language.name
            verifyLanguageNewClass = Classes.objects.filter(
                code_class=request.data.get('classOflearning'),
                departement__branch__nameBranch=request.user.branch,
                level__language=classLanguage, 
                time__codeTime=request.data.get('time')
            ).first()

            if not verifyLanguageNewClass:
                raise serializers.ValidationError("Classe non trouvée")

            level_serializer = LanguageLevelSeassonEtudiantUpdateSerializer(
                level,
                data={
                    'classOflearning': verifyLanguageNewClass.id,
                    'idcodeInscrire': request.data.get('idInsrire'),
                    'seasson': level.seasson.id,
                    'date': timezone.now().date()
                }
            )

            if not level_serializer.is_valid():
                print("Erreurs niveau:", level_serializer.errors)
                raise serializers.ValidationError(level_serializer.errors)

            level_serializer.save()

        print("Mise à jour réussie!")
        return Response({
            'message': 'Mise à jour réussie',
            'student': serializer.data,
            'level': level_serializer.data
        }, status=status.HTTP_200_OK)

    except Exception as e:
        logger.error(f"Erreur globale: {str(e)}", exc_info=True)
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        
# @api_view(['PUT'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated, IsScolariteUserRole])
# def handelUpdateDetailsStudent(request):
#     try:
#         print("Handling update for student:", request.data)
#         required_fields = ['id', 'firstName', 'username', 'dateofBirth', 'gender', 'phone']
#         if any(field not in request.data for field in required_fields):
#             return Response({'error': 'Champs obligatoires manquants'}, status=status.HTTP_400_BAD_REQUEST)

#         etudiant = Etudiant.objects.filter(id=request.data.get('id')).first()
#         if not etudiant:
#             return Response({'error': 'Étudiant non trouvé'}, status=status.HTTP_404_NOT_FOUND)

#         data = {
#             'firstName': request.data['firstName'],
#             'username': request.data['username'],
#             'dateofBirth': request.data['dateofBirth'],
#             'gender': request.data['gender'],
#             'phone': request.data['phone'],
#             'time': request.data.get('time'),
#             'yourProfession': request.data.get('yourProfession'),
#             'livein': request.data.get('livein'),
#             'medicalissues': request.data.get('medicalissues'),
#         }

#         # 🔵 Gestion de la photo (si envoyée)
       

# # Photo
#         try:
#             photo_list = request.FILES.getlist('photo')
#             if photo_list:
#                 # Prend le dernier fichier envoyé
#                 photo_file = next((f for f in reversed(photo_list) if isinstance(f, InMemoryUploadedFile)), None)
#                 if photo_file:
#                     photo_url = upload_to_bunnycdn(photo_file, folder='photos')
#                     data['photo'] = photo_url
#             elif isinstance(request.data.get('photo'), str) and request.data.get('photo') != str(etudiant.photo):
#                 data['photo'] = request.data['photo']
#             else:
#                 data['photo'] = etudiant.photo
#         except Exception as e:
#             return Response({'error': f"Erreur photo: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)



#         # 🔵 Gestion de la signature (condition) — doit être PNG uniquement si présente
#         # Signature
#         try:
#             condition_list = request.FILES.getlist('condition')
#             if condition_list:
#                 condition_file = next((f for f in reversed(condition_list) if isinstance(f, InMemoryUploadedFile)), None)
#                 if condition_file:
#                     if not condition_file.name.lower().endswith('.png'):
#                         return Response({'error': 'Le fichier condition doit être une image PNG'}, 
#                                         status=status.HTTP_400_BAD_REQUEST)
#                     condition_url = upload_to_bunnycdn(condition_file, folder='conditions')
#                     data['condition'] = condition_url
#             elif isinstance(request.data.get('condition'), str) and request.data.get('condition') != str(etudiant.condition):
#                 data['condition'] = request.data['condition']
#             else:
#                 data['condition'] = etudiant.condition
#         except Exception as e:
#             return Response({'error': f"Erreur signature: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)



#         # 🔁 Mise à jour transactionnelle
#         with transaction.atomic():
#             serializer = EtudiantSerializer(etudiant, data=data, partial=True)
#             if not serializer.is_valid():
#                 return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
#             serializer.save()

#             # Mise à jour du niveau
#             level = LanguageLevelSeassonEtudiant.objects.filter(
#                 idcodeInscrire__id=request.data.get('idInsrire'),
#                 id=request.data.get('idLevelInscrire')
#             ).first()

#             if not level:
#                 raise serializers.ValidationError('Niveau ou inscription non trouvé')

#             classLanguage = level.classOflearning.level.language.name
#             verifyLanguageNewClass = Classes.objects.filter(
#                 code_class=request.data.get('classOflearning'),
#                 departement__branch__nameBranch=request.user.branch,
#                 level__language=classLanguage, 
#                 time__codeTime=request.data.get('time')
#             ).first()

#             if not verifyLanguageNewClass:
#                 raise serializers.ValidationError("Classe non trouvée")

#             level_serializer = LanguageLevelSeassonEtudiantUpdateSerializer(
#                 level,
#                 data={
#                     'classOflearning': verifyLanguageNewClass.id,
#                     'idcodeInscrire': request.data.get('idInsrire'),
#                     'seasson': level.seasson.id,
#                     'date': timezone.now().date()
#                 }
#             )

#             if not level_serializer.is_valid():
#                 raise serializers.ValidationError(level_serializer.errors)

#             level_serializer.save()

#         return Response({
#             'message': 'Mise à jour réussie',
#             'student': serializer.data,
#             'level': level_serializer.data
#         }, status=status.HTTP_200_OK)

#     except Exception as e:
#         logger.error(f"Erreur mise à jour étudiant: {str(e)}", exc_info=True)
#         return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

          
@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])    
def detailsStudents(request):
     branch=request.user.branch
     seasson=Seasson.objects.filter(status=True).first()
     if not seasson:
          return Response({'data':'Session nest Pas trouver'})
     allStudents=InscrireEtudiantLanguage.objects.filter(branch=branch)
     allStudents=LanguageLevelSeassonEtudiant.objects.filter(seasson=seasson.id ,idcodeInscrire__in=allStudents.values_list('id' , flat=True)).select_related('idcodeInscrire')
     serializer=SerializerDetailsStudents(allStudents , many=True)
     return Response(serializer.data)
     
     


@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])    
def sessions(request):
        seasson=Seasson.objects.all()
        serializers=SeassonSerializers(seasson , many=True)
        return  Response(serializers.data) 




from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.permissions import IsAuthenticated
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger

# @api_view(['GET'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated])  
# def detailsStudentsSession(request, session):
#     # Récupération de la session
#     seasson = Seasson.objects.filter(id=session).first()
#     if not seasson:
#         return Response({'error': 'Session non trouvée'}, status=404)
    
#     # Récupération des paramètres de pagination
#     page = request.GET.get('page', 1)
#     page_size = int(request.GET.get('page_size', 10))
    
#     # Construction de la requête de base
#     branch_students = InscrireEtudiantLanguage.objects.filter(branch=request.user.branch)
#     queryset = LanguageLevelSeassonEtudiant.objects.filter(
#         seasson=seasson.id,
#         idcodeInscrire__in=branch_students.values_list('id', flat=True)
#     ).order_by('id')  # Tri important pour la pagination
    
#     # Pagination
#     paginator = Paginator(queryset, page_size)
#     try:
#         students_page = paginator.page(page)
#     except PageNotAnInteger:
#         students_page = paginator.page(1)
#     except EmptyPage:
#         students_page = paginator.page(paginator.num_pages)
    
#     # Sérialisation
#     serializer = SerializerDetailsStudents(students_page, many=True)
    
#     return Response({
#         'count': paginator.count,
#         'page_size': page_size,
#         'current_page': students_page.number,
#         'total_pages': paginator.num_pages,
#         'results': serializer.data
#     })

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])  
def getStudentByName(request , name):
     branch=request.user.branch
     std=Etudiant.objects.filter(firstName=name).first()
     if not std:
          return Response({'data':'Etudiant nest Pas trouver'})
     allStudents=InscrireEtudiantLanguage.objects.filter(branch=branch , etudiant=std.id)
     allStudents=LanguageLevelSeassonEtudiant.objects.filter(idcodeInscrire__in=allStudents.values_list('id' , flat=True)).select_related('idcodeInscrire')
     serializer=SerializerDetailsStudents(allStudents , many=True)
     return Response(serializer.data)



@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])  
def getStudentBySession(request , session , code):
     branch=request.user.branch
     seasson = Seasson.objects.filter(id=session).first()
     if not seasson:
        return Response({'error': 'Session non trouvée'}, status=404)
    #  std=Etudiant.objects.filter(firstName=).first()
    #  if not std:
    #       return Response({'data':'Etudiant nest Pas trouver'})
     allStudents=InscrireEtudiantLanguage.objects.filter(branch=branch , code=code)
     allStudents=LanguageLevelSeassonEtudiant.objects.filter(seasson=seasson.id,idcodeInscrire__in=allStudents.values_list('id' , flat=True)).select_related('idcodeInscrire')
     serializer=SerializerDetailsStudents(allStudents , many=True)
     return Response(serializer.data)





@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])  
def getMatiereFromLevelClassTeacherBranch(request, code):
     if code:
          teacherEmail=request.user.email
          getClass=Classes.objects.filter(id=code).first()
          if not getClass:
            return Response({'data':'Class nest Pas Trouver'} , status=status.HTTP_404_NOT_FOUND)
          getTeacher=Teacher.objects.filter(email=teacherEmail).first()
          if not  getTeacher:
               return Response({'data':'Enseignant nest Pas Trouver'} , status=status.HTTP_404_NOT_FOUND)
          teacherBranch=TeacherBranch.objects.filter(teacherId=getTeacher.id ,branchName=getClass.departement.branch.nameBranch).first()
          if not  teacherBranch:
               return Response({'data':'Enseignant nest Pas Trouver dans le branch '} , status=status.HTTP_404_NOT_FOUND)
          classAssocie=GroupClassAssocieAuTeacher.objects.filter(className=getClass.id , teacher=getTeacher.id).first()
          if not  classAssocie:
               return Response({'data':'Class  nest Pas Associe au teacher '} , status=status.HTTP_404_NOT_FOUND)
          getMatier=TeacherMatiere.objects.filter(branchteacher=teacherBranch.id ,classe=getClass.id)
          print(getMatier)
          serializer=TeacherMatiereSerializer(getMatier , many=True)
          return Response(serializer.data)


# @api_view(['GET'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated , IsScolariteUserRole])  
# def getMatiereFromLevelClassPreTeacherBranch(request, code):
#      if code:
#           branch=request.user.branch
#           getClass=Classes.objects.filter(id=code).first()
#           if not getClass:
#             return Response({'data':'Class nest Pas Trouver'} , status=status.HTTP_404_NOT_FOUND)
          
#           teacherBranch=TeacherBranch.objects.filter(branchName=getClass.departement.branch.nameBranch).first()
#           if not  teacherBranch:
#                return Response({'data':'Enseignant nest Pas Trouver dans le branch '} , status=status.HTTP_404_NOT_FOUND)
#           classAssocie=GroupClassAssocieAuTeacher.objects.filter(className=getClass.id).first()
#           if not  classAssocie:
#                return Response({'data':'Class  nest Pas Associe au teacher '} , status=status.HTTP_404_NOT_FOUND)
#           getMatier=TeacherMatiere.objects.filter(branchteacher=teacherBranch.id ,classe=getClass.id)
#           print(getMatier)
#           serializer=TeacherMatiereSerializer(getMatier , many=True)
#           return Response(serializer.data)


@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])  
def getMatiereFromTeacherLevelClassPreTeacherBranch(request, code , name):
     if code:
          branch=request.user.branch
          getClass=Classes.objects.filter(id=code).first()
          if not getClass:
            return Response({'data':'Class nest Pas Trouver'} , status=status.HTTP_404_NOT_FOUND)
          teacher=Teacher.objects.filter(fullname=name).first()
          if not teacher:
               return Response({'data':'Enseignant nest Pas Trouver '} , status=status.HTTP_404_NOT_FOUND)
          teacherBranch=TeacherBranch.objects.filter(branchName=getClass.departement.branch.nameBranch ,teacherId=teacher.id ).first()
          if not  teacherBranch:
               return Response({'data':'Enseignant nest Pas Trouver dans le branch '} , status=status.HTTP_404_NOT_FOUND)
          classAssocie=GroupClassAssocieAuTeacher.objects.filter(className=getClass.id ,teacher=teacher.id).first()
          if not  classAssocie:
               return Response({'data':'Class  nest Pas Associe au teacher '} , status=status.HTTP_404_NOT_FOUND)
          getMatier=TeacherMatiere.objects.filter(branchteacher=teacherBranch.id ,classe=getClass.id)
          print(getMatier)
          serializer=TeacherMatiereSerializer(getMatier , many=True)
          return Response(serializer.data)

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])  
def getMatierePourLevelClassPreTeacherBranch(request, code):
     if code:
          getClass=Classes.objects.filter(id=code).first()
          if not getClass:
            return Response({'data':'Class nest Pas Trouver'} , status=status.HTTP_404_NOT_FOUND)
          teacher=Teacher.objects.filter(email=request.user.email).first()
          if not  teacher:
               return Response({'data':'Teacher nest Pas Trouver'} , status=status.HTTP_404_NOT_FOUND)
          teacherBranch=TeacherBranch.objects.filter(branchName=getClass.departement.branch.nameBranch , teacherId=teacher.id).first()
          if not  teacherBranch:
               return Response({'data':'Enseignant nest Pas Trouver dans le branch '} , status=status.HTTP_404_NOT_FOUND)
          classAssocie=GroupClassAssocieAuTeacher.objects.filter(className=getClass.id ,teacher=teacher.id).first()
          if not  classAssocie:
               return Response({'data':'Class  nest Pas Associe au teacher '} , status=status.HTTP_404_NOT_FOUND)
          getMatier=TeacherMatiere.objects.filter(branchteacher=teacherBranch.id ,classe=getClass.id)
          print(getMatier)
          serializer=TeacherMatiereSerializer(getMatier , many=True)
          return Response(serializer.data)
          


          
@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])  
def verifyMatierePossedeTps(request, selectedMatiere, classe):
    verifyMatiere = Matiere.objects.filter(nameOfMatiere=selectedMatiere).first()
    if not verifyMatiere:
        return Response({'data': 'Error'})

    classes = Classes.objects.filter(id=classe).first()
    if not classes:
        return Response({'data': 'Error'})

    levelMatiere = TpMatiereLevl.objects.filter(
        matiere=verifyMatiere.nameOfMatiere,  # Ici on cherche par le name, pas l'ID
        level=classes.level.name
    ).first()

    if levelMatiere:
        return Response({'data': True})
    return Response({'data': False})

     
     
     

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])  
def getMoyenneClassValidationFromTeacher(request):
     print(request.user.email)
     teacher=Teacher.objects.filter(email=request.user.email).first()
     print(teacher)
     if not teacher:
          return  Response({'data': 'teacher nest pas trouver ou error lors de recuperation ....'}, status=404)
     teacherInBranch=TeacherBranch.objects.filter(teacherId=teacher.id).first()
    

     grpClass=GroupClassAssocieAuTeacher.objects.filter(teacher=teacher.id).values_list('className' , flat=True)
     teacherMatiere=TeacherMatiere.objects.filter(branchteacher=teacherInBranch.id).values_list('matiere' , flat=True)
     classMatiere=TeacherMatiereClassLevelMoyenneValidate.objects.filter(classOflearning__in=grpClass , matiere__in=teacherMatiere)
     serializer=TeacherMatiereClassLevelMoyenneValidateSerializerGet(classMatiere, many=True)
     return Response(serializer.data)

     

@api_view(['PUT'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def updateMoyenneClassValidation(request, pk):
    try:
        obj = TeacherMatiereClassLevelMoyenneValidate.objects.get(id=pk)
    except TeacherMatiereClassLevelMoyenneValidate.DoesNotExist:
        return Response({'data': 'Objet introuvable'}, status=404)

    serializer = TeacherMatiereClassLevelMoyenneValidateSerializer(obj, data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({'data': 'Mise à jour réussie'})
    return Response({'data': serializer.errors}, status=400)


@api_view(['DELETE'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def deleteMoyenneClassValidation(request, pk):
    try:
        obj = TeacherMatiereClassLevelMoyenneValidate.objects.get(id=pk)
        obj.delete()
        return Response({'data': 'Suppression réussie'})
    except TeacherMatiereClassLevelMoyenneValidate.DoesNotExist:
        return Response({'data': 'Objet introuvable'}, status=404)



# @api_view(['GET'])
# def get_years_seasson_count_seasson(request):
#      results = (
#         Seasson.objects
#         .values('annee')
#         .annotate(count=Count('id'))
#         .order_by('annee')
#     )
#      return Response(results)
from django.db.models import Count
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.db.models.functions import Lower

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def get_years_seasson_count_seasson(request):
    # Récupération des paramètres de requête
    search = request.query_params.get('search', '').strip()
    ordering = request.query_params.get('ordering', 'annee')
    
    # Construction de la requête de base
    queryset = (
        Seasson.objects.filter(branch=request.user.branch)
        .values('annee')
        .annotate(count=Count('id'))
    )
    
    # Application du filtre de recherche
    if search:
        queryset = queryset.filter(annee__icontains=search)
    
    # Application du tri
    if ordering.startswith('-'):
        order_field = ordering[1:]
        if order_field == 'annee':
            queryset = queryset.order_by('-annee')
        elif order_field == 'count':
            queryset = queryset.order_by('-count')
    else:
        if ordering == 'annee':
            queryset = queryset.order_by('annee')
        elif ordering == 'count':
            queryset = queryset.order_by('count')
    
    # Pagination
    paginator = PageNumberPagination()
    paginator.page_size = request.query_params.get('page_size', 10)  # Taille par défaut
    paginator.page_size_query_param = 'page_size'
    
    result_page = paginator.paginate_queryset(queryset, request)
    
    # Construction de la réponse paginée
    response_data = {
        'count': paginator.page.paginator.count,
        'next': paginator.get_next_link(),
        'previous': paginator.get_previous_link(),
        'results': list(result_page)
    }
    
    return Response(response_data)


@api_view(['GET'])
# @authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def get_seasons_by_year(request , year):
     results = (
        Seasson.objects.filter(annee=year , branch=request.user.branch)
    )
     serializers=SeassonSerializers(results , many=True)
     return Response(serializers.data)


@api_view(['GET'])
def getTime(request):
     get_time=Time.objects.all()
     timeSerializer=TimeSerializer(get_time , many=True)
     return Response(timeSerializer.data)


@api_view(['GET'])
def getLangue(request):
     getLangue=Language.objects.all()
     timeSerializer=LanguageSerializer(getLangue , many=True)
     return Response(timeSerializer.data)



from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from django.db import transaction


def lastNumber(langue ,branch ) :
    with transaction.atomic():
        # Lock les lignes concernées pour éviter la concurrence
        inscriptions = (
            InscrireEtudiantLanguage.objects
            .select_for_update()
            .filter(language=langue, branch=branch)
            .exclude(code__isnull=True)
            .exclude(code__exact='')
            .annotate(code_int=Cast('code', output_field=IntegerField()))
        )

        # Prendre le code le plus grand
        last_code = inscriptions.aggregate(Max('code_int'))['code_int__max']
        new_code = last_code  if last_code else 0

        return new_code
    

@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def inscrire_etudiant_archive(request):
    if request.method != 'POST':
        return Response({'error': 'Méthode non autorisée'}, status=status.HTTP_405_METHOD_NOT_ALLOWED)

    required_fields = [
        'firstName', 'username', 'dateofBirth', 'gender', 'classe', 'phone', 'time',
        'yourProfession', 'livein', 'medicalissues', 'id', 'session', 'language'
    ]

    missing_fields = [field for field in required_fields if not request.data.get(field)]
    if missing_fields:
        return Response({'error': f'Données manquantes : {", ".join(missing_fields)}'}, status=status.HTTP_400_BAD_REQUEST)

    if 'photo' not in request.FILES :
        return Response({'error': 'Le fichier photo  est manquant.'}, status=status.HTTP_400_BAD_REQUEST)
    
   
    
    
    try:
        with transaction.atomic():
            # Extraire les données
            firstName = request.data.get('firstName')
            username = request.data.get('username')
            dateofBirth = request.data.get('dateofBirth')
            gender = request.data.get('gender')
            classe_code = request.data.get('classe')
            phone = request.data.get('phone')
            time = request.data.get('time')
            yourProfession = request.data.get('yourProfession')
            livein = request.data.get('livein')
            medicalissues = request.data.get('medicalissues')
            code = request.data.get('id')
            session_id = request.data.get('session')
            language_name = request.data.get('language')
            branch_name = request.user.branch

           
            photo = request.FILES['photo']
            photo_url = upload_to_bunnycdn(photo, folder='photos') 
            condition = None


            lastnumberIs=lastNumber(language_name ,branch_name)
            if int(code) >=lastnumberIs:
                return Response({
                    'data':'le code que vous choisir et depasse le nombre de etudiant inscrire'
                } , status=404)

            # Vérifier unicité
            if Etudiant.objects.filter(firstName=firstName, username=username).exists():
                return Response({'error': "Un étudiant avec ce nom d'utilisateur existe déjà."}, status=status.HTTP_400_BAD_REQUEST)

            # Récupérer les objets liés
            try:
                session = Seasson.objects.get(id=session_id)
            except Seasson.DoesNotExist:
                return Response({'error': "Session introuvable."}, status=status.HTTP_404_NOT_FOUND)

            try:
                language_obj = Language.objects.get(name=language_name)
            except Language.DoesNotExist:
                return Response({'error': "Langue non trouvée."}, status=status.HTTP_404_NOT_FOUND)

            try:
                branch_obj = Branch.objects.get(nameBranch=branch_name)
            except Branch.DoesNotExist:
                return Response({'error': "Branch non trouvé."}, status=status.HTTP_404_NOT_FOUND)

            # Trouver la classe
            classe = Classes.objects.filter(
                code_class=classe_code,
                time=time,
                departement__branch__nameBranch=branch_name,
                level__language__name=language_name
            ).first()

            if not classe:
                return Response({'error': f"Classe {classe_code} non trouvée pour le branch {branch_name} et langue {language_name}."},
                                status=status.HTTP_404_NOT_FOUND)

            # Créer l'étudiant
            etudiant_data = {
                'firstName': firstName,
                'username': username,
                'dateofBirth': dateofBirth,
                'gender': gender,
                'phone': phone,
                'yourProfession': yourProfession,
                'livein': livein,
                'medicalissues': medicalissues,
                'photo': photo_url,
                'condition': None
            }

            etudiant_serializer = EtudiantSerializer(data=etudiant_data)
            if not etudiant_serializer.is_valid():
                return Response({'error': 'Erreur de validation des données de l’étudiant.', 'details': etudiant_serializer.errors},
                                status=status.HTTP_400_BAD_REQUEST)

            etudiant = etudiant_serializer.save()

            # Créer l’inscription
            inscription_data = {
                'code': code,
                'language': language_obj.name,
                'etudiant': etudiant.id,
                'branch': branch_obj.nameBranch
            }

            inscription_serializer = InscrireEtudiantLanguageSerializer(data=inscription_data)
            if not inscription_serializer.is_valid():
                etudiant.delete()
                return Response({'error': 'Erreur lors de l’inscription.', 'details': inscription_serializer.errors},
                                status=status.HTTP_400_BAD_REQUEST)

            inscription = inscription_serializer.save()

            # Vérifier encore la classe
            try:
                verified_class = Classes.objects.get(code_class=classe_code, departement__branch=branch_obj.nameBranch)
            except Classes.DoesNotExist:
                inscription.delete()
                etudiant.delete()
                return Response({'error': "Classe introuvable pour validation finale."}, status=status.HTTP_404_NOT_FOUND)

            # Créer l’objet SeassonEtudiant
            session_etudiant_data = {
                'seasson': session.id,
                'classOflearning': verified_class.id,
                'idcodeInscrire': inscription.id
            }

            session_etudiant_serializer = LanguageLevelSeassonEtudiantSerializer(data=session_etudiant_data)
            if not session_etudiant_serializer.is_valid():
                inscription.delete()
                etudiant.delete()
                return Response({'error': 'Erreur lors de la liaison session/classe.', 'details': session_etudiant_serializer.errors},
                                status=status.HTTP_400_BAD_REQUEST)

            session_etudiant = session_etudiant_serializer.save()

            final_data = DetailsEtudiantSerializer(session_etudiant).data
            return Response({'success': True, 'data': final_data}, status=status.HTTP_201_CREATED)

    except Exception as e:
        return Response({'error': 'Erreur interne du serveur.', 'details': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsAdminUserRole])
def createLevel(request):
     if not request.data.get('name') and not request.data.get('language'):
        return Response({"data": "Données manquantes"}, status=status.HTTP_400_BAD_REQUEST)
     language=Language.objects.filter(name=request.data.get('language')).first()
     if not  language:
         return Response({"data":"Langue introuvable"}, status=status.HTTP_400_BAD_REQUEST)
     serializers=LevelAddSerializer(data=request.data)
     if serializers.is_valid():
          serializers.save()
          return Response({'data':"Succes"})
     else :
         return Response(serializers.errors ,status=status.HTTP_404_NOT_FOUND)




@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def getLevleFromSession(request , session):
       if not session:
        return Response({'data': "Non Data Envoyee"})

       levels = (
          LanguageLevelSeassonEtudiant.objects
          .filter(seasson=session)
        .values('classOflearning__level__name', 'classOflearning__level__name')  # adapte si nécessaire
        .distinct()
    )

       return Response({'data': list(levels)})


from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

class CustomPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def getClassesFromLevelInBranch(request, session, level):
    if not session and not level:
        return Response({'data': "Non Data Envoyee"}, status=400)
    
    # Récupération des paramètres de pagination/filtrage
    search_query = request.GET.get('search', '')
    
    queryset = (LanguageLevelSeassonEtudiant.objects
               .filter(seasson=session, classOflearning__level__name=level)
               .values('classOflearning__id', 'classOflearning__code_class')
               .distinct())
    
    # Filtrage côté serveur
    if search_query:
        queryset = queryset.filter(classOflearning__code_class__icontains=search_query)
    
    # Pagination
    paginator = CustomPagination()
    paginated_data = paginator.paginate_queryset(queryset, request)
    
    # Formatage des résultats
    results = [{
        'id': item['classOflearning__id'],
        'code': item['classOflearning__code_class']
    } for item in paginated_data]
    
    return paginator.get_paginated_response({
        'results': results,
        'count': queryset.count()
    })



from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

class StudentPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def handelEtdClassSessionView(request, codeClass, session):
    if request.method == 'GET':
        branch = request.user.branch
        seasson = Seasson.objects.filter(id=session).first()
        
        if not seasson:
            return Response({'data': 'Session Not Ouvert'}, status=status.HTTP_404_NOT_FOUND)
        
        classcode = Classes.objects.filter(id=codeClass).first()
        if not classcode:
            return Response({'data': 'Class Not Found'}, status=status.HTTP_404_NOT_FOUND)
        
        # Récupération du paramètre de recherche
        search_query = request.GET.get('search', '')
        
        queryset = LanguageLevelSeassonEtudiant.objects.filter(
            classOflearning=classcode.id,
            seasson=seasson.id
        )
        
        # Filtrage côté serveur
        if search_query:
            queryset = queryset.filter(
                Q(idcodeInscrire__etudiant__firstName__icontains=search_query) |
                Q(idcodeInscrire__code__icontains=search_query)         
            )
        
        # Pagination
        paginator = StudentPagination()
        paginated_data = paginator.paginate_queryset(queryset, request)
        
        serializer = LanguageLevelSeassonEtudiantDetailsSerializer(paginated_data, many=True)
        
        return paginator.get_paginated_response({
            'results': serializer.data,
            'count': queryset.count()
        })




from django.contrib.auth import get_user_model


User = get_user_model()

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import get_user_model
from django.db import IntegrityError

User = get_user_model()

@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsAdminUserRole])
def create_user_view(request):
    username = request.data.get('username')
    password = request.data.get('password')
    role = request.data.get('role')
    branch_id = request.data.get('branch_id')
    email = request.data.get('email')

    if not username or not password or not role or not email:
        return Response({'error': 'username, password, email, and role are required'}, status=400)

    if role not in ['scolarite', 'comptable', 'admin']:
        return Response({'error': 'Rôle invalide'}, status=400)

    # 🔒 Vérifie les doublons email et username
    if User.objects.filter(username=username).exists():
        return Response({'username': ['Ce nom d’utilisateur est déjà pris.']}, status=400)

    if User.objects.filter(email=email).exists():
        return Response({'email': ['Cette adresse email est déjà utilisée.']}, status=400)

    try:
        user = User.objects.create_user(username=username, password=password, role=role, email=email)

        if role != 'admin' and   role != 'comptable':
            if not branch_id:
                return Response({'error': 'branch est requis pour ce rôle'}, status=400)
            user.branch_id = branch_id
            user.save()

        return Response({'message': f'Utilisateur {role} créé avec succès.'}, status=201)

    except IntegrityError:
        return Response({'error': 'Erreur de contrainte d’unicité. Veuillez vérifier les champs.'}, status=400)

    except Exception as e:
        return Response({'error': f'Erreur inattendue : {str(e)}'}, status=500)




from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import Seasson, Branch, Budget, PrixPaiementBranchSession
from .serializers import SeassonSerializers, SerializerBudget, SerializerPrixPaiementSession
# Fonction utilitaire pour retrouver le dernier prix
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from decimal import Decimal
from .models import Seasson, Branch, Budget, PrixPaiementBranchSession
from .serializers import SeassonSerializers, SerializerBudget, SerializerPrixPaiementSession

def get_last_prix(branch, session_date):
    last = PrixPaiementBranchSession.objects.filter(
        branch=branch,
        seasson__date_debut__lt=session_date
    ).order_by('-seasson__date_debut').first()
    return last.prix if last else Decimal('0.00')

# @api_view(['POST'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated , IsScolariteUserRole])
# def creeNewSessionAvecInitialisationPrix(request):
#     # ✅ Vérifie le rôle
#     # if request.user.role not in ['comptable', 'admin']:
#     #     return Response({'error': 'Seuls les comptables ou admins peuvent créer une session.'}, status=403)

#     # ✅ Vérifie s'il y a déjà une session active
#     existing_session = Seasson.objects.filter(status=True , branch=request.user.branch).first()
#     if existing_session:
#         return Response({'error': 'Il y a déjà une saison ouverte.'}, status=400)

#     # ✅ Récupère les données
#     name = request.data.get('name')
#     date_debut = request.data.get('debut')
#     date_fin = request.data.get('fin')
#     prix_branches = request.data.get('prix_par_branch')  # dict {branch_name: prix}

#     if not name or not date_debut or not date_fin:
#         return Response({'error': 'Le nom, la date de début et la date de fin sont obligatoires.'}, status=400)

#     if not prix_branches or not isinstance(prix_branches, dict):
#         return Response({'error': 'prix_par_branch est requis et doit être un dictionnaire {branche: prix}.'}, status=400)
#     # ✅ Crée la session
#     session_serializer = SeassonSerializers(data={
#         'name': name,
#         'date_debut': date_debut,
#         'date_fin': date_fin,
#         'branch': request.user.branch,
#     })

#     if not session_serializer.is_valid():
#         return Response({'error': 'Erreur dans les données de session.', 'details': session_serializer.errors}, status=400)

#     session = session_serializer.save()
@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated, IsScolariteUserRole])
def creeNewSessionAvecInitialisationPrix(request):
    # Vérifie s'il y a déjà une session active
    existing_session = Seasson.objects.filter(status=True, branch=request.user.branch).first()
    if existing_session:
        return Response({'error': 'Il y a déjà une saison ouverte.'}, status=400)

    # Récupère les données
    name = request.data.get('name')
    date_debut = request.data.get('debut')
    date_fin = request.data.get('fin')
    prix_branches = request.data.get('prix_par_branch')  # dict {branch_name: prix}

    if not name or not date_debut or not date_fin:
        return Response({'error': 'Le nom, la date de début et la date de fin sont obligatoires.'}, status=400)

    # Convertir les dates en objets date pour la comparaison
    try:
        new_debut = datetime.strptime(date_debut, '%Y-%m-%d').date()
        new_fin = datetime.strptime(date_fin, '%Y-%m-%d').date()
    except ValueError:
        return Response({'error': 'Format de date invalide. Utilisez YYYY-MM-DD.'}, status=400)

    # Vérifier que la date de début est avant la date de fin
    if new_debut >= new_fin:
        return Response({'error': 'La date de début doit être antérieure à la date de fin.'}, status=400)

    # Vérifier qu'il n'y a pas de chevauchement avec des sessions existantes
    overlapping_sessions = Seasson.objects.filter(
        branch=request.user.branch
    ).filter(
        Q(date_debut__lte=new_fin, date_fin__gte=new_debut)
    ).exists()

    if overlapping_sessions:
        return Response({'error': 'Une session existe déjà dans cette période. Les dates ne doivent pas se chevaucher.'}, status=400)

    # Le reste de votre code reste inchangé...
    session_serializer = SeassonSerializers(data={
        'name': name,
        'date_debut': date_debut,
        'date_fin': date_fin,
        'branch': request.user.branch,
    })

    if not session_serializer.is_valid():
        return Response({'error': 'Erreur dans les données de session.', 'details': session_serializer.errors}, status=400)

    session = session_serializer.save()

    # ✅ Crée le budget et le prix pour chaque branche
    for branch in Branch.objects.filter(nameBranch=request.user.branch):
        # Budget initial à 0
        budget_data = {
            'seasson': session.id,
            'branch': branch.nameBranch,
            'prix': 0
        }
        budget_serializer = SerializerBudget(data=budget_data)
        if budget_serializer.is_valid():
            budget_serializer.save()
        else:
            return Response({'error': f"Erreur en créant le budget pour la branche {branch.nameBranch}.", 'details': budget_serializer.errors}, status=400)

        # Récupère le prix envoyé (sinon hérite)
        prix_envoye = prix_branches.get(branch.nameBranch)
        if prix_envoye is not None and prix_envoye != "":
            try:
                prix = Decimal(prix_envoye)
            except:
                return Response({'error': f"Le prix fourni pour la branche {branch.nameBranch} est invalide."}, status=400)
        else:
            prix = get_last_prix(branch, session.date_debut)

        prix_data = {
            'seasson': session.id,
            'branch': branch.nameBranch,
            'prix': prix
        }
        prix_serializer = SerializerPrixPaiementSession(data=prix_data)
        if prix_serializer.is_valid():
            prix_serializer.save()
        else:
            return Response({'error': f"Erreur en enregistrant le prix pour {branch.nameBranch}", 'details': prix_serializer.errors}, status=400)

    # ✅ Succès
    return Response({'message': f"Session {session.name} créée avec succès avec budgets et prix."}, status=201)

  



from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from .models import Branch, PrixPaiementBranchSession
from decimal import Decimal

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsScolariteUserRole])
def last_prix_par_branch(request):
    result = {}

    for branch in Branch.objects.filter(nameBranch=request.user.branch):
        last = PrixPaiementBranchSession.objects.filter(branch=branch).order_by('-seasson__date_debut').first()
        result[branch.nameBranch] = str(last.prix) if last else "0"
    print(result)
    return Response(result)




@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated, IsScolariteUserRole])
def getStudentsPaiementNotCompleted(request):
    branch = request.user.branch
    if not branch:
        return Response({'error': 'Erreur lors de la récupération de la branche.'}, status=400)

    result = []

    paiements = Paiement.objects.filter(levelLanguage__idcodeInscrire__branch=branch)

    # Grouper les paiements par étudiant + session
    grouped = paiements.values(
        'etudiant_id',
        'etudiant__firstName',
        'seasson_id',
        'seasson__name',
        'seasson__date_debut',
        'seasson__date_fin'
    ).annotate(total_paye=Sum('prix'))

    for entry in grouped:
        etudiant_id = entry['etudiant_id']
        nom = entry['etudiant__firstName']
        seasson_id = entry['seasson_id']
        seasson_name = entry['seasson__name']
        total_paye = entry['total_paye']
        seasson__date_fin=entry['seasson__date_fin']
        seasson__date_debut=entry['seasson__date_debut']
        try:
            prix_attendu = PrixPaiementBranchSession.objects.get(
                seasson_id=seasson_id,
                branch=branch
            ).prix
        except PrixPaiementBranchSession.DoesNotExist:
            continue

        if total_paye < prix_attendu:
            result.append({
                'etudiant_id': etudiant_id,
                'nom': nom,
                'session': seasson_name,
                'session_date_debut': seasson__date_debut,
                'session_date_debut': seasson__date_debut,
                'seasson__date_fin': seasson__date_fin,
                'montant_attendu': float(prix_attendu),
                'total_paye': float(total_paye),
                'reste_a_payer': float(prix_attendu - total_paye)
            })

    return Response(result)



@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated, IsScolariteUserRole])
def getStudentsPaiementNotCompletedSessionClass(request , session , classes):
     branch = request.user.branch
     if not branch:
        return Response({'error': 'Erreur lors de la récupération de la branche.'}, status=400)
     result = []

     paiements = Paiement.objects.filter(levelLanguage__idcodeInscrire__branch=branch , levelLanguage__classOflearning=classes , seasson=session)

    # Grouper les paiements par étudiant + session
     grouped = paiements.values(
        'etudiant_id',
        'etudiant__firstName',
        'seasson_id',
        'seasson__name',
        'seasson__date_debut',
        'seasson__date_fin',
        'levelLanguage__id',
        'idInscrire__id',
    ).annotate(total_paye=Sum('prix'))

     for entry in grouped:
        etudiant_id = entry['etudiant_id']
        nom = entry['etudiant__firstName']
        seasson_id = entry['seasson_id']
        seasson_name = entry['seasson__name']
        total_paye = entry['total_paye']
        seasson__date_fin=entry['seasson__date_fin']
        seasson__date_debut=entry['seasson__date_debut']
        levelLanguage__id=entry['levelLanguage__id']
        idInscrire__id=entry['idInscrire__id']
        try:
            prix_attendu = PrixPaiementBranchSession.objects.get(
                seasson_id=seasson_id,
                branch=branch
            ).prix
        except PrixPaiementBranchSession.DoesNotExist:
            continue

        if total_paye < prix_attendu:
            result.append({
                'etudiant_id': etudiant_id,
                'nom': nom,
                'session': seasson_name,
                'session_date_debut': seasson__date_debut,
                'session_date_debut': seasson__date_debut,
                'seasson__date_fin': seasson__date_fin,
                'levelLanguage__id':levelLanguage__id ,
                 'idInscrire__id':idInscrire__id,
                'montant_attendu': float(prix_attendu),
                'total_paye': float(total_paye),
                'reste_a_payer': float(prix_attendu - total_paye)
            })

     return Response(result)


@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def effectuerPaaiementManque(request):

     idcodelevel=request.data.get('idcodelevel')
     idInscrire=request.data.get('idInscrire')
     etudiant_id= request.data.get('etudiant_id')
     session=request.data.get('session')
     montant= request.data.get('prix')
     seasson=Seasson.objects.filter(name=session).first()
     etudinat=Etudiant.objects.filter(id=etudiant_id).first()
     paiement=Paiement.objects.filter(
        levelLanguage__id=idcodelevel,
        idInscrire__id=idInscrire,
        etudiant__id=etudiant_id,
        seasson=seasson.id
    ).first()
     data ={
         'levelLanguage':request.data.get('idcodelevel'),
         'idInscrire':request.data.get('idInscrire'),
            'etudiant':etudinat.id,
          'seasson':seasson.id,
     'prix': request.data.get('prix'),
     'details':f"Paiement Student {etudinat.firstName}  {etudinat.username}"
    }
     if not paiement:
        return Response({'error':"Not found "})
     serialiser=PaymentSerializer(data=data)
     budgetSession=Budget.objects.filter(seasson=seasson.id).first()
     if serialiser.is_valid():
          id=serialiser.save()
          budgetSession.prix+=id.prix
          budgetSession.save()
          return Response({'data':"Success"})
     else:
          return Response(serialiser.errors , status=status.HTTP_400_BAD_REQUEST)








@api_view(['GET', 'POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsAdminUserRole])
def branch_list_create_view(request):
    if request.method == 'GET':
        branches = Branch.objects.all()
        serializer = BranchSerializer(branches, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        serializer = BranchSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['DELETE'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsAdminUserRole])
def branch_delete_view(request, name):
    try:
        branch = Branch.objects.get(nameBranch=name)
        branch.delete()
        return Response({"message": "Branche supprimée avec succès"}, status=status.HTTP_204_NO_CONTENT)
    except Branch.DoesNotExist:
        return Response({"error": "Branche introuvable"}, status=status.HTTP_404_NOT_FOUND)






from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.views.decorators.csrf import csrf_exempt


CustomUser = get_user_model()

@csrf_exempt
@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsAdminUserRole])
def user_detail(request, pk):
    try:
        user = CustomUser.objects.get(pk=pk)
    except CustomUser.DoesNotExist:
        return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = UserSerializer(user)
        return Response(serializer.data)

    elif request.method == 'PUT':
        # Log des données reçues pour le débogage
        print("Données PUT reçues:", request.data)
        print(user)
        serializer = UserSerializer(user, data=request.data, partial=False)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        
        # Log des erreurs de validation
        print("Erreurs PUT:", serializer.errors)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'PATCH':
        serializer = UserSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        user.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)



@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated , IsAdminUserRole])
def user_list(request):
    is_active = request.query_params.get('is_active')
    queryset = CustomUser.objects.all()
    
    if is_active is not None:
        queryset = queryset.filter(is_active=is_active.lower() == 'true')
    
    serializer = UserSerializer(queryset, many=True)
    return Response(serializer.data)




@api_view(['PUT'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated, IsAdminUserRole | IsScolariteUserRole])
def update_teacher(request, pk):
    try:
        teacher = Teacher.objects.get(pk=pk)
    except Teacher.DoesNotExist:
        return Response({"error": "Teacher not found"}, status=status.HTTP_404_NOT_FOUND)

    # Debug initial
    print("\n=== AVANT MODIFICATION ===")
    print(f"Données reçues: {request.data}")
    print(f"Teacher actuel - Email: {teacher.email} | Fullname: {teacher.fullname}")

    serializer = TeacherSerializer(teacher, data=request.data, partial=True)
    
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # Sauvegarde des anciennes valeurs
    old_email = teacher.email
    old_fullname = teacher.fullname

    # Sauvegarde du teacher
    teacher = serializer.save()

    # Mise à jour systématique du User associé
    try:
        # On cherche toujours le User par l'ancien email
        user = CustomUser.objects.get(email=old_email)
        
        # Vérification si l'email a changé
        if teacher.email != old_email:
            if CustomUser.objects.filter(email=teacher.email).exclude(pk=user.pk).exists():
                # Annulation du changement si email existe déjà
                teacher.email = old_email
                teacher.save()
                return Response(
                    {"error": "This email is already used by another user"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            user.email = teacher.email
        
        # Mise à jour systématique du fullname
        if teacher.fullname != user.username:
            user.username = teacher.fullname
        
        user.save()
        
        print("\n=== USER MIS À JOUR ===")
        print(f"Email User: {old_email} → {user.email}")
        print(f"Fullname User: {old_fullname} → {user.username}")

    except CustomUser.DoesNotExist:
        print(f"\nAucun User trouvé avec l'email: {old_email}")
        return Response(
            {"warning": "Teacher updated but no associated User found"},
            status=status.HTTP_200_OK
        )
    except Exception as e:
        print(f"\nErreur lors de la mise à jour du User: {str(e)}")
        return Response(
            {"warning": "Teacher updated but User update failed"},
            status=status.HTTP_200_OK
        )

    return Response({
        "message": "Teacher and User updated successfully",
        "teacher_data": serializer.data,
        "user_updated": {
            "email": user.email,
            "fullname": user.username
        }
    })
        
        

# @api_view(['PUT'])
# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated , IsAdminUserRole | IsScolariteUserRole])
# def abc(request, pk):
#     try:
#         teacher = Teacher.objects.get(pk=pk)
#     except Teacher.DoesNotExist:
#         return Response(
#             {"error": "Teacher not found"}, 
#             status=status.HTTP_404_NOT_FOUND
#         )
#     print(teacher)

#     old_files = {
#         'photo': teacher.photo.path if teacher.photo else None,
#         'cv': teacher.cv.path if teacher.cv else None
#     }

#     serializer = TeacherSerializer(teacher, data=request.data, partial=True)
    
#     if serializer.is_valid():
#         teacher = serializer.save()
        
        
#         return Response(serializer.data)
    
#     return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)














@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
@permission_classes([IsAuthenticated , IsAdminUserRole | IsScolariteUserRole])
def delete_teacher(request, pk):
    try:
        teacher = Teacher.objects.get(pk=pk)
    except Teacher.DoesNotExist:
        return Response(
            {"error": "Teacher not found"}, 
            status=status.HTTP_404_NOT_FOUND
        )
    
    teacher.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)

# @api_view(['PATCH'])
# @permission_classes([IsAuthenticated])
# @permission_classes([IsAuthenticated , IsAdminUserRole | IsScolariteUserRole])
# def update_teacher_cv(request, pk):
#     try:
#         teacher = Teacher.objects.get(pk=pk)
#     except Teacher.DoesNotExist:
#         return Response(
#             {"error": "Teacher not found"}, 
#             status=status.HTTP_404_NOT_FOUND
#         )

#     if 'cv' not in request.FILES:
#         return Response(
#             {"error": "CV file required"}, 
#             status=status.HTTP_400_BAD_REQUEST
#         )

#     # Vérification du type de fichier
#     if not request.FILES['cv'].name.lower().endswith('.pdf'):
#         return Response(
#             {"error": "Only PDF files are allowed"},
#             status=status.HTTP_400_BAD_REQUEST
#         )

#     # Suppression ancien CV
#     if teacher.cv:
#         old_cv_path = teacher.cv.path
#         if os.path.exists(old_cv_path):
#             os.remove(old_cv_path)

#     # Mise à jour
#     teacher.cv = request.FILES['cv']
#     teacher.save()

#     return Response(
#         {"message": "CV updated successfully", "cv_url": teacher.cv.url},
#         status=status.HTTP_200_OK
#     )


import requests
from urllib.parse import quote
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework import status
from django.core.exceptions import ValidationError
from .models import Teacher
from .serializers import TeacherSerializer
import logging

logger = logging.getLogger(__name__)

@api_view(['PATCH'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated, IsAdminUserRole | IsScolariteUserRole])
def update_teacher_cv(request, pk):
    try:
        teacher = Teacher.objects.get(pk=pk)
    except Teacher.DoesNotExist:
        return Response(
            {"error": "Enseignant non trouvé"}, 
            status=status.HTTP_404_NOT_FOUND
        )

    if 'cv' not in request.FILES:
        return Response(
            {"error": "Fichier CV requis"}, 
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        # 1. Validation du fichier
        cv_file = request.FILES['cv']
        if not cv_file.name.lower().endswith('.pdf'):
            return Response(
                {"error": "Seuls les fichiers PDF sont acceptés"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 2. Suppression de l'ancien CV sur BunnyCDN
        
            

        # 3. Upload du nouveau CV
        cv_url = upload_to_bunnycdn(
            file_obj=cv_file,
            folder='cvs'
            
        )

        # 4. Mise à jour de l'enseignant
        teacher.cv = cv_url
        teacher.save()

        return Response(
            {
                "message": "CV mis à jour avec succès",
                "teacher": TeacherSerializer(teacher).data,
                "cv_url": cv_url
            },
            status=status.HTTP_200_OK
        )

    except ValidationError as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )
    except Exception as e:
        logger.error(f"Erreur mise à jour CV: {str(e)}", exc_info=True)
        return Response(
            {"error": "Une erreur technique est survenue"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )







from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.core.mail import send_mail
from django.contrib.auth import get_user_model
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status






# Charge les variables d'environnement depuis un fichier .env

# @api_view(['POST'])
# def password_reset_request(request):
#     email = request.data.get('email')
#     if not email:
#         return Response({'error': 'Email requis'}, status=status.HTTP_400_BAD_REQUEST)

#     try:
#         user = User.objects.get(email=email)
#     except User.DoesNotExist:
#         return Response({'error': 'Utilisateur introuvable'}, status=status.HTTP_404_NOT_FOUND)

#     uid = urlsafe_base64_encode(force_bytes(user.pk))
#     token = default_token_generator.make_token(user)

#     url_frontend = os.getenv('host_frontend')
#     if not url_frontend:
#         return Response({'error': "La variable d'environnement 'host_frontend' n'est pas définie."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

#     reset_link = f"{url_frontend}/reset-password-confirm/{uid}/{token}/"

#     try:
#         send_mail(
#             subject="Réinitialisation de votre mot de passe",
#             message=f"Cliquez sur ce lien pour réinitialiser votre mot de passe : {reset_link}",
#             from_email="englishbasicsc@gmail.com",
#             recipient_list=[email],
#             fail_silently=False,
#         )
#     except Exception as e:
#         return Response({'error': f"Erreur lors de l'envoi de l'email: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

#     return Response({'message': 'Lien de réinitialisation envoyé avec succès.'})

# from dotenv import load_dotenv
# load_dotenv()
# # ✅ 1. Demande de réinitialisation
import logging

logger = logging.getLogger(__name__)

@api_view(['POST'])
def password_reset_request(request):
    email = request.data.get('email')
    if not email:
        return Response({'error': 'Email requis'}, status=status.HTTP_400_BAD_REQUEST)
    User = get_user_model()
    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return Response({'error': 'Utilisateur introuvable'}, status=status.HTTP_404_NOT_FOUND)
    print(user)
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    
    
    reset_link = f"https://www.englishbasicscenter.com/reset-password-confirm/{uid}/{token}/"

    try:
        send_mail(
            subject="Réinitialisation de votre mot de passe",
            message=f"Cliquez sur ce lien pour réinitialiser votre mot de passe : {reset_link}",
            from_email="englishbasicsc@gmail.com",
            recipient_list=[email],
            fail_silently=False
        )
    except Exception as e:
        # Log l'erreur complète dans la console ou fichier logs
        logger.error("Erreur lors de l'envoi de l'email de réinitialisation", exc_info=True)

        # Retourne un message d'erreur clair dans la réponse API
        return Response({'error': f"Erreur lors de l'envoi de l'email : {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    return Response({'message': 'Lien de réinitialisation envoyé avec succès.'})



# ✅ 2. Confirmation (nouveau mot de passe)
@api_view(['POST'])
def password_reset_confirm(request, uidb64, token):
    password = request.data.get('password')
    if not password:
        return Response({'error': 'Mot de passe requis'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        return Response({'error': 'Lien invalide'}, status=status.HTTP_400_BAD_REQUEST)

    if not default_token_generator.check_token(user, token):
        return Response({'error': 'Token invalide ou expiré'}, status=status.HTTP_400_BAD_REQUEST)

    user.set_password(password)
    user.save()

    return Response({'message': 'Mot de passe réinitialisé avec succès.'})



@api_view(['GET'])
def test_send_mail(request):
    send_mail(
        'Test Email',
        'Ceci est un test d’envoi depuis Django.',
        'englishbasicsc@gmail.com',  # FROM
        ['sidahmedelye@gmail.com'],  # TO (toi-même)
        fail_silently=False,
    )
    return Response({'message': 'Email envoyé'})






@api_view(['GET'])
def levelsEnseignerParTeacherInBranch(request , branch , teacher):
    teacherBranch=TeacherBranch.objects.filter(teacherId=teacher , branchName=branch).first()
    getLevelFromTeacher=TeacherMatiere.objects.filter(branchteacher=teacherBranch.id)
    levels=getLevelFromTeacher.values('classe__level__name').distinct()
    print(levels)
    return  Response(levels)

@api_view(['GET'])
def matierelevelEnsegnerParTeacher(request ,teacher , branch , level ):
      teacherBranch=TeacherBranch.objects.filter(teacherId=teacher , branchName=branch).first()
      getLevelFromTeacher=TeacherMatiere.objects.filter(branchteacher=teacherBranch.id ,classe__level__name=level )
      if not getLevelFromTeacher.exists():
        return Response({'error': 'Matiere Level not found'}, status=status.HTTP_404_NOT_FOUND)
      matiereLevels=getLevelFromTeacher.values('matiere').distinct()
      print(matiereLevels)
      return Response(matiereLevels)


@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def getTeacherFromBranch(request , branch):
    if request.method == 'GET':
        # Récupération des paramètres de requête
    
        
        # Filtre de base par branche de l'utilisateur
       
        getTeacherFromBranch = TeacherBranch.objects.filter(branchName=branch).values_list('teacherId', flat=True)
        
        # Construction de la requête de base
        teachers = Teacher.objects.filter(id__in=getTeacherFromBranch)
        
     
    
      
        
        # Sérialisation
        teacherSerializer = TeacherAddSerializer(teachers, many=True)
        return Response(teacherSerializer.data)







@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated, IsScolariteUserRole])
def getSeasonsWithInformatios(request):
    branch = request.user.branch
    if not branch:
        return Response({'error': 'Erreur lors de la récupération de la branche.'}, status=400)
    
    res = Seasson.objects.filter(branch=branch).order_by('-id')
    
    # Ajout de la pagination
    paginator = CustomPagination()
    paginated_sessions = paginator.paginate_queryset(res, request)
    
    resultsSeri = SeassonSerializers(paginated_sessions, many=True)
    
    return paginator.get_paginated_response(resultsSeri.data)



@api_view(['PATCH' , 'PUT'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated, IsScolariteUserRole])
def updateSeason(request, pk):
    if request.method not in ['PATCH', 'PUT']:
        return Response({'error': 'Méthode non autorisée'}, status=405)
    
    elif request.method == 'PATCH':
        try:
            season = Seasson.objects.get(pk=pk)
        except Seasson.DoesNotExist:
            return Response({'error': 'Saison non trouvée'}, status=404)
        data=request.data
        if season.status == True and data.get('status') == False:
            season.status = False
        elif season.status == False and data.get('status') == True:
            existing_active = Seasson.objects.filter(status=True, branch=request.user.branch).exclude(pk=pk).first()
            if existing_active:
                return Response({'error': 'Il y a déjà une saison ouverte.'}, status=404)
            season.status = True
        season.save()
        return Response({'message': 'Saison mise à jour avec succès'})
    
    elif request.method == 'PUT':
        try:
            season = Seasson.objects.get(pk=pk)
        except Seasson.DoesNotExist:
            return Response({'error': 'Saison non trouvée'}, status=404)
        ser= SeassonSerializers(season , data=request.data , partial=True)
        # print(season)
        # print(request.data)
        if not ser.is_valid():
            return Response({'error': 'Erreur dans les données de saison.', 'details': ser.errors}, status=400)
        ser.save()
        # data=request.data
        # season.name = data.get('name')
        # season.date_debut = data.get('debut')
        # season.date_fin = data.get('fin', season.date_fin)
        # season.save()
        return Response({'message': 'Saison mise à jour avec succès'})







@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated, IsScolariteUserRole]) 
def choisirsessionScolariteView(request):
    if request.method == 'POST':
        data = request.data
        # Logique pour choisir la session de scolarité
        session=Seasson.objects.filter(date_debut=data.get('debut') , date_fin=data.get('fin') , branch=request.user.branch).first()
        if not session:
            return Response({'error': 'Session  non trouvée.'}, status=404)
        
        return Response({'data':'Succes',
                         'sessionId': session.id
                         })
    




@api_view(['DELETE'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated, IsScolariteUserRole]) 
def removeStudentClassSeason(request , id):
        student_class_season = get_object_or_404(LanguageLevelSeassonEtudiant, id=id)
    
        # Supprime l’objet
        student_class_season.delete()

        # Retourne une réponse de succès
        return Response({
            'data': 'Deleted successfully'
        }, status=status.HTTP_200_OK)
    

