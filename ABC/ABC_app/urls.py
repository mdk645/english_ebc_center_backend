from django.urls import path

from ABC_app import views


from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView



urlpatterns = [

path('verifyAvantPaiementAavantAjouter/', views.verifyAvantPaiementAavantAjouter ),

# ce qui concerne les inscription des etudiants
path('getLastNumberCode/<langue>/', views.getLastNumberCode),
path('registerStudentWithTicket/<int:sessionId>/', views.registerStudentWithTicket),
path('completeInscription/<int:sessionId>/', views.completeInscription),
path('addStudentInThisBranch/<int:sessionId>/', views.addEtdOnBranchdView),


path('generate_student_list/<int:sessionId>/' , views.generate_student_list),


 path('histroyAbscentEtudiant/<code>/<language>/<int:sessionId>/',views.histroyAbscentEtudiant ),
     path('histroyAbscentEtudiant/<code>/<language>/<session>/',views.histroyAbscentEtudiantSession ),
     




path('addTime/', views.addTimeView),
path('addClass/', views.addClassView),
path('listClass/', views.listClassView),
path('getClassView/', views.getClassView),
path('getClassSessionView/<int:sessionid>/', views.getClassSessionView),
path('getClassLevel/<level>/', views.getClassLevel),
 path('gereClass/<codeclass>/', views.editClassView),
path('time/', views.timeView),
path('gettimeView/', views.gettimeView),

path('detailsTime/<int:pk>/' , views.detailsTimeView),



path('checkSessionOuverte/', views.checkSessionOuverte),
    




 path('creeComptTeacher/', views.AjouteTeacher),

  path('affecterClassAuTeacher/', views.affecterClassAuTeacher),

 path('addTeacher/' , views.addTeacher),

    path('getTeacher/' , views.getTeacher),

    path('getTeacherWithOutPagination/' , views.getTeacherWithOutPagination),

     path('getTeachers/' , views.getTeachers),
    
    path('assign_subjects_to_teacher/' , views.assign_subjects_to_teacher),

    path('teacher_subjects/' , views.teacher_subjects),

    path('teacher_subjects/<int:pk>/' , views.teacher_subjectsDelte),

    path('makeTeacherinOntherBranch/' , views.makeTeacherinOntherBranch),
 path('addPresenceTeacher/<sessionid>/',views.addPresenceTeacherView ) ,
 path('getPresenceTeacher/<search>/<sessionid>/' , views.getPresenceTeacher),
path('ajouterMatierEnseignat/' , views.ajouterMatierEnseignat),
path('getMatiereFromTeacher/' , views.getMatiereFromTeacher),

path('matieresClases/<classes>/' , views.matieresClases),  #je laise jusqua une autre jour

path('retirerClassTeacher/' , views.retirerClassTeacher),

path('retiererCompteTeacher/' , views.retiererCompteTeacher),
path('getClassesFromTeacherInBrannch/<teacher>/' , views.getClassesFromTeacherInBrannch),

path('getMatierePourLevelClassPreTeacherBranch/<code>/' , views.getMatierePourLevelClassPreTeacherBranch),

path('getMatiereFromTeacherLevelClassPreTeacherBranch/<code>/<name>/' , views.getMatiereFromTeacherLevelClassPreTeacherBranch),
 
 

path('creelanguage/' , views.creeLanguageView),
path('creeMatirer/' , views.creeMatireView) ,
path('departementBranch/' , views.departementBranchView) ,



path('all_matiere_level/' , views.get_matiere_levels),
path('getLevelMatere/<int:pk>/' , views.getLevelMatere),
path('update_matiere_level/<int:pk>/' , views.update_matiere_level),
path('deletdLevelMatier/<int:pk>/' , views.deletdLevelMatier),
path('languages/' , views.getLaguagesView),
path('getLanguage/' , views.getLanguage),
path('matieres/' , views.getmatieresView),
path('getmatieresWithoutPaginationView/' , views.getmatieresWithoutPaginationView),


path('getLanguages/' , views.getLanguages),

















# presence ..........




path('ajouterAbscenceEtudaint/<int:sessionId>/' , views.ajouterAbscenceEtudaint),


path('getTeacherBranch/' , views.getTeacherBranch),
path('getStudentsPaiementNotCompleted/', views.getStudentsPaiementNotCompleted),
path('getStudentsPaiementNotCompletedSessionClass/<int:session>/<int:classes>/', views.getStudentsPaiementNotCompletedSessionClass),




    path('verifierSessionOuvertession/', views.verifierSessionOuverte),
    path('fermerSession/', views.fermerSession),
    path('choisirsessionScolarite/' , views.choisirsessionScolariteView),
    
    
   
    
   
    path('etudiant/' , views.etudiantView),
    path('etudiantBrS/' , views.etudiantBrSView),
    path('listEtudiant/branch/class/<classs>/<int:sessionId>/' , views.listEtudiantClassView),
    path('abscence/Student/Session/' , views.absenceEtdView),
    # path('verifyEtd/<nom>/' , views.verifyEtdverifyEtd),
   path('api/token/', views.CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    # path('api/token/refresh/', views.CustomTokenRefreshView.as_view(), name='token_refresh'),
    
   path('create_user/', views.create_user, name='create_user'),
   path('creatAdmin/', views.creatAdmin, name='create_user'),

 
    
    path('handelEtdClass/On/class/<codeClass>/', views.handelEtdClassView),
    path('addNoteEtudiant/', views.addNoteEtudiant),
    path('addMatire/for/Module/', views.addMatireForLanguage),
    path('affichematierefromLanguage/', views.affichematierefromLanguageView),
   
     path('AfficheClass/Appartient/Techer/' , views.afficheClassPourEnseigantView),
     path('afficheClassPourEnseigantView/<branch>/' , views.afficheClassPourEnseigantBranchView),
     path('afficheClassPourEnseigantView/', views.afficheClassPourEnseigantViewd),
    #  path('afficheNoteEtudiantModule/<modulename>/' , views.getNoteModuleName),
    #  path('afficheNoteEtudiantModule/<str:modulename>/', views.getNoteModuleName, name='getNoteModuleName'),

     path('allStudenst/from/class/<codeclass>/' , views.studentsFromClassNoteView),
     path('allStudenstHaveOrHavntNot/from/class/<codeclass>/<matiere>/' , views.allStudenstHaveOrHavntNot),

     path('addNoteForMoreStudents/' , views.addNoteForMoreStudents),
     path('foundMatiere/<codeMatier>/<language>/<etudiantName>/<code>/<className>/' , views.trouverResultsMatiereView) ,
     path('updateNoteEtd/<int:pk>/' , views.updateNoteEtdView),
   
    



   

     path('nombreDeEtdInscrireDansChaqueJours/' , views.NbreEtdsInscrireView) ,
     path('getEnseignantAvecMatiereNbreHeure/' ,views.getEnseignantAvecMatiereNbreHeureView ),
     path('dataHeureTeacher/<branch>/<name>/' , views.dataHeureTeacherView),
     path('payesProfesseurHeure/<branch>/<name>/' , views.payesProfesseurView),
     path('verifieEnsPayesOuPas/<branch>/<name>/' , views.verifieEnsPayesOuPas),
     path('budgetInSession/', views.budgetInSession),
     path('verifyTeacherExistOUpas/<branch>/<name>/', views.verifyTeacherExistOUpas),
     path('SumBudget/', views.SumBudget),
     path('Retrer/', views.Retrer),  
      path('BudgetRetirer/', views.BudgetRetrer),  
      path('getRetierWithDetails/' ,views.getRetierWithDetails),
      path('allBranch/<session>/<branch>/' , views.allBranchView),
      path('DetailsInscrireInBranch/<name>/<session>/' , views.DetailsInscrireInBranchView),
      path('getAllEnseigant/' , views.getAllEnseigant),
      path('detalisEtudiantInscrireParJour/<branchName>/<dateName>/<session>/', views.DetalisEtudiantInscrireParJour) , 
      path('etudiantDontPayementNestPasEffectuerTotalement/' , views.etdPaiementEffectuerTotal) ,
      path('entrerSortieParJour/', views.entreSortieParJourView),
      path('entreSortieParJourSansDetailsView/' , views.entreSortieParJourSansDetailsView),
      path('entrerSortieParJour/<jour>/', views.entreSortieParJourSpecifiqueView),
      path('payerProfFixe/<branch>/', views.payerProfFixeView),
    #   path('afficheResteBudget/' , views.afficheRestBudgetView),
      path('payerResponsable/<branch>/<session>/' , views.payerResponsableView) ,
      path('responsableDetails/' , views.responsableDetail),
      path('responsableDetails/<int:pk>/' , views.responsableDetails),
      path('ajoutRetrait/<session>/<branch>/', views.ajoutRetrait),
      path('donnnePrixHeureMatiereAuProf/',views.donnnePrixHeureMatiereAuProf ) ,
      path('updatePrixHeureMatiereAuProf/',views.updatePrixHeureMatiereAuProf ) ,
      path('updateTeacherFixe/',views.updateTeacherFixe ) ,

      path('donnnePrixFixeMatiereAuProf/',views.donnnePrixFixeMatiereAuProf ) ,
      path('donnnePrixFixeMatiereAuProfModifier/',views.donnnePrixFixeMatiereAuProfModifier ) ,
      path('listEnseignantDonneSalirefixe/',views.listEnseignantDonneSalirefixe ) ,
      path('entrerSortiePourChaqueBranchDistinc/<session>/<branch>/' , views.entrerSortieBranchDistincView),
      path('BudgetAllBranchDistincView/' , views.BudgetAllBranchDistincView),
     path('entrerSortieBranchDetails/<branch>/<session>/' , views.entrerSortieBranchDetails),
     path('DetailsEntrerSortieDansBranchJour/<branch>/<date>/<session>/', views.DetailsEntrerSortieDansBranchJour),
     path('getallBranch/' , views.getAllBranchView),
     path('verifyBranchEsxitOUPas/<branch>/' , views.verifyBranchEsxitOUPas),
     path('verifySiInfoTeacher/<branch>/', views.verifySiInfoTeacher),
     path('getallEnseignantBranchDetails/' , views.getallEnseignantBranchDetails),
     path('enseignatDontSalaryfixe/<branch>/', views.enseignatDontSalaryfixe),
     path('enseignatDontSalaryParHeure/<branch>/', views.enseignatDontSalaryParHeure),
     path('responsable/<branch>/', views.getResponsableFromBranchView),
     path('ajouterResponableauBranch/',views.ajouterResponsableFromBranchView),
     path('creeResponableauBranch/',views.creeResponableauBranchView),
     path('modifierPourcentageResponsableFromBranchView/',views.modifierPourcentageResponsableFromBranchView),
     path('desactiverResponsableInBranch/<int:pk>/', views.desactiverResponsableInBranch),
     path('connaissanceDeRestDeBudgetBranchEtCalculeLePrixDeChqueResp/<branch>/<session>/', views.connaissanceBudgetRespoView),
     path('testPaiementParHeure/<branch>/<teacher>/<session>/',views.testPaiementHeure),
     path('testPaiementProfFixe/<branch>/<teacher>/<session>/',views.testPaiementProfFixe),
     path('testHeureProfPlusPaiement/<branch>/<name>/<seosson>/', views.testHeureProfPlusPaiement),
    path('testDeatailsHistoriquePaimentProfFixe/<branch>/<name>/<session>/', views.testDeatailsHistoriquePaimentProfFixe),
    path('sessionCourante/<branch>/', views.sessionCourrantView),
     path('choisirsession/', views.choisirsession),
    
    path('choisirsession/<session>/', views.choisirsessionView),
    path('afficheParDatePresenceTeacher/<branch>/<name>/<session>/', views.afficheParDatePresenceTeacher),
    path('ajouterBudgetaBranch/', views.ajouterBudgetaBranchView),
    # path('ajouterBudgetaBranch/<int:pk>/', views.ajouterBudgetaBranchView),
path('detailsNombreHoursPayePendant/<debut>/<fin>/<branch>/<name>/<session>/', views.details_nombre_heures_paye_pendant),
# path('creeSession/', views.creeSessionView)
path('getAllEnseignatBranchAssocieAuDate/<branch>/', views.getAllEnseignatBranchAssocieAuDate),
path('teachers/<int:pk>/', views.teachersView),
path('ajouterPrixSesionBranch/', views.ajouterPrixSesionBranch),


# vddf
path('teachers/<int:pk>/cv/' , views.cvTeacherView),
path('matiereClassMoyenneValider/' , views.matiereClassMoyenneValider),




path('getMoyenneClassValidationFromTeacher/' , views.getMoyenneClassValidationFromTeacher),

path('updateMoyenneClassValidation/<int:pk>/' , views.updateMoyenneClassValidation),

path('deleteMoyenneClassValidation/<int:pk>/' , views.deleteMoyenneClassValidation),



# urls pour le admin  

path('add_matiere_level/' , views.add_matiere_level),
path('ajouterLevelMatiere/' , views.ajouterLevelMatiere),


path('departements/' , views.getdepartementsView),
path('deleteDepartement/<id>/' , views.deleteDepartement),   
path('deleteMatiere/<id>/' , views.deleteMatiere),
path('deleteLanguage/<id>/' , views.deleteLanguage),
path('deleteLevel/<level>/' , views.deleteLevel),
path('getBranch/' , views.getBranch),
path('create_user_view/' , views.create_user_view),






# 


path('creeNewSessionAvecInitialisationPrix/' , views.creeNewSessionAvecInitialisationPrix),

 path('lastPrix/', views.last_prix_par_branch),










     

     


      

    


      
      

      
      

      
     



      
      
      
     

    
        
        
    

 

       path('examens/all-classes/<int:sessionId>/', views.calculate_exam_all_classes, name='calculate_exam_all_classes'),
        path('testd7s/', views.testd7s, name='ghouh'),

    
         path('resultsClassExamanSession/<session>/' , views.ClassExamanSession),
         path('resultsClassExaman/<int:sessionId>/' , views.ClassExaman),
         path('resultsClassExaman/<classe>/<int:sessionId>/' , views.resultsClassExaman),
         path('resultsClassSessionExaman/<session>/<classes>/',views.resultsClassSessionExaman),
         
           

    path('getTpMatiereLevel/', views.getTpMatiereLevel),
    path('getTpMatiere/', views.getTpMatiere),
    path('getlevels/', views.getlevels),
    path('getLevelMatiere/<level>/' , views.getLevelMatiere),
    # path('fetchMatieFromeLevelTeacher/' , views.fetchMatieFromeLevelTeacher)
    path('createTpMatiereLevel/' , views.createTpMatiereLevel),
    path('updateTpMatiereLevel/<int:pk>/' , views.updateTpMatiereLevel),
    path('AddGroupMatiere/' , views.addGroupMatiere),
    path('getGroupMatiere/' , views.getGroupMatiere),
    path('updateGroupMatiere/<int:pk>/' , views.updateGroupMatiere),
    path('getGroupMatiere/<int:pk>/' , views.updateGroupMatiere),
    path('getMatiereFromLevelGroup/<int:pk>/' , views.getMatiereFromLevelGroup),
    path('AddDetailMatiere/' , views.AddDetailMatiere),
    path('detailsGroupFussion/<int:pk>/' , views.detailsGroupFussion),
    path('observation-validations/', views.observation_validation_list, name='observation-validation-list'),
    path('observation-validations/<int:pk>/',views. observation_validation_detail, name='observation-validation-detail'),
    path('levels/', views.level_list, name='level-list'),
    
    path('detailsStudentUpdate/<int:pk>/<code>/<session>/<language>/' , views.studentDetail),
    path('handelUpdateDetailsStudent/' , views.handelUpdateDetailsStudent),
    # path('detailsStudents/' , views.detailsStudents),
    # path('detailsStudents/<session>/' , views.detailsStudentsSession),
    path('detailsStudent/<int:pk>/<code>/<session>/<language>/' , views.detailsStudentSession ),
    path('sessions/' , views.sessions),
    path('getStudentByName/<name>/' , views.getStudentByName),
    path('getStudentBySession/<session>/<code>/' , views.getStudentBySession),

    path('getMatiereFromLevelClassTeacherBranch/<code>/' , views.getMatiereFromLevelClassTeacherBranch),
    path('verifyMatierePossedeTps/<selectedMatiere>/<classe>/' , views.verifyMatierePossedeTps),
    path('get_years_seasson_count_seasson/' , views.get_years_seasson_count_seasson),
    path('get_seasons_by_year/<year>/',views.get_seasons_by_year),
    path('getTime/' , views.getTime),
     path('getLangue/' , views.getLangue),
     path('inscireEtudaintArchive/' , views.inscrire_etudiant_archive),
     path('createLevel/', views.createLevel),
     path('getLevelFromSession/<session>/' , views.getLevleFromSession),
      path('getClassesFromLevelInBranch/<session>/<level>/' , views.getClassesFromLevelInBranch),
    path('handelEtdClassSessionView/<session>/<codeClass>/' , views.handelEtdClassSessionView),
     path('global_student_search/' , views.global_student_search),
     path('effectuerPaaiementManque/' , views.effectuerPaaiementManque),










     path('branches/', views.branch_list_create_view, name='branch-list-create'),
    path('branches/<str:name>/', views.branch_delete_view, name='branch-delete'),

        path('users/', views.user_list, name='user-list'),
    path('users/<int:pk>/', views.user_detail, name='user-detail'),

    
    path('modifierTeacher/<int:pk>/', views.update_teacher),
    path('deleteTeacher/<int:pk>/',views.delete_teacher),
    path('updateTeacherCV/<int:pk>/', views.update_teacher_cv),  




        path('password-reset/', views.password_reset_request),
    path('password-reset-confirm/<uidb64>/<token>/', views.password_reset_confirm, name='password_reset_confirm'),
      
path('test-email/', views.test_send_mail),

path('deletePrixHeureMatiereAuProf/<int:pk>/', views.deletePrixHeureMatiereAuProf),
path('deleteTeacherFixe/<int:pk>/', views.deleteTeacherFixe),

    


path('levelsEnseignerParTeacherInBranch/<teacher>/<branch>/' , views.levelsEnseignerParTeacherInBranch),
    
path('matierelevelEnsegnerParTeacher/<teacher>/<branch>/<level>/' , views.matierelevelEnsegnerParTeacher),              
    path('getTeacherFromBranch/<branch>/' , views.getTeacherFromBranch),              
           
               
                
               
              



path('getSeasonsWithInformatios/' , views.getSeasonsWithInformatios),

path('updateSeason/<int:pk>/' , views.updateSeason),


path('removeStudentClassSeason/<int:id>/', views.removeStudentClassSeason)
       
             
          


    
         
       
     
    
    
    
    
    

]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
